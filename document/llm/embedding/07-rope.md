# RoPE는 목록을 돌린다

[임베딩](README.md) · 이전: [초기 Transformer는 목록을 더한다](06-add.md) · 다음: [정보가 있는 곳](08-where.md)

RoPE(Rotary Position Embedding)는 토큰의 위치를, 숫자 목록을 **돌리는 각도**로 넣습니다. 임베딩 표의 줄을 바꾸는 단계가 아닙니다. attention이 query와 key를 비교할 때, 두 토큰이 서로 얼마나 떨어져 있는지가 들어가게 만듭니다. query와 key를 만드는 방법은 다음 폴더인 [Attention](../attention/02-qkv.md)에서 봅니다. 이 문서는 그 목록을 위치에 맞게 돌리는 일만 봅니다.

[위치가 필요한 이유](05-position.md)는 순서를 왜 따로 넣는지까지 적었습니다. 초기 Transformer가 위치 목록을 더하던 방법은 [초기 Transformer는 목록을 더한다](06-add.md)에 있습니다. 이 문서는 그다음 방식인 회전이 무엇을 하는지를 봅니다.

## 더하지 않고 돌린다

초기 Transformer는 위치마다 정해 둔 숫자 목록을 임베딩에 더했습니다. 그 계산은 [초기 Transformer는 목록을 더한다](06-add.md)에 있습니다. Vaswani 등의 원 논문은, 모델에 순환이나 합성곱이 없어서 순서를 쓰려면 위치 정보를 따로 넣어야 한다고 적습니다.

Su 등의 RoFormer 논문은 다른 방법을 씁니다. 위치 목록을 더하는 대신, query와 key를 위치에 비례한 각도로 **회전**시킵니다. 논문은 이렇게 하면 각 토큰의 위치는 회전으로 들어가고, attention의 내적에는 두 위치의 차이가 남는다고 설명합니다.

```text
임베딩 표의 줄  →  query, key 만들기  →  위치에 맞게 회전  →  query와 key 비교
```

회전은 목록의 길이를 바꾸지 않습니다. 같은 토큰이라도 1번째와 5번째에서는 돌아가는 각도가 다릅니다.

## 숫자 두 개를 평면의 점으로 본다

회전을 보려면 숫자 두 개를 평면 위의 한 점으로 읽습니다. 예를 들어 `(1, 0)`은 오른쪽을 가리키는 점입니다.

위치 번호가 `p`이면, 그 점은 `p × θ`만큼 돌아갑니다. `θ`는 그 평면이 한 칸 갈 때 도는 각도입니다. 아래는 점이 `(1, 0)`이고, 한 칸에 1라디안, 약 57.3도씩 돈다고 두고 계산한 값입니다.

| 위치 | 각도 | 회전 뒤의 점 |
| ---: | ---: | --- |
| 0 | 0도 | `(1.0000, 0.0000)` |
| 1 | 약 57.3도 | `(0.5403, 0.8415)` |
| 2 | 약 114.6도 | `(-0.4161, 0.9093)` |
| 3 | 약 171.9도 | `(-0.9900, 0.1411)` |

위치 0에서는 돌리지 않습니다. 위치가 커질수록 같은 점이 더 많이 돌아갑니다. 점과 원점 사이의 거리는 그대로 1입니다.

실제 모델의 query는 `(1, 0)`처럼 단순한 값이 아닙니다. 위 표는 회전만 따로 떼어 본 계산입니다.

## 긴 목록은 여러 평면으로 나눈다

헤드 하나의 길이가 128이면, 숫자 128개를 평면 64개로 나눕니다. 평면마다 도는 속도가 다릅니다.

Hugging Face의 Qwen3 코드는 평면 `i`의 회전 속도를 이렇게 잡습니다. `i`는 0부터 63까지입니다.

```text
속도_i = 1 / (rope_theta ^ (2i / 128))
```

`rope_theta`가 클수록 뒤쪽 평면은 더 천천히 돕니다. 2027-01-01에 `qwen3:0.6b`의 `/api/show`와 파일에서 `rope.freq_base`는 1,000,000이었습니다. Hugging Face 설정의 `rope_theta`와 같습니다. 헤드 길이 `attention.key_length`는 128입니다.

같은 설정으로 계산한 값입니다.

| 평면 | 한 칸의 각도 | 한 바퀴에 필요한 토큰 수 |
| ---: | ---: | ---: |
| 0 | 약 57.30도 | 약 6.28 |
| 1 | 약 46.17도 | 약 7.80 |
| 2 | 약 37.21도 | 약 9.68 |
| 31 | 약 0.07도 | 약 5,063 |
| 63 | 약 0.0001도 | 약 5,063,256 |

앞쪽 평면은 몇 토큰만 지나도 방향이 크게 바뀝니다. 뒤쪽 평면은 아주 천천히 돌아서, 멀리 떨어진 위치도 조금씩만 달라집니다. RoFormer 논문의 기본값은 `rope_theta`에 해당하는 수가 10,000입니다. Qwen3 기술 보고서는 긴 문맥 학습에서 이 값을 10,000에서 1,000,000으로 올렸다고 적습니다.

논문의 그림은 이웃한 두 칸을 한 평면으로 봅니다. Hugging Face의 Qwen3 코드와 llama.cpp의 Qwen3는 목록의 앞 절반과 뒤 절반을 짝으로 돌립니다. 돌린다는 생각은 같고, 어느 칸을 짝짓는지는 구현을 확인할 때 따로 봅니다.

## 비교하면 거리만 남는다

토큰 `m`의 query는 위치 `m`만큼 돌고, 토큰 `n`의 key는 위치 `n`만큼 돕니다. 두 목록을 내적하면, 남는 위치 정보는 `m - n`입니다. 둘 다 같은 양만큼 더 돌아가도, 사이 각도는 그대로입니다.

다시 `(1, 0)`만 있는 한 평면으로 보면, 내용이 같고 거리만 다를 때의 내적은 아래와 같습니다.

| 두 토큰의 거리 | 내적 |
| ---: | ---: |
| 0 | 1.0000 |
| 1 | 0.5403 |
| 2 | -0.4161 |

거리가 0이면 두 점이 같은 방향을 가리켜 내적이 1입니다. 거리가 생기면 방향이 어긋납니다. 한 평면의 내적은 거리에 따라 커졌다 작아졌다 합니다. 논문이 말하는 것은, 여러 평면을 합친 내적이 거리가 멀수록 약해지는 경향을 가질 수 있다는 점입니다.

그래서 05번 문서의 확인 질문에 대한 답은 이렇게 나뉩니다. 각 query와 key는 **자기 위치**만큼 돌아갑니다. attention이 두 토큰을 비교한 뒤에는 **두 토큰 사이의 거리**가 점수에 남습니다.

## `qwen3:0.6b`에서는 어디에 붙나

RoPE는 임베딩 표를 나온 직후의 1,024개 목록에 붙지 않습니다. 각 층의 attention 안에서, query와 key에 붙습니다.

2027-01-01에 이 모델의 GGUF와 `/api/show`에서 확인한 값입니다.

| 항목 | 값 |
| --- | --- |
| 모델 안의 목록 길이 | 1,024 |
| query 헤드 / KV 헤드 | 16 / 8 |
| 헤드 길이 | 128 |
| `rope.freq_base` | 1,000,000 |
| 0층 `attn_q.weight` | 1,024 → 2,048 |
| 0층 `attn_k.weight` | 1,024 → 1,024 |
| 0층 `attn_v.weight` | 1,024 → 1,024 |

query는 16 × 128 = 2,048개로 늘어난 뒤, 헤드마다 128개씩 나뉩니다. key와 value는 8 × 128 = 1,024개입니다. Hugging Face 코드와 llama.cpp의 Qwen3 구현은 query와 key를 헤드 단위로 정규화한 다음 RoPE를 적용합니다. value에는 RoPE를 적용하지 않습니다.

그래서 입력 임베딩 표의 ` bank` 줄은 문장 위치와 상관없이 같습니다. 위치가 들어가는 곳은 그다음, 각 층의 query와 key입니다.

## 학습보다 긴 글을 넣을 때

회전 각도는 학습 때 본 위치 범위에 맞춰져 있습니다. YaRN 논문은 RoPE를 쓰는 모델이 학습 길이를 넘는 글에서 성능이 떨어진다고 보고, 회전 속도를 조정해 컨텍스트를 늘리는 방법을 제안합니다.

Qwen3-8B 카드는 기본 컨텍스트를 32,768, YaRN을 쓰면 131,072라고 적습니다. 같은 카드는 `max_position_embeddings` 기본값 40,960을, 출력 32,768과 짧은 입력 8,192를 위한 할당이라고 설명합니다. `qwen3:0.6b` 설정의 `max_position_embeddings`도 40,960입니다. 0.6B 카드의 기본 컨텍스트는 32,768이고, 그 카드에는 YaRN 문구가 없습니다.

카드가 말하는 지원 길이, 설정의 위치 상한, 런타임이 실제로 잡는 길이는 서로 다를 수 있습니다.

## 직접 계산하기

아래는 `qwen3:0.6b`의 헤드 길이 128, `rope_theta` 1,000,000으로 앞쪽 평면의 한 칸 각도를 다시 구하는 계산입니다.

```bash
python3 - <<'PY'
import math
base, dim = 1_000_000, 128
for i in (0, 1, 2, 31, 63):
    step = 1.0 / (base ** ((2 * i) / dim))
    print(i, round(step * 180 / math.pi, 4), round(2 * math.pi / step, 2))
PY
```

첫 숫자는 평면 번호, 둘째는 한 칸의 각도, 셋째는 한 바퀴에 필요한 토큰 수입니다.

## 확인 질문

- RoPE는 임베딩 표의 줄을 바꾸는가, query와 key를 돌리는가?
- 같은 토큰이 1번째에 있을 때와 5번째에 있을 때, 회전 뒤의 query가 달라질 수 있는 이유는?
- 각 토큰은 자기 위치만큼 도는데, attention 점수에는 왜 두 토큰의 거리가 남는가?
- `qwen3:0.6b`에서 RoPE가 도는 목록의 길이는 모델 전체 길이 1,024인가, 헤드 길이 128인가?

## 출처

- [Su et al., RoFormer: Enhanced Transformer with Rotary Position Embedding, arXiv:2104.09864](https://arxiv.org/abs/2104.09864)
- [Vaswani et al., Attention Is All You Need, arXiv:1706.03762](https://arxiv.org/abs/1706.03762)
- [Peng et al., YaRN: Efficient Context Window Extension of Large Language Models, arXiv:2309.00071](https://arxiv.org/abs/2309.00071)
- [Qwen3 Technical Report, arXiv:2505.09388](https://arxiv.org/abs/2505.09388)
- [Qwen3-0.6B config.json](https://huggingface.co/Qwen/Qwen3-0.6B/blob/main/config.json)
- [Qwen3-0.6B model card](https://huggingface.co/Qwen/Qwen3-0.6B)
- [Qwen3-8B model card](https://huggingface.co/Qwen/Qwen3-8B)
- [Transformers Qwen3 modeling](https://github.com/huggingface/transformers/blob/main/src/transformers/models/qwen3/modeling_qwen3.py)
- [llama.cpp Qwen3](https://github.com/ggml-org/llama.cpp/blob/master/src/models/qwen3.cpp)
- [임베딩 측정 결과](../../../lab/results/2026-12-31/embeddings.json)

확인일: 2027-01-01

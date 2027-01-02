# Transformer 블록

[LLM 원리](README.md) · 이전: [Attention](03-attention.md) · [Attention 자세히](attention/README.md) · 다음: [생성](05-generation.md)

LLM은 같은 모양의 **블록**을 여러 층 쌓은 구조입니다. 블록 하나는 attention과 FFN 두 부분으로 되어 있고, 토큰마다 길이가 같은 벡터 하나가 블록을 차례로 통과하며 조금씩 고쳐집니다. Ollama의 `block_count`, Hugging Face 설정의 `num_hidden_layers`가 이 층 수입니다.

## 전체 흐름

```text
토큰 ID
 → 입력 임베딩
 → [블록 1] → [블록 2] → … → [블록 N]
 → 마지막 정규화
 → 출력층(lm_head) → 다음 토큰 점수
```

## 블록 하나의 안

Qwen3와 Llama 계열이 쓰는 형태입니다.

```text
x = x + Attention(RMSNorm(x))
x = x + FFN(RMSNorm(x))
```

| 부분 | 하는 일 |
| --- | --- |
| RMSNorm | 벡터의 크기를 일정하게 맞춤. 층이 깊어져도 값이 폭주하지 않게 함 |
| Attention | 다른 토큰에서 필요한 정보를 가져옴 ([Attention](03-attention.md)) |
| FFN | 토큰 하나 안에서 정보를 변환함. 학습한 지식의 상당 부분이 여기 담긴다고 봄 |
| `x + …` (residual) | 원래 벡터에 변화량만 더함 |

**residual 연결**이 중요합니다. 각 부분은 벡터를 통째로 바꾸지 않고 "더할 변화량"만 만듭니다. 그래서 벡터 하나가 모든 층을 관통하는 통로(residual stream)처럼 쓰이고, 수십 층을 쌓아도 학습이 됩니다.

## FFN과 SwiGLU

FFN은 벡터를 더 긴 벡터로 늘렸다가 다시 줄입니다. 요즘 모델은 gate가 붙은 SwiGLU를 많이 씁니다. Qwen3 설정의 `hidden_act: silu`와 세 개의 행렬(gate, up, down)이 이 구조입니다.

```text
FFN(x) = down( silu(gate·x) × (up·x) )
Qwen3-8B: 4,096 → 12,288 → 4,096
```

MoE 모델은 이 FFN을 expert 여러 개로 두고 토큰마다 일부만 씁니다. 그래서 "전체 파라미터"와 "활성 파라미터"가 갈립니다([파라미터](../02-parameters.md#dense와-moe)).

## 파라미터 수를 직접 세기: Qwen3-8B

설정값: 벡터 4,096, 층 36, query 헤드 32, KV 헤드 8, 헤드 길이 128, FFN 12,288, 어휘 151,936, 임베딩과 출력층은 따로 둠. 편향(bias)은 없고, Qwen3는 Q와 K에 헤드 단위 정규화(길이 128짜리 두 개)가 있습니다.

| 부분 | 계산 | 개수 |
| --- | --- | ---: |
| Attention Q, O | 4,096 × 4,096 × 2 | 33,554,432 |
| Attention K, V | 4,096 × 1,024 × 2 | 8,388,608 |
| FFN gate, up, down | 4,096 × 12,288 × 3 | 150,994,944 |
| 정규화 | 4,096 × 2 + 128 × 2 | 8,448 |
| **블록 하나** | | **192,946,432** |
| 블록 36개 | | 6,946,071,552 |
| 입력 임베딩 + 출력층 | 151,936 × 4,096 × 2 | 1,244,659,712 |
| 마지막 정규화 | | 4,096 |
| **합계** | | **8,190,735,360** |

합계는 Hugging Face가 이 모델의 safetensors 파라미터 수로 표시하는 8,190,735,360과 정확히 같습니다. 비중으로 보면 FFN 66%, attention 18%, 임베딩과 출력층 15%입니다. "8B"라는 이름의 대부분은 FFN이고, KV 헤드를 8개로 줄인 덕분에 K·V 행렬은 Q·O의 4분의 1 크기입니다.

같은 방식으로 Qwen3-0.6B를 세면 596,049,920개가 나옵니다. Hugging Face 표시는 751,632,384개인데, 차이 155,582,464개는 출력층 행렬 하나와 정확히 같은 크기입니다. 임베딩과 묶어 쓰는 출력층이 파일에 한 번 더 저장된 것으로 보입니다. 이름의 크기, 계산한 크기, 파일의 크기가 다를 수 있다는 예입니다.

## Ollama로 확인하기

`/api/show`의 `model_info`에서 `block_count`, `embedding_length`, `attention.head_count`, `attention.head_count_kv`를 찾아 위 표의 값과 맞춰 봅니다. `qwen3:0.6b`라면 Hugging Face 설정 기준으로 28, 1,024, 16, 8이 나와야 합니다. 양자화된 모델이라도 이 구조 값은 같고, 숫자 하나당 비트 수만 다릅니다([양자화](../04-quantization.md)).

## 확인 질문

- residual 연결이 없으면 깊은 모델의 학습이 왜 어려워지는가?
- Qwen3-8B에서 FFN 크기를 절반으로 줄이면 전체 파라미터는 대략 얼마가 되는가?
- MoE에서 expert를 늘리면 메모리와 토큰당 계산량은 각각 어떻게 변하는가?

## 출처

- [Vaswani et al., Attention Is All You Need, arXiv:1706.03762](https://arxiv.org/abs/1706.03762)
- [Zhang and Sennrich, Root Mean Square Layer Normalization, arXiv:1910.07467](https://arxiv.org/abs/1910.07467)
- [Shazeer, GLU Variants Improve Transformer, arXiv:2002.05202](https://arxiv.org/abs/2002.05202)
- [Qwen3-8B config.json](https://huggingface.co/Qwen/Qwen3-8B/blob/main/config.json)
- [Qwen3-8B model API (safetensors total)](https://huggingface.co/api/models/Qwen/Qwen3-8B)
- [Qwen3-0.6B config.json](https://huggingface.co/Qwen/Qwen3-0.6B/blob/main/config.json)

확인일: 2026-12-27

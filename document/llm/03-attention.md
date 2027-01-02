# Attention

[LLM 원리](README.md) · [Attention 자세히](attention/README.md) · 이전: [임베딩과 위치](02-embeddings.md) · 다음: [Transformer 블록](04-transformer-block.md)

Attention은 각 토큰이 **앞에 나온 토큰 중 무엇을 얼마나 참고할지** 정해서, 그 토큰들의 정보를 가중 평균으로 가져오는 계산입니다. "그것은"이 앞의 어느 명사를 가리키는지 같은 관계가 여기서 처리됩니다. KV cache가 왜 생기는지도 이 계산에서 나옵니다. Query·Key·Value부터 점수, 섞기, 헤드, cache까지는 [Attention](attention/README.md) 폴더에 나눠 적었습니다.

## Query, Key, Value

토큰마다 벡터를 세 가지 역할로 바꿉니다. 셋 다 학습된 행렬을 곱해 만듭니다.

| 이름 | 비유 | 역할 |
| --- | --- | --- |
| Query (Q) | 질문 | "나는 어떤 정보가 필요한가" |
| Key (K) | 색인 | "나는 어떤 정보를 갖고 있는가" |
| Value (V) | 내용 | 실제로 넘겨줄 정보 |

계산은 세 단계입니다.

1. 현재 토큰의 Q와 각 토큰의 K를 내적해 관련도 점수를 냅니다.
2. 점수를 softmax로 합이 1인 가중치로 바꿉니다.
3. 그 가중치로 V들을 섞습니다.

```text
Attention(Q, K, V) = softmax(Q·Kᵀ / √d) · V
```

`d`는 헤드 하나의 벡터 길이입니다. 길이가 길수록 내적 값이 커져 softmax가 한 토큰에 거의 전부를 몰아주게 되는데, `√d`로 나눠 이를 막습니다. 원 논문이 든 이유입니다.

## 미래를 못 보게 막기

생성 모델은 다음 토큰을 맞히도록 학습합니다. 학습 중에 뒤쪽 토큰을 볼 수 있으면 답을 베끼는 셈이므로, 각 토큰은 **자기와 그 앞**만 보도록 가립니다(causal mask). 그래서 이런 모델을 causal language model이라 부르고, Qwen3의 설정에도 `Qwen3ForCausalLM`이라고 적혀 있습니다.

## 여러 헤드

attention을 한 번만 하지 않고 여러 **헤드**로 나눠 동시에 합니다. 헤드마다 다른 관계(문법, 지시 대상, 가까운 단어 등)를 볼 수 있습니다. Qwen3-8B는 query 헤드 32개 × 헤드 길이 128 = 4,096으로, 모델의 벡터 길이와 같습니다.

## GQA와 KV cache

생성할 때 이전 토큰의 K와 V는 바뀌지 않으므로 저장해 두고 다시 씁니다. 이것이 KV cache입니다. 메모리 식은 [하드웨어와 메모리](../03-hardware-memory.md#2-kv-cache)에 있습니다.

**GQA(Grouped-Query Attention)**는 여러 query 헤드가 K·V 헤드 하나를 같이 쓰게 해서 KV cache를 줄입니다. Qwen3-8B는 query 헤드 32개가 KV 헤드 8개를 나눠 씁니다.

Qwen3-8B 설정값(층 36, KV 헤드 8, 헤드 길이 128)과 16비트(2바이트) 기준으로 계산하면:

```text
토큰 하나당 KV cache = 2(K, V) × 36 × 8 × 128 × 2바이트 = 147,456바이트 = 144 KiB
```

| 컨텍스트 | KV cache (배치 1) |
| --- | --- |
| 4,096 토큰 | 576 MiB |
| 32,768 토큰 | 4.5 GiB |
| 32,768 토큰, KV 헤드가 32개였다면 | 18 GiB |

GQA가 없었다면 같은 컨텍스트에 네 배의 메모리가 필요합니다. 컨텍스트를 늘릴 때 가중치 파일 크기만 보고 판단하면 안 되는 이유가 이 표입니다.

## 길이에 따른 비용

모든 토큰이 앞의 모든 토큰과 점수를 계산하므로, 입력을 한꺼번에 읽는 단계의 attention 계산량은 토큰 수의 제곱에 비례해 늘어납니다. 긴 문서를 넣으면 첫 토큰이 늦게 나오는 이유 중 하나입니다. 일부 최신 모델은 linear attention이나 sparse attention을 섞어 이 비용과 KV cache를 줄입니다. Qwen3.5-0.8B 설정은 24층 중 18층이 linear attention이고 4층마다 한 층만 이 문서의 attention입니다. 다른 예는 [Qwen 문서](../model/qwen.md)의 Qwen4-35B-A3B에 있습니다.

## 확인 질문

- KV cache에 Q는 저장하지 않고 K와 V만 저장하는 이유는?
- KV 헤드 수가 절반이 되면 컨텍스트를 얼마나 늘릴 수 있는가?
- causal mask를 빼면 학습에서 어떤 문제가 생기는가?

## 출처

- [Vaswani et al., Attention Is All You Need, arXiv:1706.03762](https://arxiv.org/abs/1706.03762)
- [Ainslie et al., GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints, arXiv:2305.13245](https://arxiv.org/abs/2305.13245)
- [Qwen3-8B config.json](https://huggingface.co/Qwen/Qwen3-8B/blob/main/config.json)
- [Qwen3.5-0.8B config.json](https://huggingface.co/Qwen/Qwen3.5-0.8B/blob/main/config.json)

확인일: 2026-12-27

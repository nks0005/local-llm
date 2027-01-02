# 목록을 세 역할로 나눈다

[Attention](README.md) · 이전: [임베딩 다음에는 섞는다](01-why.md) · 다음: [Query와 Key를 비교한다](03-score.md)

attention은 토큰의 목록을 바로 섞지 않습니다. 먼저 그 목록을 **Query, Key, Value** 세 갈래로 바꿉니다. 세 갈래로 나누는 절차는 정해진 구조이고, 각 갈래에 어떤 숫자가 들어가는지는 학습된 행렬이 정합니다.

## 세 역할

| 이름 | 하는 일 |
| --- | --- |
| Query | 이 토큰이 지금 어떤 정보를 볼지 |
| Key | 이 토큰이 어떤 정보를 갖고 있는지 |
| Value | 실제로 넘겨줄 내용 |

표의 문장은 역할을 이해하기 위한 말입니다. 모델 안에 그런 문장이 저장되어 있지는 않습니다. ` bank`의 Query가 실제로 무엇을 보는지는, 학습된 행렬이 목록을 어떻게 바꿨는지에 달려 있습니다.

## 행렬을 곱해 만든다

임베딩 목록, 또는 앞 층을 지난 목록에 학습된 행렬을 곱하면 Query, Key, Value가 나옵니다. 원 논문도 attention을 Query와 Key-Value 쌍의 계산으로 정의하고, Query·Key·Value를 학습된 선형 변환으로 만든다고 적습니다.

학습할 때도, 추론할 때도 이 계산을 합니다. 학습이 끝나면 행렬의 숫자는 고정됩니다. 모델 파일에 남는 것은 각 토큰의 Query·Key·Value 목록이 아니라, 그 목록을 **만드는 행렬**입니다. 입력이 들어올 때마다 행렬로 다시 만듭니다.

2027-01-02에 `qwen3:0.6b`의 GGUF에서 확인한 0층 모양입니다.

| 이름 | 모양 |
| --- | --- |
| `blk.0.attn_q.weight` | 1,024 → 2,048 |
| `blk.0.attn_k.weight` | 1,024 → 1,024 |
| `blk.0.attn_v.weight` | 1,024 → 1,024 |

목록 길이 1,024가 Query에서는 2,048이 됩니다. query 헤드 16개 × 헤드 길이 128 = 2,048이기 때문입니다. Key와 Value는 KV 헤드 8개 × 128 = 1,024입니다. 헤드를 나누는 이유는 [헤드를 여러 개 둔다](06-heads.md)에 있습니다.

## 모든 토큰 자리가 만든다

문장에 나온 토큰 자리는 Query, Key, Value를 만듭니다. 사전 전체 151,936개를 한꺼번에 계산하지는 않습니다. 같은 토큰이 두 번 나와도 자리는 둘이고, 자리마다 따로 만듭니다.

입력을 한꺼번에 읽을 때는 문장 안의 모든 자리가 층마다 이 계산을 합니다. 다음 토큰을 하나씩 만들 때는 새 토큰만 만들고, 앞 토큰의 Key와 Value는 저장해 둔 값을 다시 씁니다. 그 저장은 [앞 토큰의 K와 V를 저장한다](07-cache.md)에 있습니다.

## `qwen3:0.6b`에서는 그다음에 정규화와 RoPE가 있다

Hugging Face의 Qwen3 코드와 llama.cpp의 Qwen3 구현은 Query와 Key를 헤드 단위로 정규화한 다음, 위치에 맞게 돌립니다. Value는 돌리지 않습니다. 편향(`attention_bias`)은 설정에서 `false`입니다.

```text
목록 → Query, Key, Value 만들기 → Query·Key 정규화 → Query·Key 회전 → 비교
```

회전의 자세한 계산은 [RoPE는 목록을 돌린다](../embedding/07-rope.md)에 있습니다.

## 확인 질문

- Query, Key, Value로 나누는 절차는 정해진 구조인가, 문장마다 새로 만드는 규칙인가?
- 모델 파일에 저장되는 것은 각 토큰의 Query 목록인가, Query를 만드는 행렬인가?
- `qwen3:0.6b`에서 Query 목록이 1,024가 아니라 2,048이 되는 이유는?

## 출처

- [Vaswani et al., Attention Is All You Need, arXiv:1706.03762](https://arxiv.org/abs/1706.03762)
- [Qwen3-0.6B config.json](https://huggingface.co/Qwen/Qwen3-0.6B/blob/main/config.json)
- [Transformers Qwen3 modeling](https://github.com/huggingface/transformers/blob/main/src/transformers/models/qwen3/modeling_qwen3.py)
- [llama.cpp Qwen3](https://github.com/ggml-org/llama.cpp/blob/master/src/models/qwen3.cpp)
- [RoPE는 목록을 돌린다](../embedding/07-rope.md)

확인일: 2027-01-02

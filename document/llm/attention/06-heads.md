# 헤드를 여러 개 둔다

[Attention](README.md) · 이전: [뒤는 보지 않는다](05-causal.md) · 다음: [앞 토큰의 K와 V를 저장한다](07-cache.md)

attention을 한 번만 하지 않고, 목록을 여러 **헤드**로 나눠 동시에 합니다. 헤드마다 Query와 Key를 따로 비교하므로, 서로 다른 관계를 볼 수 있습니다. 원 논문은 헤드마다 다른 학습 변환을 쓰고, 결과를 이어 붙인 뒤 다시 투영한다고 적습니다.

## 목록을 헤드 길이로 자른다

`qwen3:0.6b`의 헤드 길이는 128입니다. Query는 2,048개이므로 128개씩 16덩어리가 됩니다. Key와 Value는 1,024개이므로 128개씩 8덩어리입니다.

| 항목 | `qwen3:0.6b` |
| --- | ---: |
| 목록 길이 | 1,024 |
| query 헤드 | 16 |
| KV 헤드 | 8 |
| 헤드 길이 | 128 |
| Query 칸 수 | 16 × 128 = 2,048 |
| Key·Value 칸 수 | 8 × 128 = 1,024 |

[Query와 Key를 비교한다](03-score.md)의 `d`는 이 헤드 길이입니다. 헤드마다 점수와 비율, 섞은 Value가 따로 나옵니다.

## 여러 query 헤드가 Key·Value 하나를 같이 쓴다

query 헤드 수와 KV 헤드 수가 같으면, 헤드마다 Key와 Value를 따로 둡니다. `qwen3:0.6b`는 query 헤드 16개가 KV 헤드 8개를 나눠 씁니다. 이를 GQA(Grouped-Query Attention)라고 합니다.

```text
16 ÷ 8 = 2
```

query 헤드 두 개가 Key·Value 헤드 하나를 같이 봅니다. Key와 Value를 적게 두면, 생성할 때 저장할 양도 줄어듭니다. 저장하는 이유는 [앞 토큰의 K와 V를 저장한다](07-cache.md)에 있습니다.

Qwen3-8B는 query 헤드 32개, KV 헤드 8개입니다. 이 폴더의 기본 예는 실습 모델인 0.6B입니다.

## 헤드 결과를 다시 붙인다

헤드마다 길이 128짜리 결과가 나옵니다. query 헤드가 16개이므로, 이어 붙이면 2,048개입니다. 출력 행렬이 그 목록을 다시 1,024개로 되돌립니다. 2027-01-02에 확인한 0층 `blk.0.attn_output.weight`의 모양은 2,048 → 1,024입니다.

## 확인 질문

- `qwen3:0.6b`에서 Query를 헤드로 나누면 헤드 하나의 길이는 얼마인가?
- query 헤드가 16이고 KV 헤드가 8이면, query 헤드 몇 개가 Key·Value 하나를 같이 쓰는가?
- 헤드마다 나온 결과를 이어 붙이면 길이는 1,024인가, 2,048인가?

## 출처

- [Vaswani et al., Attention Is All You Need, arXiv:1706.03762](https://arxiv.org/abs/1706.03762)
- [Ainslie et al., GQA, arXiv:2305.13245](https://arxiv.org/abs/2305.13245)
- [Qwen3-0.6B config.json](https://huggingface.co/Qwen/Qwen3-0.6B/blob/main/config.json)
- [Qwen3 Technical Report, arXiv:2505.09388](https://arxiv.org/abs/2505.09388)

확인일: 2027-01-02

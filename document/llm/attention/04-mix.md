# Value를 비율대로 섞는다

[Attention](README.md) · 이전: [Query와 Key를 비교한다](03-score.md) · 다음: [뒤는 보지 않는다](05-causal.md)

비율이 정해지면, 그 비율대로 각 토큰의 **Value**를 섞습니다. attention의 결과는 Query도 Key도 아니고, 이렇게 섞인 Value입니다.

## 가중 평균이다

토큰마다 비율이 있고, 그 비율을 Value에 곱해 더합니다. 비율이 큰 토큰의 Value가 결과에 더 많이 들어갑니다.

```text
결과 = 비율0 × Value0 + 비율1 × Value1 + 비율2 × Value2 + …
```

원 논문의 식은 이 계산을 한 줄로 적습니다.

```text
Attention(Q, K, V) = softmax(Q·Kᵀ / √d) · V
```

앞의 softmax까지가 [Query와 Key를 비교한다](03-score.md)의 비율이고, 마지막에 V를 곱하는 부분이 이 문서의 섞기입니다.

## 앞의 예로 섞어 본다

[Query와 Key를 비교한다](03-score.md)의 비율은 0.4451, 0.2195, 0.3354였습니다. 같은 토큰의 Value를 아래처럼 두면, 결과는 비율대로의 평균입니다. 이 숫자도 모델 안에서 꺼낸 값이 아닙니다.

| 토큰 | 비율 | Value |
| --- | ---: | --- |
| 0 | 0.4451 | `(1, 2)` |
| 1 | 0.2195 | `(3, 0)` |
| 2 | 0.3354 | `(0, 4)` |

```text
결과의 첫 칸 = 0.4451×1 + 0.2195×3 + 0.3354×0 = 1.1036
결과의 둘째 칸 = 0.4451×2 + 0.2195×0 + 0.3354×4 = 2.2318
```

결과는 `(1.1036, 2.2318)`입니다. 토큰 0의 Value `(1, 2)`와는 다릅니다. 앞 토큰의 Value가 비율만큼 들어왔기 때문입니다.

## 섞인 목록이 다음으로 간다

`qwen3:0.6b`에서는 헤드마다 나온 결과를 이어 붙인 뒤, 출력 행렬 `attn_output`으로 다시 길이 1,024의 목록으로 되돌립니다. 그 목록이 원래 목록에 더해지고, 같은 층의 FFN으로 넘어갑니다. 블록 전체의 흐름은 [Transformer 블록](../04-transformer-block.md)에 있습니다.

한 층을 지난 ` bank`의 목록은, 임베딩 표에서 꺼낸 줄과 달라질 수 있습니다. `river`의 Value가 비율만큼 들어왔다면, 그 목록은 강 쪽 문장에 더 맞게 고쳐진 상태입니다.

## 직접 계산하기

```bash
python3 - <<'PY'
w = [0.4451, 0.2195, 0.3354]
v = [(1.0, 2.0), (3.0, 0.0), (0.0, 4.0)]
mix = [sum(w[i] * v[i][j] for i in range(3)) for j in range(2)]
print([round(x, 4) for x in mix])
PY
```

## 확인 질문

- attention의 결과는 Query인가, 비율대로 섞은 Value인가?
- 비율이 큰 토큰의 Value는 결과에 어떻게 반영되는가?
- 한 층을 지난 ` bank`의 목록이 임베딩 표의 줄과 달라질 수 있는 이유는?

## 출처

- [Vaswani et al., Attention Is All You Need, arXiv:1706.03762](https://arxiv.org/abs/1706.03762)
- [Transformer 블록](../04-transformer-block.md)
- [Query와 Key를 비교한다](03-score.md)

확인일: 2027-01-02

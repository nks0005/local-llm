# Query와 Key를 비교한다

[Attention](README.md) · 이전: [목록을 세 역할로 나눈다](02-qkv.md) · 다음: [Value를 비율대로 섞는다](04-mix.md)

Query와 Key가 있으면, 현재 토큰의 Query와 각 토큰의 Key를 비교해 **관련도 점수**를 냅니다. 점수가 클수록 그 토큰을 더 본다는 뜻입니다. 그다음 점수를 합이 1인 비율로 바꿉니다.

## 내적으로 점수를 낸다

두 목록의 내적은 같은 칸끼리 곱해서 더한 값입니다. Query와 Key의 방향이 비슷하면 내적이 커지고, 방향이 어긋나면 작아집니다.

원 논문은 이 내적을 헤드 길이의 제곱근으로 나눕니다. 헤드 길이를 `d`라고 하면 `√d`입니다. 길이가 길수록 내적 값이 커져, 비율이 한 토큰에 거의 다 몰리기 때문입니다.

```text
점수 = (Query · Key) / √d
```

`qwen3:0.6b`의 헤드 길이는 128이므로, `√128`은 약 11.3137입니다.

## 점수를 비율로 바꾼다

점수에는 softmax를 적용합니다. softmax는 각 점수를 양수로 바꾼 뒤, 전체를 더해 1이 되게 나눕니다. 그래서 결과는 “앞 토큰을 각각 몇 할 볼지”가 됩니다.

아래는 모델 안의 실제 값이 아니라, 계산을 따라가기 위한 예입니다. 헤드 길이 `d = 2`, 현재 토큰의 Query는 `(1, 0)`입니다. 앞 토큰을 포함한 Key 세 개와 비교합니다.

| 토큰 | Key | Query · Key | `/ √2` 한 점수 | 비율 |
| --- | --- | ---: | ---: | ---: |
| 0 | `(1, 0)` | 1.0000 | 0.7071 | 0.4451 |
| 1 | `(0, 1)` | 0.0000 | 0.0000 | 0.2195 |
| 2 | `(0.6, 0.8)` | 0.6000 | 0.4243 | 0.3354 |

토큰 0의 Key가 Query와 같은 방향이라 점수가 가장 크고, 비율도 0.4451로 가장 큽니다. 세 비율을 더하면 1입니다.

`√2`로 나누지 않으면 같은 점수의 비율은 0.4906, 0.1805, 0.3289가 됩니다. 나눈 쪽이 한 토큰에 덜 몰립니다. 실제 모델의 Query와 Key는 이 예처럼 단순한 값이 아닙니다.

## 위치는 이 점수에 남는다

`qwen3:0.6b`에서는 비교하기 전에 Query와 Key를 위치에 맞게 돌립니다. 각 토큰은 자기 위치만큼 돌고, 두 목록을 내적하면 두 토큰 사이의 거리가 점수에 남습니다. 자세한 회전은 [RoPE는 목록을 돌린다](../embedding/07-rope.md)에 있습니다.

## 직접 계산하기

```bash
python3 - <<'PY'
import math

def softmax(xs):
    m = max(xs)
    ex = [math.exp(x - m) for x in xs]
    s = sum(ex)
    return [e / s for e in ex]

q = (1.0, 0.0)
keys = [(1.0, 0.0), (0.0, 1.0), (0.6, 0.8)]
scale = math.sqrt(2)
raw = [sum(a * b for a, b in zip(q, k)) for k in keys]
scaled = [x / scale for x in raw]
print([round(x, 4) for x in raw])
print([round(x, 4) for x in scaled])
print([round(x, 4) for x in softmax(scaled)])
PY
```

첫 줄은 내적, 둘째 줄은 `√2`로 나눈 점수, 셋째 줄은 비율입니다.

## 확인 질문

- Query와 Key의 내적이 크면, 그 토큰을 더 본다는 뜻인가?
- 점수를 `√d`로 나누는 이유는?
- softmax를 지난 비율의 합은 얼마인가?

## 출처

- [Vaswani et al., Attention Is All You Need, arXiv:1706.03762](https://arxiv.org/abs/1706.03762)
- [Qwen3-0.6B config.json](https://huggingface.co/Qwen/Qwen3-0.6B/blob/main/config.json)

확인일: 2027-01-02

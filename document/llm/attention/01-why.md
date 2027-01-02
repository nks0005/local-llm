# 임베딩 다음에는 섞는다

[Attention](README.md) · 이전: [임베딩](../embedding/08-where.md) · 다음: [목록을 세 역할로 나눈다](02-qkv.md)

임베딩 표는 토큰마다 정해진 목록을 꺼냅니다. 같은 토큰이면 문장이 달라도 그 출발 목록은 같습니다. 그런데 모델은 같은 토큰을 문장에 따라 다르게 이어 씁니다. 그 차이는 임베딩 다음에, 앞 토큰의 정보를 섞으면서 생깁니다. 앞 폴더에서 본 위치는, `qwen3:0.6b`에서 이 섞기 직전의 query와 key에 들어갑니다.

## 출발 목록만으로는 문장이 안 갈린다

2026-12-31에 `qwen3:0.6b`로 확인한 값입니다.

| 문장 | ` bank`의 번호 | 이어 쓴 글 |
| --- | ---: | --- |
| The river bank was | 6073 | ` a place of great importance to the people of the region.` |
| The bank loan was | 6073 | ` issued by the bank, and the bank loan was issued by` |

두 문장의 ` bank`는 번호가 같고, 임베딩 표에서 꺼내는 줄도 같습니다. 이어 쓴 글은 달랐습니다. 강 쪽은 장소 이야기로, 대출 쪽은 은행 이야기로 이어졌습니다. 이 차이는 표의 줄이 달라서가 아니라, `river`나 `loan` 같은 앞 토큰이 있기 때문입니다.

자세한 이어 쓰기는 [문맥은 아직 없다](../embedding/04-context.md)에 있습니다.

## 섞는 계산이 attention이다

토크나이저 다음은 임베딩입니다. 임베딩 목록이 생긴 뒤에, Transformer 블록 안에서 토큰끼리 정보를 주고받습니다. 그 계산이 attention입니다.

```text
텍스트 → 토큰 번호 → 임베딩 목록 → attention이 앞 토큰을 섞음 → …
```

attention이 하는 일은 세 가지로 나눠 볼 수 있습니다.

1. 각 토큰이 “나는 앞의 누구를 보면 되는가”를 점수로 정합니다.
2. 그 점수를 합이 1인 비율로 바꿉니다.
3. 그 비율대로 앞 토큰의 내용을 가져옵니다.

`qwen3:0.6b`는 이 계산을 층마다 합니다. 층은 28개입니다. 한 층을 지날 때마다 토큰의 목록이 조금씩 고쳐집니다. ` bank`의 목록이 강 쪽으로 기울 수 있는 자리가 여기입니다.

## 위치도 이 계산 안에서 들어간다

이 모델은 임베딩 목록에 위치 목록을 더하지 않습니다. 위치는 attention 안에서 query와 key를 돌리는 RoPE로 들어갑니다. 회전이 목록에 무엇을 하는지는 [RoPE는 목록을 돌린다](../embedding/07-rope.md)에 있습니다. 이 폴더는 그다음, 토큰끼리 점수를 내고 섞는 계산을 봅니다.

## 확인 질문

- 토크나이저 다음 계산은 attention인가, 임베딩인가?
- `The river bank was`와 `The bank loan was`에서 ` bank`의 입력 목록이 같은데, 이어 쓴 글이 달라질 수 있는 이유는?
- attention은 임베딩 표를 바꾸는가, 표에서 꺼낸 목록을 섞는가?

## 출처

- [문맥은 아직 없다](../embedding/04-context.md)
- [경로 보고서](../09-path-report.md)
- [임베딩 측정 결과](../../../lab/results/2026-12-31/embeddings.json)
- [영어 문맥 이어 쓰기](../../../lab/results/2026-12-31/context-en.json)

확인일: 2027-01-02

# 문맥은 아직 없다

[임베딩](README.md) · 이전: [비슷한 토큰은 가까운가](03-similar.md) · 다음: [위치가 필요한 이유](05-position.md)

입력 임베딩은 토큰마다 고정입니다. 같은 토큰이면 문장이 달라도 같은 목록을 꺼냅니다. 그런데 모델은 같은 단어라도 문장에 따라 다르게 이어 씁니다. 그 차이는 임베딩 표 다음의 층이 앞뒤 토큰을 섞은 결과입니다.

## 같은 토큰, 다른 이어 쓰기

2026-12-31에 `qwen3:0.6b`에 문장을 넣고, 템플릿 없이 temperature 0으로 이어 쓰게 했습니다.

| 입력 | 공통 토큰 | 이어 쓴 글 |
| --- | --- | --- |
| The river bank was | ` bank`, 번호 6073 | ` a place of great importance to the people of the region.` |
| The bank loan was | ` bank`, 번호 6073 | ` issued by the bank, and the bank loan was issued by` |
| 나는 배를 먹고 | ` 배`, 번호 73669 | ` 싶어요. 하지만 배가 너무 커서 배` |
| 나는 배를 타고 | ` 배`, 번호 73669 | ` 나서야 해요. 이는 배가 너무 오` |

영어 두 문장의 ` bank`는 번호가 같고, 따라서 입력 목록도 같습니다. 이어 쓴 글은 달랐습니다. 강 쪽 문장은 장소 이야기로, 대출 쪽 문장은 은행 이야기로 이어졌습니다.

한국어 `배`도 두 문장에서 번호가 같습니다. `먹고` 쪽은 “먹고 싶어요”로 이어져 음식 쪽 쓰임에 가깝습니다. `타고` 쪽은 “나서야 해요”로 이어져, 이 작은 모델이 배를 탄다는 뜻을 또렷이 살렸다고 보기는 어렵습니다. 그래도 두 입력의 ` 배` 목록이 같다는 점은 확인됩니다. 이어 쓴 글이 달라진다면, 그 원인은 표의 출발 목록이 아니라 문장 전체입니다.

## 한국어가 흐리면 영어로 다시 본다

`배`의 이어 쓰기가 흐린 것이 문맥 설명의 실패인지, 이 모델의 한국어 이어 쓰기 문제인지 가르려고 같은 날 영어로 다시 쟀습니다. 설정은 위와 같습니다. 템플릿 없이 temperature 0, seed 0, `num_predict` 12입니다. 같은 설정을 두 번 실행했고, 아래 이어 쓴 글은 두 번 모두 같았습니다.

영어의 `pear`와 `boat`는 서로 다른 토큰입니다. ` 배`처럼 같은 출발 목록을 비교하는 실험은 아닙니다. 이 모델이 영어에서 두 뜻을 이어 쓰는지만 봅니다.

| 입력 | 토큰 | 이어 쓴 글 |
| --- | --- | --- |
| I ate a pear | ` pear`, 번호 37690 | `, and I have 100 grams of fruit.` |
| I rode a boat | ` boat`, 번호 15328 | ` on the lake, and I saw a boat that was going` |

`boat` 쪽은 호수와 배 이야기로 이어졌습니다. `pear` 쪽은 과일 쪽으로 갔지만, 먹은 배 이야기를 자연스럽게 잇지는 못했습니다. 한국어 `타고`보다는 영어 쪽이 뜻을 더 살렸고, 영어라고 해서 이어 쓰기가 항상 정확한 것은 아닙니다.

같은 토큰인지는 영어에서도 확인할 수 있습니다.

| 입력 | 공통 토큰 | 이어 쓴 글 |
| --- | --- | --- |
| I poured water from the pitcher | ` pitcher`, 번호 40970 | ` into a glass, and the glass is full of water.` |
| The pitcher threw the ball | ` pitcher`, 번호 40970 | `, and the ball was in the air for a few seconds` |
| The crane stood by the river | ` crane`, 번호 72947 | `bank, its frame was a bit of a mess. The` |
| The crane lifted the beam | ` crane`, 번호 72947 | `, and the beam was lifted by the crane's lifting mechanism` |
| The bat flew | ` bat`, 번호 15743 | ` from the first to the second, then to the third,` |
| He swung the bat | ` bat`, 번호 15743 | ` and the bat was swinging in the air. He was a` |

`pitcher`는 물병 쪽과 투수 쪽으로 갈렸습니다. `crane`도 강가의 대상과 들어 올리는 기계 쪽으로 나뉘었습니다. 두 문장의 공통 토큰 번호는 같습니다. `bat`는 방망이 쪽은 이어졌지만, 날아가는 동물 쪽은 순서를 세는 문장으로 빠졌습니다.

이 작은 모델은 [실험 보고서](../07-report.md)에서도 한국어 사실 질문 20개 중 4개, 영어 20개 중 18개를 맞혔습니다. `배` 예문이 흐렸던 것은 같은 토큰의 입력 목록이 달라서가 아니라, 한국어 문맥을 안정적으로 이어 쓰지 못했기 때문으로 보는 편이 맞습니다. 같은 토큰의 이어 쓰기가 문맥에 따라 갈리는지는 영어 `bank`와 `pitcher`에서 더 잘 보입니다.

## 모델이 하는 일

1. 토크나이저가 글을 번호로 나눕니다.
2. 임베딩 표가 번호마다 숫자 목록을 꺼냅니다. 여기까지는 이번 문장의 뜻이 없습니다.
3. 위치 정보를 넣습니다. `qwen3:0.6b`에서는 임베딩 목록에 더하지 않고, attention 안의 query와 key에 넣습니다.
4. attention이 앞 토큰의 정보를 섞습니다. `river`가 앞에 있으면 `bank`의 목록이 강 쪽으로 기울 수 있습니다. 이 계산은 [Attention](../attention/README.md)에 나눠 적었습니다.
5. 마지막 목록으로 다음 토큰의 점수를 냅니다.

입력 임베딩을 “이 단어의 뜻”이라고 부르면 3번과 4번이 빠집니다. 뜻이 문장 안에서 정해진다는 말은, 같은 출발 목록이 층을 지나며 달라진다는 뜻입니다.

## 확인 질문

- `The river bank was`와 `The bank loan was`에서 ` bank`의 입력 목록이 같은 이유는?
- 입력 목록이 같은데 이어 쓴 글이 달라질 수 있는 이유는?
- 작은 모델의 이어 쓰기 한 번으로 단어의 뜻을 안다고 말하기 어려운 이유는?

## 출처

- [임베딩 측정 결과](../../../lab/results/2026-12-31/embeddings.json)
- [영어 문맥 이어 쓰기](../../../lab/results/2026-12-31/context-en.json)
- [Attention](../03-attention.md)
- [생성](../05-generation.md)
- [실험 보고서](../07-report.md)

확인일: 2026-12-31

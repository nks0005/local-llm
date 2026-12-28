# 생성

[LLM 원리](README.md) · 이전: [Transformer 블록](04-transformer-block.md) · 다음: [토크나이저 비교](06-tokenizer-comparison.md)

LLM은 답을 한 번에 쓰지 않습니다. **다음 토큰 하나**를 고르고, 그 토큰을 입력 뒤에 붙여 다시 다음 토큰을 고르는 일을 반복합니다. 생성 파라미터, 속도 지표, thinking 토큰이 모두 이 반복에서 나옵니다.

## 토큰 하나를 고르는 과정

1. 지금까지의 토큰을 모델에 통과시켜 마지막 위치의 점수(logits)를 얻습니다. 어휘 크기만큼, Qwen3라면 151,936개입니다.
2. softmax로 점수를 합이 1인 확률로 바꿉니다.
3. 확률에 따라 토큰 하나를 고릅니다.
4. 고른 토큰이 종료 토큰(EOS)이거나 최대 길이(`num_predict`)에 닿으면 멈춥니다. Ollama 응답의 `done_reason`이 멈춘 이유입니다.

학습도 같은 구조입니다. 사전학습은 대량의 글에서 "다음 토큰"을 맞히도록, 정답 토큰의 확률이 커지는 방향으로 가중치를 조금씩 고칩니다. 모델이 "아는 것"은 이 예측을 잘하기 위해 가중치에 남은 패턴입니다.

## 생성 파라미터가 하는 일

생성 파라미터는 가중치를 바꾸지 않고 3번 "고르는 방식"만 바꿉니다. 각 값의 표는 [파라미터](../02-parameters.md#생성-파라미터)에 있습니다.

- **greedy**: 항상 확률이 가장 높은 토큰을 고릅니다. 결정적이지만 같은 말을 되풀이하기 쉽습니다.
- **temperature**: 점수를 T로 나눈 뒤 softmax를 합니다. T가 1보다 작으면 높은 확률 쪽으로 더 쏠리고, 크면 분포가 평평해집니다.
- **top_k, top_p, min_p**: 고르기 전에 후보를 잘라 냅니다. 확률이 낮은 이상한 토큰이 뽑히는 것을 막습니다.
- **seed**: 고르는 난수를 고정합니다. 같은 seed라도 런타임·하드웨어·배치가 다르면 결과가 달라질 수 있습니다([검증](../10-verification.md)).

## 두 단계: 입력 읽기와 생성

| 단계 | 하는 일 | Ollama 응답 필드 |
| --- | --- | --- |
| 입력 읽기 (prefill) | 입력 토큰 전체를 한꺼번에 계산하고 KV cache를 채움 | `prompt_eval_count`, `prompt_eval_duration` |
| 생성 (decode) | 토큰을 하나씩 만듦. 새 토큰만 계산하고 앞부분은 KV cache를 재사용 | `eval_count`, `eval_duration` |

두 단계는 느려지는 이유가 다릅니다.

- **입력 읽기**는 토큰들을 병렬로 계산하므로 GPU의 연산 능력이 중요합니다. 입력이 길수록 attention 계산이 빠르게 늘어 첫 토큰이 늦어집니다.
- **생성**은 토큰 하나를 만들 때마다 가중치 전체를 메모리에서 읽어야 합니다. 계산보다 읽기가 병목이 되기 쉬워서, 보통 메모리 대역폭이 생성 속도를 정합니다. 양자화로 가중치를 줄이면 생성이 빨라지는 이유입니다.

생성 속도는 응답 필드로 직접 계산합니다(시간 단위는 나노초).

```text
생성 속도(tokens/s) = eval_count / eval_duration × 10⁹
입력 처리 속도(tokens/s) = prompt_eval_count / prompt_eval_duration × 10⁹
```

속도를 비교하는 방법은 [성능](../11-performance.md)에 있습니다.

## thinking도 생성한 토큰이다

thinking 모드의 추론 내용도 같은 방식으로 한 토큰씩 생성한 토큰입니다. 답의 품질이 오를 수 있지만, 그만큼 시간과 컨텍스트를 씁니다. Ollama 응답에서는 `thinking` 필드로 따로 옵니다([런타임 설정](../05-runtime-settings.md#thinking-모드)).

## Ollama로 확률 보기

`/api/generate`에 `logprobs: true`와 `top_logprobs`를 주면, 생성한 토큰마다 로그 확률과 그 자리의 상위 후보들을 받을 수 있습니다.

```bash
curl http://localhost:11434/api/generate -d '{
  "model": "qwen3:0.6b",
  "prompt": "대한민국의 수도는",
  "stream": false,
  "logprobs": true,
  "top_logprobs": 5,
  "options": { "num_predict": 5, "temperature": 0 }
}'
```

같은 요청을 temperature 0과 1로 각각 여러 번 보내, 후보 확률이 그대로인데 고르는 결과만 달라지는 것을 확인합니다.

## 확인 질문

- 출력 1,000토큰짜리 답이 입력 1,000토큰을 읽는 것보다 오래 걸리는 이유는?
- temperature를 0에 가깝게 내리면 top_p는 결과에 영향을 주는가?
- 같은 모델을 Q8에서 Q4로 바꿨을 때 입력 처리 속도와 생성 속도 중 어느 쪽이 더 크게 변할 것으로 예상하는가?

## 출처

- [Vaswani et al., Attention Is All You Need, arXiv:1706.03762](https://arxiv.org/abs/1706.03762)
- [Ollama API: Generate a response](https://docs.ollama.com/api/generate)
- [Ollama Modelfile](https://docs.ollama.com/modelfile)

확인일: 2026-12-27

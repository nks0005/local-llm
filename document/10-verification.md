# 검증

로컬 LLM에서 먼저 고정할 것은 “같은 조건이면 비교할 수 있는가”입니다. 그다음이 “그 답이 맞는가”입니다. 출력이 매번 같다는 사실만으로는 코드가 맞다고 볼 수 없습니다.

## 세 가지를 나눠 본다

| 질문 | 확인하는 것 | 통과 기준의 예 |
| --- | --- | --- |
| 재현되는가 | 같은 입력과 같은 설정에서 결과가 다시 나오는가 | 같은 프롬프트를 여러 번 넣었을 때 출력 또는 테스트 결과가 기록과 같음 |
| 맞는가 | 요구한 동작이 실제로 되는가 | 컴파일, 단위 테스트, 실패해야 하는 입력 |
| 조건이 같은가 | 모델, 양자화, 런타임, 샘플링, 컨텍스트가 비교 대상과 같은가 | 기록한 설정표 |

같은 문자열이 나와도 테스트가 실패하면 틀린 답입니다. 문자열이 달라도 두 프로그램이 같은 테스트를 통과하면, 코딩에서는 둘 다 맞은 답일 수 있습니다. HumanEval 논문은 참조 코드와 글자가 같은지를 보는 BLEU가 기능적 정확성과 어긋날 수 있다고 적습니다. 코드는 단위 테스트를 통과하는지를 봅니다.

## 같은 입력이 같은 출력을 내려면

샘플링이 끼면 같은 질문도 답이 달라집니다. temperature가 0보다 크면 다음 토큰을 확률로 고릅니다. 비교 실험에서는 seed를 고정합니다. Ollama Modelfile의 seed 설명도, 특정 숫자를 주면 같은 프롬프트에 같은 텍스트를 만든다고 적습니다.

temperature를 0으로 두거나 greedy로 가장 높은 확률 토큰만 골라도, 실제 추론 결과가 항상 같지는 않습니다. Thinking Machines Lab의 2025년 9월 글은 temperature 0에서도 API와 vLLM, SGLang 추론이 실무에서 결정적이지 않았다고 정리합니다. 글이 지목한 주된 이유는 요청마다 서버의 배치 크기가 달라지고, 커널이 배치 크기에 따라 같은 원소의 계산 결과를 바꿀 수 있다는 점입니다. 부동소수점 덧셈은 순서에 따라 값이 달라집니다.

로컬에서 혼자 쓰는 llama.cpp나 Ollama는 동시 사용자가 없어서, 서버 부하 때문에 배치가 바뀌는 경우는 줄어듭니다. 그래도 아래가 바뀌면 같은 입력의 결과가 달라질 수 있습니다.

- 런타임 버전과 빌드 옵션
- CPU 스레드 수, GPU 백엔드
- 컨텍스트 길이, 배치 크기
- 채팅 템플릿과 thinking 설정
- 양자화 파일
- seed와 샘플링 값

그래서 “같은 값”을 보기 전에 설정표를 먼저 고정합니다. 한 번 실행한 결과만 남기지 말고, 같은 설정을 여러 번 반복해 출력이 유지되는지 적습니다.

## 로컬에서 하는 최소 검증

1. 모델 파일, 런타임 버전, 컨텍스트, temperature, top_p, top_k, seed, thinking을 기록합니다.
2. 이미 답을 아는 질문 몇 개를 같은 설정으로 여러 번 실행합니다.
3. 출력 문자열이 같은지 적습니다. 코딩 답은 문자열 일치와 별도로 실행합니다.
4. 정상 입력과, 실패해야 하는 입력을 같이 넣습니다.
5. 설정은 한 번에 하나만 바꿉니다.

코딩 작업의 최소 세트는 [코딩용 로컬 LLM](07-coding.md)과 [세팅할 때 볼 것](06-setup-checklist.md)에 있습니다. 속도 측정은 [성능](11-performance.md), 모델끼리의 비교 규칙은 [비교](12-comparison.md)에 있습니다. 실행 중 속도와 메모리를 보는 화면은 [대시보드](13-dashboard.md)에 있습니다. 테스트 통과와 출력 일치는 아래 기록에 남깁니다.

## 양자화가 원본과 얼마나 달라졌는가

생성 문장만 보면 양자화 손실을 놓치기 쉽습니다. llama.cpp는 원본과 양자화 모델의 다음 토큰 분포를 비교합니다.

- perplexity: 주어진 글에서 다음 토큰을 얼마나 잘 맞히는지. 낮을수록 그 글에 대한 예측이 좋다는 뜻입니다.
- KL divergence: 원본 분포와 양자화 분포가 얼마나 다른지. 0이면 분포가 같습니다.

llama.cpp 문서는 perplexity를 토크나이저가 다른 모델끼리 직접 비교하지 말라고 합니다. 파인튜닝 뒤에는 사람이 보기에 답이 좋아져도 perplexity가 올라갈 수 있다고도 적습니다. llama.cpp 안에서 perplexity와 KL divergence는 주로 FP16 대비 양자화 손실을 볼 때 씁니다. 기여자 관례의 기본 글은 Wikitext-2 test set입니다.

명령 이름은 `llama-perplexity`입니다. 문서 예시의 옛 이름 `perplexity`와 같은 도구입니다.

```bash
llama-perplexity -m model-f16.gguf -f wiki.test.raw --kl-divergence-base logits.kld
llama-perplexity -m model-Q4_K_M.gguf --kl-divergence-base logits.kld --kl-divergence
```

logit 파일은 큽니다. llama.cpp 문서는 Wikitext-2 기준으로 LLaMA 2는 11 GiB, LLaMA 3는 37 GiB라고 적습니다. KL divergence가 작아도, 실제 코딩 테스트 통과율은 따로 확인합니다.

## 기록할 항목

```text
날짜:
모델 파일과 해시 또는 태그:
양자화:
런타임과 버전:
컨텍스트:
temperature / top_p / top_k / min_p:
seed:
thinking:
반복 횟수:
출력 일치 횟수:
통과한 테스트:
실패한 테스트:
메모:
```

## 출처

- [Ollama Modelfile](https://docs.ollama.com/modelfile)
- [Thinking Machines Lab, Defeating Nondeterminism in LLM Inference](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/)
- [llama.cpp perplexity README](https://github.com/ggml-org/llama.cpp/blob/master/tools/perplexity/README.md)
- [HumanEval, arXiv:2107.03374](https://arxiv.org/abs/2107.03374)

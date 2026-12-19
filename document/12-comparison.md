# 비교

모델 비교는 점수 하나를 고르는 일이 아닙니다. 같은 조건에서, 내가 맡길 작업의 통과율을 보는 일입니다.

## 비교 전에 고정할 것

- 같은 질문과 같은 입력 파일
- 같은 채팅 템플릿
- 같은 컨텍스트 길이
- 같은 샘플링 값과 seed
- 같은 thinking 설정
- 같은 런타임과 하드웨어
- 같은 성공 기준

하나라도 다르면, 점수 차이를 모델 차이로 읽기 어렵습니다. EleutherAI lm-evaluation-harness는 공개된 프롬프트로 재현과 비교를 맞추는 것을 목표로 합니다. 그래도 하드웨어, 정밀도, 배치 크기가 바뀌면 결과가 흔들릴 수 있다는 보고가 있습니다. 비교 기록에는 모델 이름과 함께 실행 조건을 남깁니다.

재현성 확인은 [검증](10-verification.md), 속도는 [성능](11-performance.md)을 봅니다.

## 코딩에서 쓰는 공개 벤치마크

| 벤치마크 | 무엇을 보나 | 읽을 때 주의할 점 |
| --- | --- | --- |
| HumanEval | 164개 Python 함수 문제의 단위 테스트 통과 | 문제가 공개된 지 오래됨. 공식 저장소는 현재 유지보수 중단 상태 |
| LiveCodeBench | 대회 문제를 계속 모으고, 생성·수정·실행·테스트 출력 예측을 봄 | release 버전과 날짜 구간을 같이 적어야 함 |
| SWE-bench | 실제 GitHub 이슈를 고치는 패치가 Fail-to-Pass 테스트를 통과하는지 | 모델 점수와 에이전트 시스템 점수가 한 표에 섞일 수 있음 |

HumanEval 논문의 `pass@k`는 문제마다 샘플 k개를 만들고, 그중 하나라도 단위 테스트를 통과하면 그 문제를 푼 것으로 셉니다. 논문은 분산을 줄이려고 n개를 만든 뒤 불편 추정량을 씁니다. 로컬에서 한 번만 생성한 결과를 pass@1처럼 부르려면, 생성 횟수와 temperature를 같이 적습니다.

LiveCodeBench는 문제 공개일을 붙여 두고, 모델의 학습 시점 이후에 나온 문제만 골라 볼 수 있게 합니다. 공식 저장소는 release마다 문제 수와 기간이 다르다고 적습니다. 확인 시점의 `release_v6`는 2023년 5월부터 2025년 4월까지 1055문제입니다. 기본 코드 생성 설정은 `n=10`, `temperature=0.2`이고, `pass@1`과 `pass@5`를 계산합니다. 저장소는 HumanEval에서 잘해도 LiveCodeBench에서는 그렇지 않은 모델이 있었다고 적습니다.

SWE-bench는 코드베이스와 이슈를 주고, 모델이 만든 패치로 테스트를 다시 돌립니다. SWE-bench Verified는 사람이 검토한 500문제입니다. 공식 Verified 페이지는 전체 리더보드가 에이전트, RAG, 여러 번 시도하는 시스템을 함께 비교한다고 적습니다. 언어 모델만 비교할 때는 mini-SWE-agent와 bash 환경만 쓰는 별도 설정이 있습니다. 같은 페이지는 mini-SWE-agent 1.x와 2.x 결과를 서로 바로 비교하지 않아도 된다고 적습니다. 1.x는 temperature를 0.0으로 두고, 2.x는 temperature를 설정하지 않습니다.

## 요즘 비교에서 자주 빠지는 조건

공개 점수 옆에는 아래가 붙어 있는 경우가 많습니다.

- 모델 단독인지, 도구와 에이전트 루프를 포함한 시스템인지
- thinking 또는 reasoning effort
- temperature와 샘플 수
- 컨텍스트 길이와 출력 길이 상한
- 벤치마크 release와 날짜 구간
- 스캐폴드 버전

조건이 다른 두 점수는 순위를 매기지 않습니다. 모델 카드의 자체 점수와 독립 측정도 조건이 다르면 나란히 두지 않습니다.

## 로컬 비교 세트

공개 벤치마크는 참고용입니다. 실제로 쓸 모델은 내 작업으로 다시 고릅니다.

1. 짧은 함수 3개. 이미 정답 테스트가 있는 것.
2. 경계 조건이 있는 함수 2개.
3. 저장소의 짧은 파일 설명 1개. 원문과 대조합니다.
4. 실패해야 하는 입력 1개.

각 모델마다 같은 설정을 반복 실행하고, 아래를 표로 남깁니다.

| 모델 | 양자화 | 출력 일치 | 테스트 통과 | tg tokens/s | 메모리 |
| --- | --- | ---: | ---: | ---: | --- |
|  |  |  |  |  |  |

통과 수가 같고 속도만 다르면 빠른 쪽을 고릅니다. 통과 수가 다르면, 빠른 쪽이 자주 틀리는 실패 사례를 먼저 봅니다.

## 출처

- [HumanEval, arXiv:2107.03374](https://arxiv.org/abs/2107.03374)
- [openai/human-eval](https://github.com/openai/human-eval)
- [LiveCodeBench](https://github.com/LiveCodeBench/LiveCodeBench)
- [SWE-bench](https://github.com/SWE-bench/SWE-bench)
- [SWE-bench Verified](https://www.swebench.com/verified.html)
- [lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness)
- [Thinking Machines Lab, Defeating Nondeterminism in LLM Inference](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/)

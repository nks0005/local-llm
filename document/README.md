# document

로컬 LLM 세팅과 검증 지식 모음입니다.

## 읽는 순서

### 실행

1. [로컬 LLM이란](01-overview.md)
2. [파라미터](02-parameters.md)
3. [하드웨어와 메모리](03-hardware-memory.md)
4. [양자화](04-quantization.md)
5. [런타임 설정](05-runtime-settings.md)
6. [세팅할 때 볼 것](06-setup-checklist.md)

### 용도와 조정

7. [코딩용 로컬 LLM](07-coding.md)
8. [파인튜닝](08-finetuning.md)
9. [로컬 튜닝](09-local-tuning.md)

### 검증과 비교

10. [검증](10-verification.md)
11. [성능](11-performance.md)
12. [비교](12-comparison.md)
13. [대시보드](13-dashboard.md)

### 모델

- [모델](model/README.md)
- [Qwen](model/qwen.md)

### 원리

- [학습 지도](map/load.md)
- [LLM 원리](llm/README.md): 토큰, 임베딩, attention, Transformer 블록, 생성
- [토크나이저](llm/tokenizer/README.md): 목록, 없는 글자, 어휘 크기, 논문
- [임베딩](llm/embedding/README.md): 표 조회, 비슷한 토큰, 문맥, 위치, 초기 위치 인코딩, RoPE, 실측
- [Attention](llm/attention/README.md): Query·Key·Value, 점수, 섞기, causal mask, 헤드, KV cache, 길이 비용
- [LLM 백도어](llm/08-backdoor-report.md): 공격 분류, 탐지와 방어 연구
- [토크나이저 다음 경로](llm/09-path-report.md): 토크나이저 다음은 임베딩이고, attention은 그다음이라는 정리

모델을 고른 뒤에는 10번부터 다시 봅니다. 같은 조건에서 결과가 재현되는지, 테스트가 통과하는지, 속도와 메모리가 쓸 만한지를 따로 확인합니다. 실행 중인 속도와 메모리를 계속 보려면 13번의 화면을 둡니다. 테스트 통과와 출력 일치는 검증 기록에 남깁니다.

## 출처

각 문서 끝에 확인한 출처를 적었습니다. 전체 목록은 [sources.md](sources.md)에 있습니다.

# local-llm

로컬 LLM을 설치하고, 파라미터를 읽고, 추론 설정과 파인튜닝을 판단하고, 결과를 검증·비교하기 위한 노트 저장소입니다.

코드보다 문서가 중심입니다. 모델 가중치와 비밀값은 저장소에 넣지 않습니다.

## 문서

읽는 순서는 [document/README.md](document/README.md)에 있습니다.

| 문서 | 내용 |
| --- | --- |
| [01. 로컬 LLM이란](document/01-overview.md) | 로컬 실행의 범위, 추론과 학습의 차이 |
| [02. 파라미터](document/02-parameters.md) | 모델 파라미터, MoE, 컨텍스트, 생성 파라미터 |
| [03. 하드웨어와 메모리](document/03-hardware-memory.md) | RAM, VRAM, 디스크, KV cache |
| [04. 양자화](document/04-quantization.md) | GGUF, `Q4_K_M`, 품질과 용량 |
| [05. 런타임 설정](document/05-runtime-settings.md) | Ollama, llama.cpp, 컨텍스트 설정 |
| [06. 세팅할 때 볼 것](document/06-setup-checklist.md) | 모델 선택 전에 확인할 항목 |
| [07. 코딩용 로컬 LLM](document/07-coding.md) | 코드 분석·개발에 쓸 때의 제약 |
| [08. 파인튜닝](document/08-finetuning.md) | full fine-tune, LoRA, QLoRA |
| [09. 로컬 튜닝](document/09-local-tuning.md) | 프롬프트, 샘플링, 양자화, 어댑터를 고르는 순서 |
| [10. 검증](document/10-verification.md) | 재현성, 정답 여부, 양자화 손실 |
| [11. 성능](document/11-performance.md) | prompt 처리 속도, 생성 속도, 메모리 |
| [12. 비교](document/12-comparison.md) | 같은 조건의 비교, 공개 벤치마크를 읽는 법 |
| [13. 대시보드](document/13-dashboard.md) | Grafana로 실행 중 속도와 메모리를 보는 설계 |
| [Qwen](document/model/qwen.md) | 확인한 날짜의 Qwen 공개 모델과 로컬에서 볼 항목 |

## 기준

- 숫자는 공식 문서, 논문, 모델 카드에서 확인한 값만 적습니다.
- 벤치마크는 측정 조건이 다르면 서로 비교하지 않습니다.
- 모델 순위는 자주 바뀌므로, 특정 모델을 영구 추천으로 두지 않습니다.

확인 날짜: 2026-12-19. 대시보드 문서는 2026-12-20, Qwen 문서는 2026-12-21에 확인했습니다.

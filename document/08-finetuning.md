# 파인튜닝

파인튜닝은 이미 학습된 모델을 내 데이터에 맞게 추가로 학습하는 작업입니다. 말투, 출력 형식, 특정 도메인 용어를 고정하고 싶을 때 검토합니다.

먼저 확인할 질문이 있습니다.

- 프롬프트와 예시만으로 해결되는가
- 검색으로 관련 문서를 넣어 주면 해결되는가
- 그래도 모델이 반복해서 같은 형식을 틀리는가

앞의 두 가지로 해결되면 파인튜닝보다 비용이 작습니다. 파인튜닝은 데이터 준비, 학습, 평가, 배포를 모두 다시 해야 합니다.

## 방법 비교

| 방법 | 무엇을 학습하나 | 메모리 | 결과물 |
| --- | --- | --- | --- |
| Full fine-tuning | 모델 전체 가중치 | 가장 큼 | 전체 모델 |
| LoRA | 작은 저랭크 어댑터 | 상대적으로 작음 | 어댑터 |
| QLoRA | 4비트로 고정한 기본 모델 + LoRA | LoRA보다 더 작음 | 어댑터 |

### Full fine-tuning

모든 파라미터를 업데이트합니다. 품질을 끌어올릴 여지가 크지만, gradient와 optimizer 상태까지 저장해야 해서 개인 GPU에서는 작은 모델이 아니면 부담이 큽니다.

### LoRA

LoRA는 기본 가중치를 고정하고, 각 층에 작은 행렬 A와 B를 추가해 그 변화량만 학습합니다.

논문은 GPT-3 175B 기준으로, Adam을 쓴 full fine-tuning보다 학습 파라미터를 10,000배 줄이고 GPU 메모리를 3배 줄였다고 보고합니다. 학습이 끝난 어댑터는 기본 가중치에 합칠 수 있어서, 합친 뒤에는 추가 추론 지연이 없습니다.

PEFT에서 자주 보는 값:

| 값 | 의미 |
| --- | --- |
| `r` | 랭크. 클수록 어댑터가 커지고 표현력이 늘어남 |
| `lora_alpha` | 어댑터 스케일 |
| `target_modules` | 어댑터를 붙일 층 |
| `lora_dropout` | 과적합을 줄이기 위한 dropout |
| `target_modules="all-linear"` | 선형 층 전부에 LoRA를 붙임 |

Hugging Face PEFT 문서는 QLoRA 스타일 학습에서 선형 층 전체에 LoRA를 붙이도록 `all-linear`를 안내합니다.

### QLoRA

QLoRA는 기본 모델을 4비트로 양자화해 고정하고, 그 위에 LoRA를 학습합니다. 양자화된 가중치는 gradient로 직접 업데이트하지 않기 때문에, 학습되는 것은 어댑터입니다.

논문의 핵심 구성:

- NF4: 정규분포에 가까운 가중치를 위한 4비트 자료형
- double quantization: 양자화 상수까지 다시 양자화
- paged optimizer: 메모리 급증 때 optimizer 상태를 CPU 메모리로 넘김

논문은 이 방법으로 65B 모델을 단일 48GB GPU에서 파인튜닝했다고 보고합니다. 같은 논문의 full 16-bit fine-tuning 기준은 780GB가 넘는 메모리였습니다.

논문 Figure 6의 학습 메모리 예시는 batch size 1, sequence length 512, gradient checkpointing 조건입니다. 아래 표의 모델, 어댑터, optimizer 값은 그 그림의 MB 표시입니다. 그림에는 입력 gradient와 weight gradient도 따로 있습니다.

| LLaMA | 총 메모리 | 모델 가중치 | 어댑터 | optimizer |
| --- | ---: | ---: | ---: | ---: |
| 7B | 6.9 GB | 5046 MB | 288 MB | 1152 MB |
| 13B | 11.3 GB | 8476 MB | 450 MB | 1800 MB |
| 33B | 24.7 GB | 19302 MB | 877.5 MB | 3510 MB |
| 65B | 45.0 GB | 37074 MB | 1440 MB | 5760 MB |

배치를 키우거나 시퀀스를 길게 하면 activation 메모리가 늘어납니다. 위 숫자를 긴 컨텍스트 학습의 보장값으로 쓰면 안 됩니다. 논문도 33B는 24GB에 딱 맞지 않아 paged optimizer가 필요하다고 적습니다.

Transformers 문서는 4비트 학습에 NF4를 쓰라고 안내합니다. double quantization은 파라미터당 약 0.4비트를 추가로 줄일 수 있다고 설명합니다.

## 데이터

파인튜닝 품질은 학습 코드보다 데이터에서 갈리는 경우가 많습니다.

- 입력과 원하는 출력을 같은 형식으로 맞춥니다.
- 학습에 쓰지 않은 평가 세트를 따로 둡니다.
- 중복 샘플, 잘못된 라벨, 비밀값을 제거합니다.
- 너무 적은 데이터로 여러 epoch를 돌리면 학습 문장만 외울 수 있습니다.

코딩 모델을 파인튜닝한다면, 정답 코드와 함께 그 코드가 통과해야 하는 테스트를 평가에 남깁니다.

## 학습 전에 정할 것

1. 기본 모델과 라이선스
2. 학습 목표: 형식 고정인지, 도메인 지식인지
3. 평가 질문과 통과 기준
4. 최대 시퀀스 길이
5. LoRA rank와 대상 층
6. 학습 후 어댑터만 쓸지, 기본 모델에 합칠지

## 학습 후에 볼 것

- 평가 세트에서 목표 형식을 지키는지
- 원래 잘하던 일반 질문의 품질이 떨어지지 않았는지
- 학습 데이터 문장을 그대로 반복하지 않는지
- 추론 런타임이 어댑터 또는 병합 모델을 읽을 수 있는지

GGUF로 로컬 추론만 할 계획이면, 학습은 Hugging Face 가중치와 PEFT로 하고, 배포 전에 GGUF 변환과 양자화를 따로 합니다. 학습용 4비트 체크포인트와 추론용 GGUF는 같은 파일이 아닙니다.

## 출처

- [LoRA, arXiv:2106.09685](https://arxiv.org/abs/2106.09685)
- [QLoRA, arXiv:2305.14314](https://arxiv.org/abs/2305.14314)
- [Hugging Face PEFT LoRA](https://huggingface.co/docs/peft/main/en/conceptual_guides/lora)
- [PEFT quantization](https://huggingface.co/docs/peft/developer_guides/quantization)
- [Transformers fine-tune a quantized model](https://huggingface.co/docs/transformers/quantization/finetune)
- [Transformers bitsandbytes](https://huggingface.co/docs/transformers/quantization/bitsandbytes)

# 파라미터

“파라미터”는 문맥에 따라 두 가지를 가리킵니다.

1. **모델 파라미터**: 학습으로 정해진 가중치의 개수
2. **생성·런타임 파라미터**: 답을 만들 때 사람이 조절하는 값

둘을 섞으면 “7B 모델을 temperature 0.2로 돌린다” 같은 문장이 헷갈립니다. 앞의 7B는 모델 크기이고, 뒤의 0.2는 생성 설정입니다.

## 모델 파라미터

파라미터는 모델이 학습한 숫자의 개수입니다. `7B`는 약 70억 개라는 뜻입니다.

파라미터 수가 늘면 보통 다음이 같이 커집니다.

- 모델이 담을 수 있는 패턴의 양
- 가중치 파일 크기
- 추론에 필요한 메모리

다만 파라미터 수만으로 품질이 정해지지는 않습니다. 학습 데이터, 토크나이저, 아키텍처, 양자화, 프롬프트가 함께 작용합니다.

### 파일 크기의 대략

가중치 하나의 저장 비트 수를 알면 파일 크기를 대략 계산할 수 있습니다.

```text
파일 크기 ≈ 파라미터 수 × 가중치당 비트 수 / 8
```

예: 80억 파라미터를 16비트로 저장하면

```text
8e9 × 16 / 8 = 16 GB
```

같은 llama.cpp 문서의 Llama 3.1 8B 측정표에서는 F16이 14.96 GiB입니다. 14.96 GiB는 약 16.1 GB입니다.

같은 문서의 메모리 예시는 “원본 크기”를 따로 적습니다. 8B 원본 크기 32.1 GB는 F16 측정값 14.96 GiB와 다른 숫자입니다.

| 모델 | 원본 크기 | Q4_K_M |
| --- | ---: | ---: |
| 8B | 32.1 GB | 4.9 GB |
| 70B | 280.9 GB | 43.1 GB |

실제 파일은 scale, 임베딩, 출력층 때문에 단순 계산보다 조금 큽니다. 그래도 “파라미터가 늘면 파일이 커진다”는 관계는 유지됩니다. 다운로드 전에는 모델 페이지의 실제 파일 크기를 봅니다.

### Dense와 MoE

| 구조 | 계산 방식 | 메모리 |
| --- | --- | --- |
| Dense | 토큰마다 전체 가중치를 사용 | 전체 파라미터에 비례 |
| MoE | 토큰마다 일부 expert만 사용 | 저장은 전체 expert만큼 필요 |

MoE 이름에 `35B-A3B`처럼 두 숫자가 있으면, 앞은 전체 파라미터, 뒤는 토큰당 활성 파라미터입니다. 활성 파라미터가 작다고 해서 모델 파일이 작아지는 것은 아닙니다. 쓰지 않는 expert도 메모리나 디스크에 있어야 라우팅할 수 있습니다.

일부 최신 모델은 여기에 n-gram 임베딩 테이블을 따로 둡니다. [Qwen4-35B-A3B 모델 카드](https://huggingface.co/Qwen/Qwen4-35B-A3B)는 본체 35B에 3B가 활성화되고, n-gram 임베딩 20B와 MTP 2B가 더해진다고 적습니다. Hugging Face는 이 모델 크기를 57B params로 표시합니다. n-gram 임베딩은 가속기 메모리를 추가로 쓰지 않는다고 카드에 나와 있습니다. llama.cpp는 4 GiB보다 큰 per-layer embedding 같은 텐서를 디스크에서 필요할 때만 읽을 수 있습니다. 이름에 적힌 파라미터 수와 실제 체크포인트 크기가 다를 수 있으므로, 다운로드 전에 파일 크기를 확인합니다.

## 컨텍스트 파라미터

컨텍스트 길이는 모델이 한 번에 볼 수 있는 토큰 수의 상한입니다. 입력, 이전 대화, 생성 중인 출력이 이 한도를 나눠 씁니다.

```text
입력 토큰 + 출력 토큰 ≤ 설정한 컨텍스트
```

모델 카드의 “최대 256K”는 모델이 지원하는 상한입니다. 런타임이 실제로 잡아 주는 길이는 그와 다를 수 있습니다. Ollama는 VRAM에 따라 기본 컨텍스트를 짧게 잡습니다.

- 24 GiB 미만: 4K
- 24–48 GiB: 32K
- 48 GiB 이상: 256K

Ollama 문서는 웹 검색, 에이전트, 코딩 도구처럼 긴 입력이 필요한 작업에 컨텍스트를 최소 64,000 토큰으로 두라고 안내합니다.

컨텍스트를 늘리면 품질이 저절로 좋아지지는 않습니다. 대신 KV cache 메모리가 늘어납니다.

## 생성 파라미터

생성 파라미터는 모델 가중치를 바꾸지 않습니다. 다음 토큰을 고르는 방식만 바꿉니다.

| 이름 | 의미 | 낮출 때 | 높일 때 |
| --- | --- | --- | --- |
| temperature | 확률 분포를 평평하게 만드는 정도 | 더 결정적 | 더 다양함 |
| top_k | 확률 상위 k개만 후보로 둠 | 후보가 좁아짐 | 후보가 넓어짐 |
| top_p | 누적 확률 p까지의 후보만 둠 | 안전한 선택 | 다양한 선택 |
| min_p | 최고 확률 대비 최소 확률 미만 후보를 버림 | 필터가 약함 | 약한 후보를 더 버림 |
| repeat_penalty | 최근 나온 토큰의 반복을 억제 | 1.0이면 비활성 | 반복이 줄어듦 |
| num_predict | 최대 생성 토큰 수 | 답이 일찍 끊길 수 있음 | 긴 답을 허용 |
| seed | 샘플링 난수 고정 | 재현 실험에 사용 | - |

Ollama Modelfile 기준 기본값의 예:

| 파라미터 | 기본값 |
| --- | --- |
| temperature | 0.8 |
| top_k | 40 |
| top_p | 0.9 |
| min_p | 0.0 |
| repeat_penalty | 1.0 |
| num_ctx | 2048 |

모델마다 권장 샘플링 값이 다릅니다. 코딩 모델 카드에 temperature, top_p, top_k가 적혀 있으면 그 값을 먼저 따릅니다.

### temperature와 top_p를 같이 올리지 않기

temperature를 높이면 낮은 확률 토큰도 선택되기 쉽고, top_p를 높이면 후보 집합이 넓어집니다. 둘을 동시에 크게 올리면 답이 산만해지기 쉽습니다. 보통 한쪽을 먼저 바꿉니다.

코드처럼 정답 형식이 좁은 작업은 temperature를 낮게 두는 편이 안정적입니다. 모델 카드가 코딩 작업에 특정 temperature를 지정하면 그 값을 우선합니다.

## 학습 파라미터

파인튜닝에서 자주 보는 값입니다.

| 이름 | 의미 |
| --- | --- |
| learning rate | 한 번에 가중치를 얼마나 움직일지 |
| batch size | 한 스텝에 넣는 샘플 수 |
| gradient accumulation | 여러 작은 배치의 gradient를 모아 한 번 업데이트 |
| epoch | 학습 데이터를 몇 바퀴 도는지 |
| sequence length | 학습 샘플의 최대 토큰 길이 |
| LoRA rank `r` | 어댑터 행렬의 랭크. 클수록 학습 파라미터가 늘어남 |
| LoRA alpha | 어댑터 업데이트의 스케일 |

추론 메모리와 학습 메모리는 별개입니다. 7B 모델을 4비트로 추론할 수 있어도, 같은 모델을 full fine-tune할 수 있다는 뜻은 아닙니다.

## 출처

- [llama.cpp quantize README](https://github.com/ggml-org/llama.cpp/blob/master/tools/quantize/README.md)
- [llama.cpp CLI](https://github.com/ggml-org/llama.cpp/blob/master/tools/cli/README.md)
- [Ollama context length](https://docs.ollama.com/context-length)
- [Ollama Modelfile](https://docs.ollama.com/modelfile)
- [LoRA paper, arXiv:2106.09685](https://arxiv.org/abs/2106.09685)
- [Hugging Face PEFT LoRA](https://huggingface.co/docs/peft/main/en/conceptual_guides/lora)
- [Qwen4-35B-A3B model card](https://huggingface.co/Qwen/Qwen4-35B-A3B)

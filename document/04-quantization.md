# 양자화

양자화는 모델 가중치를 더 적은 비트로 저장하는 작업입니다. 파일과 메모리가 줄고, 대신 원래 가중치와의 오차가 생깁니다.

llama.cpp는 이 오차를 perplexity나 KL divergence로 측정하라고 안내합니다. 숫자가 작을수록 원본과 가깝습니다. 다만 그 수치는 특정 모델과 특정 텍스트의 결과입니다. 측정 방법과, 그 숫자만으로 코딩 품질을 판단하지 않는 이유는 [검증](10-verification.md)에 있습니다.

## 이름 읽는 법

GGUF 파일 이름의 예: `Q4_K_M`

| 부분 | 의미 |
| --- | --- |
| `Q` | quantized |
| `4` | 대부분의 가중치를 약 4비트로 저장 |
| `K` | k-quant. 256개 가중치를 super-block으로 묶는 방식 |
| `M` | medium mix. 일부 민감한 텐서를 더 높은 비트로 둠 |
| `S` | small mix. `M`보다 파일이 조금 작음 |
| `IQ` | importance matrix를 쓰는 i-quant |

`Q4_K_M`이라고 해서 파일 전체가 정확히 4.0비트는 아닙니다. llama.cpp 문서의 Llama 3.1 8B 측정값은 다음과 같습니다.

| 타입 | bits/weight | 크기 |
| --- | ---: | ---: |
| Q4_K_M | 4.8944 | 4.58 GiB |
| Q5_K_M | 5.7036 | 5.33 GiB |
| Q6_K | 6.5633 | 6.14 GiB |
| Q8_0 | 8.5008 | 7.95 GiB |
| F16 | 16.0005 | 14.96 GiB |

`Q8_0`는 예전 형식입니다. 32개 가중치마다 scale 하나를 두는 단순한 방식이고, 8비트에서는 원본에 가깝습니다.

## 어떤 양자화를 고르나

처음부터 가장 작은 파일을 고르기보다, 메모리에 들어가는 선에서 품질을 봅니다.

| 상황 | 우선 후보 |
| --- | --- |
| 메모리에 여유가 있음 | Q8_0 또는 Q6_K |
| 일반적인 로컬 실행 | Q5_K_M 또는 Q4_K_M |
| 메모리가 빠듯함 | Q4_K_M. 그래도 안 되면 더 작은 모델 |
| 2–3비트 | 실험용. 코딩처럼 정확한 출력이 필요한 작업에는 먼저 품질을 확인 |

작은 모델의 높은 비트 양자화가, 큰 모델의 매우 낮은 비트 양자화보다 나을 수 있습니다. 메모리가 부족하면 양자화를 극단적으로 낮추기 전에 모델 크기부터 한 단계 낮춥니다.

## 다시 양자화하지 않기

이미 양자화된 파일을 다시 양자화하면 품질이 크게 떨어질 수 있습니다. llama.cpp의 `--allow-requantize` 설명도 16비트나 32비트에서 양자화하는 경우보다 품질이 크게 나빠질 수 있다고 경고합니다.

가능하면 원본 16비트 가중치나, 처음부터 원하는 형식으로 배포된 파일을 사용합니다.

## 추론 양자화와 학습 양자화

| 목적 | 흔한 형식 |
| --- | --- |
| 로컬 추론 | GGUF `Q4_K_M`, `Q5_K_M`, `Q8_0` |
| QLoRA 학습 | bitsandbytes 4비트 NF4 |

GGUF로 양자화한 모델은 로컬 추론에 적합합니다. QLoRA 학습은 보통 Hugging Face 가중치를 4비트로 올리고, 그 위에 LoRA 어댑터를 학습합니다. 두 형식은 서로 바꿔 끼우는 파일이 아닙니다.

## imatrix

`IQ` 계열과 일부 k-quant는 importance matrix를 사용할 수 있습니다. 어떤 가중치가 출력에 더 중요한지 보정 데이터로 측정한 뒤, 중요한 쪽의 오차를 줄이는 방식입니다. llama.cpp는 적절한 imatrix가 양자화 오차를 줄일 수 있다고 안내합니다.

## 출처

- [llama.cpp quantize README](https://github.com/ggml-org/llama.cpp/blob/master/tools/quantize/README.md)
- [llama.cpp tensor encoding schemes](https://github.com/ggml-org/llama.cpp/wiki/Tensor-Encoding-Schemes)
- [QLoRA paper, arXiv:2305.14314](https://arxiv.org/abs/2305.14314)
- [Transformers bitsandbytes](https://huggingface.co/docs/transformers/quantization/bitsandbytes)

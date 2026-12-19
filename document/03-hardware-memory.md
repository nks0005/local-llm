# 하드웨어와 메모리

로컬 LLM에서 먼저 보는 값은 CPU 이름보다 **모델이 올라갈 메모리**입니다.

| 자원 | 역할 |
| --- | --- |
| VRAM | NVIDIA/AMD GPU 메모리. 가중치와 KV cache를 올리는 가장 빠른 자리 |
| 통합 메모리 | Apple Silicon처럼 CPU와 GPU가 나눠 쓰는 메모리 |
| 시스템 RAM | GPU가 없거나, 모델 일부가 GPU에 안 들어갈 때 사용 |
| 디스크 | 모델 파일 보관. 일부 런타임은 큰 조회 테이블을 디스크에서 읽음 |

GPU에 모델이 전부 올라가면 속도가 잘 나옵니다. 일부가 CPU로 넘어가면 그 CPU 구간이 전체 속도를 결정합니다.

## 추론 메모리는 세 덩어리

```text
필요 메모리 ≈ 가중치 + KV cache + 런타임 여유
```

### 1. 가중치

양자화하지 않은 16비트 가중치는 파라미터당 2바이트입니다. 4비트 양자화는 대략 그 1/4 근처까지 줄어듭니다. 정확한 크기는 모델 페이지의 다운로드 용량을 봅니다.

### 2. KV cache

Transformer는 이전 토큰의 key/value를 저장해 두고, 다음 토큰을 만들 때 다시 계산하지 않습니다. 이 저장 공간이 KV cache입니다.

일반적인 full attention 모델의 대략식은 다음과 같습니다.

```text
KV cache ≈ 2 × 레이어 수 × KV 헤드 수 × 헤드 차원 × 토큰 수 × 원소당 바이트 × 배치
```

컨텍스트를 2배로 늘리면 KV cache도 대략 2배가 됩니다. 가중치 파일 크기만 보고 “들어간다”고 판단하면, 긴 컨텍스트에서 메모리가 부족해집니다.

일부 최신 모델은 linear attention이나 sparse attention을 섞어 KV cache를 줄입니다. 그런 모델은 위 식을 그대로 적용하면 과대평가됩니다. 그래도 “컨텍스트를 늘리면 메모리가 늘어난다”는 방향은 같습니다.

### 3. 런타임 여유

OS, 브라우저, IDE, 프롬프트 캐시가 메모리를 같이 씁니다. 모델 파일 크기와 사용 가능 메모리가 같으면 실제로는 부족한 경우가 많습니다.

## 디스크도 제한이다

모델은 먼저 디스크에 저장됩니다. 변환이나 양자화를 직접 하면 중간 파일이 추가로 생깁니다. llama.cpp 문서는 큰 모델을 다룰 때 중간 파일을 저장할 디스크와, 모델을 올릴 RAM을 함께 확보하라고 안내합니다.

여유가 파일 크기와 비슷하면 다운로드 자체가 실패하거나, OS가 swap을 쓰기 시작합니다.

## CPU만 있을 때

GPU가 없으면 가중치를 시스템 RAM에 올리고 CPU로 계산합니다.

- 작은 모델은 동작합니다.
- 생성 속도는 GPU보다 느립니다.
- 프롬프트를 읽는 시간, 즉 첫 토큰까지의 시간이 특히 깁니다.

코딩 에이전트처럼 긴 입력을 여러 번 넣는 작업은 CPU에서 체감 지연이 큽니다.

## 메모리를 확인하는 방법

Linux:

```bash
free -h
df -h .
nvidia-smi
```

Windows PowerShell:

```powershell
systeminfo | findstr /C:"Total Physical Memory"
nvidia-smi
```

Ollama를 이미 실행 중이면:

```bash
ollama ps
```

`PROCESSOR`가 `100% GPU`인지, `CONTEXT`가 의도한 값인지 확인합니다. 일부가 CPU로 넘어가 있으면 모델이 메모리에 다 들어가지 않은 상태입니다.

## 출처

- [Ollama context length](https://docs.ollama.com/context-length)
- [llama.cpp quantize README](https://github.com/ggml-org/llama.cpp/blob/master/tools/quantize/README.md)

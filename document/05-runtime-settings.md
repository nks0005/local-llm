# 런타임 설정

모델을 받은 뒤에도 결과가 이상하면, 가중치보다 런타임 설정이 원인인 경우가 있습니다. 가장 흔한 원인은 컨텍스트가 너무 짧은 경우입니다.

## Ollama

설치 후 모델을 받습니다.

```bash
ollama pull <model>
ollama run <model>
```

코딩 도구나 긴 문서를 넣을 때는 컨텍스트를 직접 올립니다.

```bash
OLLAMA_CONTEXT_LENGTH=64000 ollama serve
```

그다음 다른 터미널에서 실제 할당값을 확인합니다.

```bash
ollama ps
```

확인할 열:

- `CONTEXT`: 실제로 잡힌 컨텍스트
- `PROCESSOR`: GPU에 전부 올라갔는지

Ollama 기본 컨텍스트는 VRAM에 따라 달라집니다.

| VRAM | 기본 컨텍스트 |
| --- | --- |
| 24 GiB 미만 | 4K |
| 24–48 GiB | 32K |
| 48 GiB 이상 | 256K |

Modelfile의 `num_ctx` 기본값 2048과, 서버가 VRAM을 보고 고르는 기본값은 문서상 별개입니다. 코딩 작업에서는 기본값에 맡기지 말고, 실행 후 `ollama ps`로 확인합니다.

### Modelfile

자주 쓰는 생성 설정을 모델에 고정할 수 있습니다.

```text
FROM qwen2.5-coder:1.5b
PARAMETER temperature 0.2
PARAMETER top_p 0.9
PARAMETER num_ctx 8192
SYSTEM You are a careful coding assistant.
```

```bash
ollama create my-coder -f Modelfile
ollama run my-coder
```

`num_ctx`를 크게 잡으면 모델을 올릴 때마다 그 길이만큼 메모리를 예약합니다. 실제로 쓰는 길이보다 크게 잡지 않습니다.

## llama.cpp

GGUF 파일을 직접 실행할 때 자주 보는 옵션입니다.

| 옵션 | 의미 |
| --- | --- |
| `-m` | 모델 파일 |
| `-c` | 컨텍스트 길이 |
| `-ngl` | GPU에 올릴 레이어 수 |
| `-t` | CPU 스레드 수 |
| `--temp` | temperature |
| `--top-p` | top_p |
| `--top-k` | top_k |

예:

```bash
llama cli -m model-Q4_K_M.gguf -c 8192 -ngl 99 --temp 0.2 --top-p 0.9
```

현재 공식 설치본의 명령은 `llama cli`입니다. `llama-cli`도 같은 도구입니다. `-ngl` 기본값은 `auto`입니다. `-ngl`을 크게 줘도 VRAM이 부족하면 일부 레이어가 CPU에 남습니다. 전부 GPU에 올리는 것이 목표라면, 모델 크기나 컨텍스트를 먼저 줄입니다.

## 채팅 템플릿

모델은 사용자 문장을 그대로 받지 않고, 학습 때 쓴 특수 토큰 형식으로 받습니다. 템플릿이 다르면 같은 질문에도 답이 무너질 수 있습니다.

Ollama와 공식 GGUF는 보통 템플릿을 포함합니다. 임의의 GGUF를 직접 연결할 때는 모델 카드의 chat template과 런타임 템플릿이 맞는지 확인합니다.

## thinking 모드

일부 모델은 답하기 전에 추론 토큰을 먼저 생성합니다. 품질이 올라갈 수 있지만, 출력 토큰과 시간이 늘어납니다.

- 짧은 수정, 빠른 질문: thinking을 끄거나 낮춤
- 여러 단계의 코드 수정: 모델 카드가 권하는 thinking 설정을 사용

모델 카드가 thinking용 샘플링 값과 non-thinking용 값을 따로 주면, 모드에 맞는 값을 씁니다.

## 출처

- [Ollama context length](https://docs.ollama.com/context-length)
- [Ollama Modelfile](https://docs.ollama.com/modelfile)
- [llama.cpp](https://github.com/ggml-org/llama.cpp)
- [llama.cpp CLI](https://github.com/ggml-org/llama.cpp/blob/master/tools/cli/README.md)

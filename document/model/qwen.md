# Qwen

Qwen은 Alibaba Cloud의 모델 가족입니다. 로컬에서 쓰는 대상은 Hugging Face의 `Qwen` 조직이 가중치를 공개한 모델입니다. 확인일: 2026-12-21.

이름에 적힌 크기만 보고 받지 않습니다. 같은 이름의 API 모델과 오픈 가중치 모델은 크기가 다를 수 있고, 활성 파라미터가 작아도 파일은 전체 expert와 부가 테이블만큼 큽니다. 고르는 순서는 [세팅할 때 볼 것](../06-setup-checklist.md), 코딩 작업의 확인 방법은 [코딩용 로컬 LLM](../07-coding.md)에 있습니다.

## 2026-12-21에 확인한 공개 범위

| 이름 | 공개 가중치 | 로컬에서 보는 점 |
| --- | --- | --- |
| Qwen4-Max | 연구 페이지는 2.4조 파라미터 backbone, 100만 토큰 컨텍스트라고 소개 | 2026-12-21의 Qwen4 Hugging Face 컬렉션에는 이 이름의 가중치가 없음 |
| Qwen4-35B-A3B | 있음. 컬렉션에는 이 모델과 FP8만 있음 | 현재 공개된 Qwen4 오픈 모델 |
| Qwen3.8-Flash-Next | 있음 | GitHub는 본체 125B, n-gram 51B, 토큰당 6B 활성이라고 적음. Hugging Face는 180B로 표시 |
| Qwen3.8-27B | 있음 | dense 27B, 이미지·비디오 입력 |
| Qwen3.5 | 0.8B, 2B, 4B, 9B, 27B, 35B-A3B 등이 있음 | 작은 크기부터 로컬에서 시험하기 쉬움 |
| Qwen3-Coder, Qwen2.5-Coder | 있음 | 이름에 Coder가 붙은 이전 코딩 모델 |

Qwen4 GitHub는 오픈 시리즈가 Qwen4-Max와 같은 아키텍처와 학습 기법을 쓴다고 적습니다. 플래그십 소개와, 지금 받을 수 있는 가중치는 따로 확인합니다.

## 이름 읽는 법

- `35B-A3B`: 전체 약 35B, 토큰당 활성 약 3B인 MoE입니다. 파일과 메모리는 저장해야 하는 전체 크기에 가깝습니다.
- `FP8`, `GGUF`, `MLX`: 같은 가중치의 다른 저장 형식입니다. 런타임이 그 형식을 읽을 수 있어야 합니다.
- Hugging Face의 파라미터 표시는 카드의 “본체 파라미터”와 다를 수 있습니다. Qwen4-35B-A3B 카드는 본체 35B에 3B가 활성화되고, n-gram 임베딩 20B와 MTP 2B가 더해진다고 적습니다. 같은 저장소의 API는 safetensors 합계를 56,823,261,843개, 파일 합계를 113,646,872,640바이트로 보여 줍니다.

n-gram 임베딩은 카드가 추가 연산과 가속기 메모리 부담 없이 품질을 올린다고 적습니다. llama.cpp용 `ggml-org/Qwen4-35B-A3B-GGUF`는 기본 `--lazy-mode auto`에서 PLE n-gram 테이블을 디스크에서 늦게 읽고, 그 테이블이 RAM에 상주하지 않는다고 적습니다. 파일 크기와 실제 상주 메모리는 따로 봅니다.

## 로컬에서 먼저 볼 모델

특정 모델을 영구 추천으로 두지 않습니다. 아래는 확인한 카드의 크기와 배포 크기입니다. 메모리가 되는지는 파일, KV cache, 개발 도구를 합쳐 [하드웨어와 메모리](../03-hardware-memory.md)의 식으로 봅니다.

### Qwen3.5

작은 크기부터 있습니다. 카드의 언어 모델 파라미터와 Ollama 라이브러리의 내려받기 크기는 아래입니다.

| 모델 | 카드의 파라미터 | 컨텍스트 | Ollama 태그 크기 |
| --- | --- | --- | --- |
| Qwen3.5-0.8B | 0.8B | 262,144 | `qwen3.5:0.8b` 1.2GB–1.3GB |
| Qwen3.5-2B | 2B | 262,144 | `qwen3.5:2b` 2.7GB–3.1GB |
| Qwen3.5-4B | 4B | 262,144, 카드는 최대 1,010,000까지 확장 가능하다고 적음 | `qwen3.5:4b` 3.3GB–4.0GB |
| Qwen3.5-9B | Hugging Face 목록은 10B로 표시 | Ollama는 256K | `qwen3.5:9b` 6.6GB–7.6GB |
| Qwen3.5-27B | Hugging Face 목록은 28B로 표시 | Ollama는 256K | `qwen3.5:27b` 17GB–20GB |
| Qwen3.5-35B-A3B | Hugging Face 목록은 36B로 표시 | Ollama는 256K | `qwen3.5:35b` 22GB |

Ollama 페이지의 컨텍스트 표기는 256K입니다. 카드의 262,144와 같은 상한을 가리키는 표기로 읽고, 실제 할당값은 런타임에서 확인합니다.

Qwen3.5-0.8B 카드는 파라미터 규모를 들어 프로토타이핑, 작업별 파인튜닝, 연구·개발 용도를 적습니다. 같은 카드는 이 모델이 non-thinking 모드가 기본이라고 적습니다. Qwen3.5-4B 카드는 thinking 모드가 기본이라고 적고, thinking 능력을 유지하려면 컨텍스트를 최소 128K로 두라고 안내합니다. Ollama의 기본 컨텍스트는 VRAM에 따라 더 짧습니다. 자세한 내용은 [런타임 설정](../05-runtime-settings.md)에 있습니다.

Qwen3.5-4B의 공식 safetensors 파일 합계는 Hugging Face API 기준 9,319,904,292바이트입니다. 라이선스는 Apache 2.0입니다.

### Qwen3.8-27B

카드는 파라미터 27B, 컨텍스트 262,144를 기본으로 하고 최대 1,000,000까지 확장할 수 있다고 적습니다. Hugging Face API의 safetensors 합계는 27,781,427,952개, 파일 합계는 55,563,118,992바이트입니다. 라이선스는 Apache 2.0입니다.

thinking이 기본입니다. Ollama의 `qwen3.8:27b`는 18GB–19GB, 컨텍스트 256K, 텍스트와 이미지 입력으로 표시됩니다.

### Qwen4-35B-A3B

2026-12-04에 가중치가 공개됐습니다. 카드의 요점은 아래입니다.

- 타입: vision encoder가 있는 causal language model. 입력은 텍스트, 이미지, 비디오
- 본체 35B, 활성 3B, n-gram 임베딩 20B, MTP 2B
- expert 256개, 활성은 routed 8개와 shared 1개
- linear attention인 Gated DeltaNet과 Qwen Sparse Attention을 섞음
- 컨텍스트 1,048,576
- 라이선스: 저장소 `LICENSE`는 Apache License 2.0

2026-12-07 카드 업데이트는 MTP 모듈을 바꿔 생성 속도를 개선했고, 본체 가중치는 그대로라 출력 품질은 영향이 없어야 한다고 적습니다.

배포 크기는 형식마다 다릅니다.

| 배포 | 표시된 크기 |
| --- | --- |
| Hugging Face 공식 safetensors | 파일 합계 113,646,872,640바이트 |
| Ollama `qwen4:35b-a3b-bf16` | 114GB |
| Ollama `qwen4:latest`, `qwen4:35b-a3b`, `qwen4:35b-a3b-q4_K_M` | 37GB, 컨텍스트 1M |
| ggml-org GGUF `Q4_K_M` | 32.9GB |
| ggml-org GGUF `Q8_0` | 49GB |

Ollama의 37GB와 ggml-org의 32.9GB는 같은 양자화 이름이라도 배포 페이지가 보여 주는 크기가 다릅니다. 받을 파일의 크기를 그 페이지에서 확인합니다.

llama.cpp에서 Qwen4를 쓰려면 `qwen4_moe`를 지원하는 빌드가 필요합니다. 해당 지원은 llama.cpp pull request 33626에서 2026-12-03에 merge됐습니다. ggml-org GGUF 페이지도 그 지원이 있는 빌드를 요구합니다.

Qwen4 GitHub는 로컬 실행으로 llama.cpp, MLX의 `mlx-vlm`, Unsloth, LiteRT-LM을 적고, 프로덕션 서빙으로 SGLang, vLLM, TokenSpeed를 적습니다. Ollama 라이브러리에도 `qwen4`가 있습니다.

### Coder 모델

Hugging Face `Qwen` 조직에는 `Qwen2.5-Coder`와 `Qwen3-Coder`가 남아 있습니다. `Qwen3-Coder-30B-A3B-Instruct` 카드는 전체 30.5B, 활성 3.3B, 컨텍스트 262,144를 기본으로 하고, non-thinking 모드만 지원한다고 적습니다. 권장 샘플링은 `temperature=0.7`, `top_p=0.8`, `top_k=20`, `repetition_penalty=1.05`입니다.

이름에 Coder가 없는 최신 일반 모델도 코딩 벤치마크를 카드에 올립니다. 오래된 Coder 모델과 최신 일반 모델 중 무엇을 쓸지는 같은 질문과 같은 테스트로 비교합니다. 절차는 [비교](../12-comparison.md)에 있습니다.

## thinking과 샘플링

모델마다 기본값과 권장값이 다릅니다. 아래는 각 카드가 적은 값입니다.

| 모델 | thinking 기본 | 카드가 권하는 샘플링 |
| --- | --- | --- |
| Qwen3.5-4B | 켜짐 | thinking 일반: `temperature=1.0`, `top_p=0.95`, `top_k=20`, `presence_penalty=1.5`. precise coding: `temperature=0.6`, `top_p=0.95`, `top_k=20`, `presence_penalty=0.0` |
| Qwen3.5-0.8B | 꺼짐 | thinking 텍스트: `temperature=1.0`, `top_p=0.95`, `top_k=20`, `presence_penalty=1.5`. thinking의 VL 또는 precise coding: `temperature=0.6`, `top_p=0.95`, `top_k=20`, `presence_penalty=0.0` |
| Qwen3.8-27B | 켜짐 | thinking: `temperature=1.0`, `top_p=0.95`, `top_k=20`, `presence_penalty=0.0`. non-thinking: `temperature=0.7`, `top_p=0.80`, `top_k=20`, `presence_penalty=1.5` |
| Qwen4-35B-A3B | `reasoning_effort="high"` | thinking: `temperature=1.0`, `top_p=0.95`, `top_k=20`, `presence_penalty=0.0`. non-thinking: `temperature=0.7`, `top_p=0.80`, `top_k=20`, `presence_penalty=1.5` |
| Qwen3-Coder-30B-A3B-Instruct | thinking 없음 | `temperature=0.7`, `top_p=0.8`, `top_k=20`, `repetition_penalty=1.05` |

Qwen4의 `reasoning_effort`는 `xhigh`, `high`, `low`, `off`입니다. `enable_thinking=False`는 `off`와 같다고 카드가 적습니다. 카드는 에이전트 작업에서 effort를 낮추면 한 턴은 빨라져도, 분석이 부족해 재시도가 늘고 전체 시간과 토큰이 늘 수 있다고 적습니다.

Qwen3.8-27B의 chat template은 thinking이 켜져 있을 때 `reasoning_effort` 기본값을 `xhigh`로 두고, 허용 값을 `xhigh`, `medium`, `low`로 적습니다. Qwen4의 단계 이름과 다릅니다. 런타임에 넣는 값은 그 모델의 템플릿이 받는 이름인지 확인합니다.

## 토크나이저와 템플릿

Qwen4 카드는 참조 토크나이저가 `tiktoken`에 의존하고, 만들 때 `trust_remote_code=True`가 필요하다고 적습니다. `tokenizer-compat/`의 Jinja 템플릿은 하위 호환용이며, 만들어지는 글은 같아도 control token을 ID 수준에서 구분하므로 token ID는 달라질 수 있다고 적습니다. 재현 실험에서는 어떤 토크나이저와 템플릿을 썼는지 기록합니다. 절차는 [검증](../10-verification.md)에 있습니다.

## 받기 전에 적을 것

```text
확인일:
모델 ID:
라이선스:
카드의 파라미터 / 활성 파라미터:
파일 크기:
런타임과 버전:
컨텍스트:
thinking 또는 reasoning_effort:
temperature, top_p, top_k:
```

받은 뒤에는 같은 코딩 질문을 여러 번 실행하고, 테스트 통과와 속도를 따로 적습니다.

## 출처

- [Qwen Hugging Face](https://huggingface.co/Qwen)
- [Qwen4 collection](https://huggingface.co/collections/Qwen/qwen4)
- [Qwen4-35B-A3B model card](https://huggingface.co/Qwen/Qwen4-35B-A3B)
- [Qwen4-35B-A3B LICENSE](https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/main/LICENSE)
- [QwenLM/qwen4](https://github.com/QwenLM/qwen4)
- [Qwen research](https://qwen.ai/research)
- [ggml-org/Qwen4-35B-A3B-GGUF](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF)
- [llama.cpp pull 33626](https://github.com/ggml-org/llama.cpp/pull/33626)
- [Ollama qwen4](https://ollama.com/library/qwen4)
- [Ollama qwen3.8](https://ollama.com/library/qwen3.8)
- [Ollama qwen3.5](https://ollama.com/library/qwen3.5)
- [Qwen3.8-27B model card](https://huggingface.co/Qwen/Qwen3.8-27B)
- [Qwen3.5-4B model card](https://huggingface.co/Qwen/Qwen3.5-4B)
- [Qwen3.5-0.8B model card](https://huggingface.co/Qwen/Qwen3.5-0.8B)
- [Qwen3.5-2B model card](https://huggingface.co/Qwen/Qwen3.5-2B)
- [Qwen3-Coder-30B-A3B-Instruct model card](https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct)

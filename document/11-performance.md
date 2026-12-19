# 성능

성능은 “답이 맞는가”와 다른 축입니다. 속도와 정답 여부는 따로 잽니다. 로컬에서는 아래를 따로 잽니다.

| 항목 | 의미 | 코딩에서 체감되는 곳 |
| --- | --- | --- |
| prompt processing | 입력을 읽는 속도 | 긴 파일, 긴 로그를 넣은 직후 |
| token generation | 답을 한 토큰씩 만드는 속도 | 답이 화면에 나오는 속도 |
| time to first token | 첫 토큰이 나오기까지 걸린 시간 | 질문을 넣고 기다리기 시작하는 순간 |
| 메모리 | 가중치, KV cache, 런타임이 쓰는 양 | 컨텍스트를 늘렸을 때, GPU에서 CPU로 밀릴 때 |

llama.cpp의 `llama-bench`는 prompt processing을 `pp`, text generation을 `tg`로 나눠 측정합니다. 기본값은 prompt 512 토큰, generation 128 토큰입니다. 각 시험은 기본 5회 반복하고, 평균 tokens/s와 표준편차를 냅니다. `-d`로 KV cache를 미리 채운 뒤의 속도도 볼 수 있습니다.

```bash
llama-bench -m model-Q4_K_M.gguf -p 512 -n 128 -r 5
```

`llama-bench` 문서는 이 측정에 tokenization 시간과 sampling 시간이 들어가지 않는다고 적습니다. 채팅 화면에서 느낀 전체 시간과 숫자가 다를 수 있습니다.

## 속도 숫자를 비교할 때

같은 하드웨어에서, 같은 런타임 버전으로 잽니다. 아래가 다르면 tokens/s를 나란히 두지 않습니다.

- 모델과 양자화
- 컨텍스트 길이와 KV cache가 이미 찬 정도
- GPU에 올라간 레이어 수
- 스레드 수, 배치 크기
- prompt 길이와 생성 길이

컨텍스트가 길어지면 KV cache가 커지고, 생성 속도가 달라질 수 있습니다. `llama-bench`의 `tg128 @ d512`처럼, 빈 컨텍스트의 생성 속도와 이미 512 토큰이 찬 뒤의 생성 속도를 구분합니다.

모델이 메모리에 다 들어가지 않아 CPU로 넘어가면, 그 구간이 전체 속도를 결정합니다. Ollama에서는 `ollama ps`의 `PROCESSOR`가 `100% GPU`인지 확인합니다.

## 속도와 품질을 같이 적는다

양자화를 낮추면 파일이 작아지고 속도가 달라질 수 있습니다. 그 변경이 쓸 만한지는 속도만으로 정하지 않습니다. 같은 질문 세트의 테스트 통과 수와, 가능하면 [검증](10-verification.md)의 KL divergence를 같이 남깁니다.

```text
모델:
양자화:
런타임:
pp tokens/s:
tg tokens/s:
컨텍스트:
GPU 적재:
테스트 통과:
출력 일치:
```

공개 리더보드의 tokens/s는 측정 기계와 런타임이 다르면 내 컴퓨터의 숫자가 아닙니다. 내 하드웨어에서 다시 잽니다.

실행 중인 최근 속도와 메모리를 계속 보는 화면은 [대시보드](13-dashboard.md)에 있습니다. 그 화면의 tokens/s는 그때 들어온 요청의 길이에서 나온 값이라, 여기의 `llama-bench` 숫자와 나란히 두지 않습니다.

## 출처

- [llama.cpp llama-bench](https://github.com/ggml-org/llama.cpp/blob/master/tools/llama-bench/README.md)
- [Ollama context length](https://docs.ollama.com/context-length)
- [llama.cpp perplexity README](https://github.com/ggml-org/llama.cpp/blob/master/tools/perplexity/README.md)

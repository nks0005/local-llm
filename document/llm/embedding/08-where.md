# 정보가 있는 곳

[임베딩](README.md) · 이전: [RoPE는 목록을 돌린다](07-rope.md) · 다음: [Attention](../attention/README.md)

입력 임베딩 표는 모델 가중치의 일부입니다. 토크나이저처럼 따로 떨어진 사전 파일이 아닙니다. 원본과 Ollama가 두는 위치가 다릅니다.

## 원본: Hugging Face

Qwen3-0.6B 저장소에서 확인한 값입니다.

| 항목 | 내용 |
| --- | --- |
| 가중치 파일 | 입력 임베딩과 출력층이 들어 있음 |
| `config.json`의 `hidden_size` | 한 줄의 길이. 1,024 |
| `config.json`의 `vocab_size` | 표의 줄 수. 151,936 |
| `config.json`의 `tie_word_embeddings` | 입력 표와 출력층을 같이 쓰는지. `true` |
| `config.json`의 `rope_theta` | RoPE 기준. 1,000,000 |
| `config.json`의 `max_position_embeddings` | 설정상 위치 상한. 40,960 |

설정이 표를 같이 쓴다고 해도, 배포 파일에는 두 덩어리가 따로 들어 있을 수 있습니다.

## Ollama: 모델 파일 안

2026-12-31에 `qwen3:0.6b`의 GGUF 파일에서 확인한 값입니다.

| 이름 | 모양 | 저장 형식 |
| --- | --- | --- |
| `token_embd.weight` | 1,024 × 151,936 | Q4_K |
| `output.weight` | 1,024 × 151,936 | Q6_K |

입력 표와 출력층이 파일 안에 둘 다 있습니다. 저장 형식도 다릅니다. 설정이 둘을 같이 쓰더라도, 이 파일만 보고 한 덩어리라고 단정하면 안 됩니다. [실험 보고서](../07-report.md)도 출력층이 파일에 한 번 더 저장된 것으로 보인다고 적었습니다.

위치 관련 값은 다음과 같습니다.

| 이름 | 값 |
| --- | --- |
| `qwen3.embedding_length` | 1,024 |
| `qwen3.rope.freq_base` | 1,000,000 |
| `qwen3.context_length` | 40,960 |

## 두 가지 “임베딩”을 구분하기

| | 모델 안의 입력 임베딩 | 임베딩 모델의 출력 |
| --- | --- | --- |
| 무엇 | 토큰 하나를 숫자 목록으로 바꾼 표의 한 줄 | 문장·문서 전체를 목록 하나로 요약한 값 |
| 쓰임 | LLM 계산의 첫 단계 | 의미 검색, RAG, 중복 찾기 |
| 문맥 | 없음. 이후 층에서 섞임 | 문장 전체를 보고 만듦 |
| Ollama | 직접 꺼내지 않음 | `/api/embed` |

RAG에서 말하는 임베딩은 오른쪽입니다. Ollama 문서는 `/api/embed`가 길이를 1로 맞춘 목록을 돌려주고, 대부분의 의미 검색에는 코사인 유사도를 쓰라고 안내합니다. 목록 길이는 모델마다 다르고, 문서는 보통 384–1,024라고 적습니다.

이번 측정에서는 임베딩 전용 모델을 받지 않았습니다. 2026-12-31에 Ollama 라이브러리를 보니 `embeddinggemma:latest`는 622MB, 컨텍스트 2K로 표시됩니다. 문장끼리 비교하는 실험은 그 모델을 받은 뒤에 할 수 있습니다.

## 직접 보기

```bash
curl http://localhost:11434/api/show -d '{"model":"qwen3:0.6b"}'
python3 lab/embed.py
```

`/api/show`는 목록 길이와 RoPE 값을 보여 줍니다. 표의 실제 숫자는 모델 파일을 읽어야 합니다. `lab/embed.py`는 Ollama가 `127.0.0.1:11434`에서 실행 중이어야 합니다.

여기까지가 토큰 번호에서 출발 목록을 꺼내고, 위치를 어디에 넣는지를 본 단계입니다. 그 목록을 앞 토큰과 섞는 다음 단계는 [Attention](../attention/README.md)입니다.

## 확인 질문

- 입력 임베딩 표는 토크나이저 파일에 있는가, 모델 가중치에 있는가?
- Hugging Face 설정이 `tie_word_embeddings: true`여도 파일에 `output.weight`가 있을 수 있는 이유는?
- RAG의 문서 임베딩과 LLM 안의 입력 임베딩은 어떻게 다른가?

## 출처

- [Qwen3-0.6B config.json](https://huggingface.co/Qwen/Qwen3-0.6B/blob/main/config.json)
- [Ollama Embeddings](https://docs.ollama.com/capabilities/embeddings)
- [Ollama API: Show model details](https://docs.ollama.com/api-reference/show-model-details)
- [GGUF](https://github.com/ggml-org/ggml/blob/master/docs/gguf.md)
- [임베딩 측정 결과](../../../lab/results/2026-12-31/embeddings.json)

확인일: 2026-12-31

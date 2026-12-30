# 정보가 있는 곳

[토크나이저](README.md) · 이전: [목록을 얼마나 크게 잡나](04-vocab-size.md) · 다음: [새 단어와 토크나이저](06-new-words-report.md)

토크나이저는 모델과 짝이라 항상 함께 배포됩니다. 원본과 Ollama가 두는 위치가 다릅니다.

## 원본: Hugging Face

Qwen3-0.6B 저장소에서 확인한 파일입니다.

| 파일 | 내용 |
| --- | --- |
| `tokenizer.json` | 정규식, 어휘, 병합 규칙, 특수 토큰 |
| `vocab.json`, `merges.txt` | 어휘와 병합 규칙의 옛 형식 |
| `tokenizer_config.json` | 채팅 템플릿, 종료 토큰 같은 사용 설정 |
| `config.json` | 모델 쪽의 `vocab_size`. 임베딩 표의 행 수 |

## Ollama: GGUF 안

GGUF는 가중치와 토크나이저를 파일 하나에 담습니다. `qwen3:0.6b`에서 확인한 키는 다음과 같습니다.

| 키 | 내용 |
| --- | --- |
| `tokenizer.ggml.tokens` | 어휘 목록 |
| `tokenizer.ggml.merges` | 병합 규칙 |
| `tokenizer.ggml.token_type` | 일반, 제어용, 빈 자리 구분 |
| `tokenizer.ggml.model` | 방식. `gpt2`는 byte-level BPE, `llama`는 SentencePiece |
| `tokenizer.ggml.pre` | 미리 나누기 규칙의 이름 |
| `tokenizer.chat_template` | 채팅 템플릿 |

Ollama는 여기에 Go 형식의 템플릿을 별도 파일로 하나 더 둡니다. 실제로 대화를 감쌀 때 쓰는 것은 이 파일입니다.

## 직접 보기

```bash
curl http://localhost:11434/api/show -d '{"model":"qwen3:0.6b","verbose":true}'
```

`verbose`가 없으면 어휘처럼 큰 목록은 빠집니다.

## 확인 질문

- GGUF 파일 하나만 있어도 토큰화할 수 있는 이유는?
- 채팅 템플릿이 GGUF 안과 Ollama 쪽에 둘 다 있는 이유는?

## 출처

- [Qwen3-0.6B tokenizer](https://huggingface.co/Qwen/Qwen3-0.6B/tree/main)
- [Ollama API: Show model details](https://docs.ollama.com/api-reference/show-model-details)
- [GGUF](https://github.com/ggml-org/ggml/blob/master/docs/gguf.md)

확인일: 2026-12-29

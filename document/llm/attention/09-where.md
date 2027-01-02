# 정보가 있는 곳

[Attention](README.md) · 이전: [토큰이 늘면 비교도 늘어난다](08-cost.md) · 다음: [Transformer 블록](../04-transformer-block.md)

attention의 Query, Key, Value를 만드는 행렬은 모델 가중치의 일부입니다. 토크나이저처럼 따로 떨어진 사전 파일이 아닙니다. 각 토큰의 Query·Key·Value 목록은 파일에 미리 적어 두지 않고, 입력이 들어올 때마다 이 행렬로 만듭니다.

## 원본: Hugging Face

Qwen3-0.6B 저장소의 `config.json`에서 확인한 값입니다.

| 항목 | 내용 |
| --- | --- |
| `hidden_size` | 목록 길이. 1,024 |
| `num_hidden_layers` | 층 수. 28 |
| `num_attention_heads` | query 헤드. 16 |
| `num_key_value_heads` | KV 헤드. 8 |
| `head_dim` | 헤드 길이. 128 |
| `attention_bias` | 편향. `false` |
| `rope_theta` | RoPE 기준. 1,000,000 |

설정은 구조를 알려 줍니다. 행렬의 실제 숫자는 가중치 파일에 있습니다.

## Ollama: 모델 파일 안

2027-01-02에 `qwen3:0.6b`의 GGUF 파일에서 확인한 0층 값입니다. 같은 이름의 attention 텐서는 28층에 모두 있습니다.

| 이름 | 모양 | 저장 형식 |
| --- | --- | --- |
| `blk.0.attn_norm.weight` | 1,024 | F32 |
| `blk.0.attn_q.weight` | 1,024 × 2,048 | Q4_K |
| `blk.0.attn_k.weight` | 1,024 × 1,024 | Q4_K |
| `blk.0.attn_v.weight` | 1,024 × 1,024 | F16 |
| `blk.0.attn_q_norm.weight` | 128 | F32 |
| `blk.0.attn_k_norm.weight` | 128 | F32 |
| `blk.0.attn_output.weight` | 2,048 × 1,024 | Q4_K |

이 파일에서는 Query·Key·출력 행렬이 Q4_K이고, Value 행렬은 F16입니다. 양자화된 파일이라도 헤드 수와 목록 길이 같은 구조 값은 같습니다. 숫자 하나당 비트 수만 텐서마다 다를 수 있습니다.

같은 파일의 구조 값은 다음과 같습니다.

| 이름 | 값 |
| --- | --- |
| `qwen3.block_count` | 28 |
| `qwen3.embedding_length` | 1,024 |
| `qwen3.attention.head_count` | 16 |
| `qwen3.attention.head_count_kv` | 8 |
| `qwen3.attention.key_length` | 128 |
| `qwen3.rope.freq_base` | 1,000,000 |

## 계산할 때의 자리

한 층에서 attention이 지나가는 자리는 아래와 같습니다. Hugging Face 코드와 llama.cpp의 Qwen3 구현을 기준으로 적었습니다.

```text
목록
 → RMSNorm
 → Query, Key, Value 만들기
 → Query·Key를 헤드 단위로 정규화
 → Query·Key에 RoPE
 → Query와 Key 비교, Value 섞기
 → 출력 행렬로 목록 길이 되돌리기
```

Value에는 RoPE를 적용하지 않습니다. 위치 회전의 자세한 내용은 [RoPE는 목록을 돌린다](../embedding/07-rope.md)에 있습니다.

## 직접 보기

```bash
curl http://localhost:11434/api/show -d '{"model":"qwen3:0.6b"}'
```

`/api/show`는 층 수와 헤드 수를 보여 줍니다. 텐서의 모양과 저장 형식은 모델 파일을 읽어야 합니다.

## 확인 질문

- 모델 파일에 저장되는 것은 각 토큰의 Key 목록인가, Key를 만드는 행렬인가?
- `qwen3:0.6b`의 GGUF에서 `attn_v.weight`의 저장 형식은 Q4_K인가, F16인가?
- Query와 Key에는 정규화와 RoPE가 있고, Value에는 무엇이 빠지는가?

## 출처

- [Qwen3-0.6B config.json](https://huggingface.co/Qwen/Qwen3-0.6B/blob/main/config.json)
- [Transformers Qwen3 modeling](https://github.com/huggingface/transformers/blob/main/src/transformers/models/qwen3/modeling_qwen3.py)
- [llama.cpp Qwen3](https://github.com/ggml-org/llama.cpp/blob/master/src/models/qwen3.cpp)
- [GGUF](https://github.com/ggml-org/ggml/blob/master/docs/gguf.md)
- [ggml type enum](https://github.com/ggml-org/ggml/blob/master/include/ggml.h)
- [Ollama API: Show model details](https://docs.ollama.com/api-reference/show-model-details)

확인일: 2027-01-02

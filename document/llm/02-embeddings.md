# 임베딩과 위치

[LLM 원리](README.md) · [임베딩 자세히](embedding/README.md) · 이전: [토큰](01-tokens.md) · 다음: [Attention](03-attention.md) · [Attention 자세히](attention/README.md)

토큰 ID는 그냥 번호라서 크기나 거리에 뜻이 없습니다. 모델은 ID를 **벡터(숫자 목록)**로 바꾼 뒤에 계산합니다. 이 변환이 임베딩이고, 문장 안의 순서는 위치 정보로 따로 넣습니다. 표에서 벡터를 꺼내는 방법, 비슷한 토큰의 실측 코사인, 문맥과 위치는 [임베딩](embedding/README.md) 폴더에 나눠 적었습니다.

## 입력 임베딩

임베딩은 `어휘 크기 × 벡터 길이` 모양의 표입니다. ID가 n이면 표의 n번째 행을 꺼냅니다. 곱셈이 아니라 조회입니다.

```text
ID 42 → 임베딩 표의 42번째 행 → 길이 4,096의 벡터 (Qwen3-8B)
```

이 표의 값도 학습으로 정해집니다. 학습이 끝나면 비슷하게 쓰이는 토큰이 비슷한 방향의 벡터를 갖는 경향이 생깁니다. 이 벡터 길이(`hidden_size`, Ollama의 `embedding_length`)는 모델 안을 흐르는 모든 벡터의 길이이기도 합니다.

## 두 가지 "임베딩"을 구분하기

| | 모델 안의 입력 임베딩 | 임베딩 모델의 출력 |
| --- | --- | --- |
| 무엇 | 토큰 하나를 벡터로 바꾼 표의 행 | 문장·문서 전체를 벡터 하나로 요약한 값 |
| 쓰임 | LLM 계산의 첫 단계 | 의미 검색, RAG, 중복 찾기 |
| Ollama | 직접 꺼내지 않음 | `/api/embed`, 예: `embeddinggemma` |

RAG에서 말하는 "임베딩"은 오른쪽입니다. Ollama 문서는 `/api/embed`가 길이 1로 정규화한(L2-normalized) 벡터를 돌려주고, 대부분의 의미 검색에는 cosine similarity를 쓰라고 안내합니다. 길이가 1이면 cosine similarity는 두 벡터의 내적과 같습니다. 벡터 길이는 모델마다 다르고, 문서는 보통 384–1,024차원이라고 적습니다.

## 위치 정보가 필요한 이유

다음 문서의 attention은 토큰들 사이의 관계를 계산하지만, 그 계산 자체에는 순서 개념이 없습니다. "개가 사람을 물었다"와 "사람이 개를 물었다"를 구분하려면 위치를 따로 알려 줘야 합니다.

초기 Transformer는 위치마다 정해진 벡터를 더했습니다. 그 계산은 [초기 Transformer는 목록을 더한다](embedding/06-add.md)에 있습니다. 요즘 많은 LLM은 **RoPE(Rotary Position Embedding)**를 씁니다.

- attention에서 쓰는 query와 key 벡터를 위치에 비례한 각도로 회전시킵니다.
- 두 벡터를 내적하면 회전 각도의 차이, 즉 **두 토큰 사이의 거리**가 결과에 반영됩니다.
- 회전의 기준 주기를 정하는 값이 `rope_theta`입니다. Qwen3-8B 설정은 1,000,000입니다.
- 회전을 숫자 두 개의 평면으로 보는 설명은 [RoPE는 목록을 돌린다](embedding/07-rope.md)에 있습니다.

모델 카드에서 "YaRN으로 컨텍스트 확장" 같은 문구는 이 회전 방식을 학습 때보다 긴 거리에 맞게 조정한다는 뜻입니다. 설정 파일의 `max_position_embeddings`(Qwen3-8B는 40,960)와 카드가 말하는 지원 길이, 런타임이 실제로 잡는 길이는 서로 다를 수 있으므로 따로 확인합니다.

## 출력층: 벡터를 다시 토큰으로

모델의 마지막 벡터는 출력층(`lm_head`)을 거쳐 어휘 크기만큼의 점수(logits)가 됩니다. 점수가 높은 ID일수록 다음 토큰일 가능성이 큽니다. 이 점수를 확률로 바꿔 고르는 과정은 [생성](05-generation.md)에 있습니다.

입력 임베딩 표와 출력층은 같은 모양이라 하나를 같이 쓰기도 합니다(`tie_word_embeddings`). Qwen3-0.6B는 같이 쓰고(`true`), Qwen3-8B는 따로 둡니다(`false`). 작은 모델에서는 이 표의 비중이 커서, Qwen3-0.6B는 임베딩 표 155,582,464개가 계산한 전체 596,049,920개의 약 26%입니다.

## Ollama로 확인하기

모델의 벡터 길이, 층 수, 컨텍스트 상한은 `/api/show`의 `model_info`에 `<아키텍처>.embedding_length`, `<아키텍처>.block_count`, `<아키텍처>.context_length` 같은 이름으로 나옵니다.

```bash
curl http://localhost:11434/api/show -d '{ "model": "qwen3:0.6b" }'
```

임베딩 모델로 비슷한 문장과 다른 문장의 벡터를 받아 내적을 비교해 보면 "의미가 가까우면 벡터가 가깝다"를 직접 볼 수 있습니다.

## 확인 질문

- 토큰 ID를 그대로 숫자로 넣지 않고 벡터로 바꾸는 이유는?
- RAG의 문서 임베딩과 LLM 내부의 입력 임베딩은 어떻게 다른가?
- 위치 정보가 없으면 attention은 어떤 문장들을 구분하지 못하는가?

## 출처

- [Vaswani et al., Attention Is All You Need, arXiv:1706.03762](https://arxiv.org/abs/1706.03762)
- [Su et al., RoFormer: Enhanced Transformer with Rotary Position Embedding, arXiv:2104.09864](https://arxiv.org/abs/2104.09864)
- [Qwen3-8B config.json](https://huggingface.co/Qwen/Qwen3-8B/blob/main/config.json)
- [Qwen3-0.6B config.json](https://huggingface.co/Qwen/Qwen3-0.6B/blob/main/config.json)
- [Ollama Embeddings](https://docs.ollama.com/capabilities/embeddings)
- [Ollama API: Show model details](https://docs.ollama.com/api-reference/show-model-details)

확인일: 2026-12-27. 폴더 안 실측은 2026-12-31.

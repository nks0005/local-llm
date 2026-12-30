# 출처

문서에 사용한 1차 출처입니다. 확인일: 2026-12-19. 대시보드 절은 2026-12-20, 모델 절은 2026-12-21에 확인했습니다.

## 런타임

- Ollama context length: https://docs.ollama.com/context-length
- Ollama Modelfile: https://docs.ollama.com/modelfile
- llama.cpp: https://github.com/ggml-org/llama.cpp
- llama.cpp quantize: https://github.com/ggml-org/llama.cpp/blob/master/tools/quantize/README.md
- llama.cpp CLI: https://github.com/ggml-org/llama.cpp/blob/master/tools/cli/README.md
- llama.cpp tensor encoding schemes: https://github.com/ggml-org/llama.cpp/wiki/Tensor-Encoding-Schemes

## 학습

- LoRA: https://arxiv.org/abs/2106.09685
- QLoRA: https://arxiv.org/abs/2305.14314
- PEFT LoRA: https://huggingface.co/docs/peft/main/en/conceptual_guides/lora
- PEFT quantization: https://huggingface.co/docs/peft/developer_guides/quantization
- Transformers quantized fine-tuning: https://huggingface.co/docs/transformers/quantization/finetune
- Transformers bitsandbytes: https://huggingface.co/docs/transformers/quantization/bitsandbytes
- Qwen3.5-4B model card: https://huggingface.co/Qwen/Qwen3.5-4B
- Qwen4-35B-A3B model card: https://huggingface.co/Qwen/Qwen4-35B-A3B

## 검증과 비교

- llama.cpp perplexity: https://github.com/ggml-org/llama.cpp/blob/master/tools/perplexity/README.md
- llama.cpp llama-bench: https://github.com/ggml-org/llama.cpp/blob/master/tools/llama-bench/README.md
- Thinking Machines Lab, Defeating Nondeterminism in LLM Inference: https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/
- HumanEval paper: https://arxiv.org/abs/2107.03374
- HumanEval harness: https://github.com/openai/human-eval
- LiveCodeBench: https://github.com/LiveCodeBench/LiveCodeBench
- SWE-bench: https://github.com/SWE-bench/SWE-bench
- SWE-bench Verified: https://www.swebench.com/verified.html
- lm-evaluation-harness: https://github.com/EleutherAI/lm-evaluation-harness

## 대시보드

- Grafana dashboard best practices: https://grafana.com/docs/grafana/latest/dashboards/build-dashboards/best-practices/
- Grafana configure: https://grafana.com/docs/grafana/latest/setup-grafana/configure-grafana/
- Prometheus getting started: https://prometheus.io/docs/prometheus/latest/getting_started/
- Prometheus metric types: https://prometheus.io/docs/concepts/metric_types/
- Prometheus query functions: https://prometheus.io/docs/prometheus/latest/querying/functions/
- Prometheus exporters: https://prometheus.io/docs/instrumenting/exporters/
- node_exporter: https://github.com/prometheus/node_exporter
- llama.cpp server: https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md
- vLLM Prometheus and Grafana: https://github.com/vllm-project/vllm/blob/main/examples/observability/prometheus_grafana/README.md
- vLLM metrics design: https://github.com/vllm-project/vllm/blob/main/docs/design/metrics.md
- vLLM production metrics: https://github.com/vllm-project/vllm/blob/main/docs/usage/metrics.md
- Ollama API usage: https://docs.ollama.com/api/usage
- Ollama list running models: https://docs.ollama.com/api/ps
- Ollama API introduction: https://docs.ollama.com/api
- ollama/ollama pull 16998: https://github.com/ollama/ollama/pull/16998
- ollama/ollama pull 18508: https://github.com/ollama/ollama/pull/18508
- DCGM Exporter Metrics: https://docs.nvidia.com/datacenter/dcgm/latest/reference/dcgm-exporter-metrics.html
- NVIDIA/dcgm-exporter: https://github.com/NVIDIA/dcgm-exporter

## 토크나이저

확인일: 2026-12-29.

- Sennrich et al., BPE: https://arxiv.org/abs/1508.07909
- Kudo and Richardson, SentencePiece: https://arxiv.org/abs/1808.06226
- Petrov et al., tokenizer unfairness: https://arxiv.org/abs/2305.15425
- Takase et al., large vocabulary: https://arxiv.org/abs/2406.16508
- Tao et al., scaling laws with vocabulary: https://arxiv.org/abs/2407.13623
- Chung et al., vocabulary frequency imbalance: https://arxiv.org/abs/2508.15390
- Huang et al., over-tokenized transformer: https://arxiv.org/abs/2501.16975
- Thunder-Tok: https://arxiv.org/abs/2506.15138
- Language-specific tokenizer, Korean: https://arxiv.org/abs/2502.12560

새 단어와 어휘 확장. 확인일: 2026-12-30.

- Park et al., An Empirical Study of Tokenization Strategies for Various Korean NLP Tasks: https://arxiv.org/abs/2010.02534
- Zheng et al., NEO-BENCH: https://arxiv.org/abs/2402.12261
- Hamilton et al., Diachronic Word Embeddings Reveal Statistical Laws of Semantic Change: https://arxiv.org/abs/1605.09096
- Hombaiah et al., Dynamic Language Models for Continuously Evolving Content: https://arxiv.org/abs/2106.06297
- Delobelle et al., RobBERT-2022: https://arxiv.org/abs/2211.08192
- Huang et al., Ted-Tok: https://aclanthology.org/2026.acl-long.394/
- Csaki et al., Efficiently Adapting Pretrained Language Models To New Languages: https://arxiv.org/abs/2311.05741
- Dagan et al., Getting the most out of your tokenizer for pre-training and domain adaptation: https://arxiv.org/abs/2402.01035
- Yamaguchi et al., How Can We Effectively Expand the Vocabulary of LLMs with 0.01GB of Target Language Text?: https://arxiv.org/abs/2406.11477
- Purason et al., Teaching Old Tokenizers New Words: https://arxiv.org/abs/2512.03989
- Smith et al., In-Place Tokenizer Expansion for Pre-trained LLMs: https://arxiv.org/abs/2607.15232
- Minixhofer et al., Zero-Shot Tokenizer Transfer: https://arxiv.org/abs/2405.07883
- Pagnoni et al., Byte Latent Transformer: https://arxiv.org/abs/2412.09871

## 모델

- Qwen Hugging Face: https://huggingface.co/Qwen
- Qwen4 collection: https://huggingface.co/collections/Qwen/qwen4
- Qwen4-35B-A3B: https://huggingface.co/Qwen/Qwen4-35B-A3B
- Qwen4-35B-A3B LICENSE: https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/main/LICENSE
- QwenLM/qwen4: https://github.com/QwenLM/qwen4
- Qwen research: https://qwen.ai/research
- ggml-org Qwen4 GGUF: https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF
- llama.cpp Qwen4 support: https://github.com/ggml-org/llama.cpp/pull/33626
- Ollama qwen4: https://ollama.com/library/qwen4
- Ollama qwen3.8: https://ollama.com/library/qwen3.8
- Ollama qwen3.5: https://ollama.com/library/qwen3.5
- Qwen3.8-27B: https://huggingface.co/Qwen/Qwen3.8-27B
- Qwen3.5-0.8B: https://huggingface.co/Qwen/Qwen3.5-0.8B
- Qwen3.5-2B: https://huggingface.co/Qwen/Qwen3.5-2B
- Qwen3-Coder-30B-A3B-Instruct: https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct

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

## 임베딩

확인일: 2026-12-31. 위치 인코딩과 RoPE 절의 추가 출처는 2027-01-01.

- Mikolov et al., word representations: https://arxiv.org/abs/1301.3781
- Vaswani et al., Attention Is All You Need: https://arxiv.org/abs/1706.03762
- Gehring et al., Convolutional Sequence to Sequence Learning: https://arxiv.org/abs/1705.03122
- Su et al., RoFormer: https://arxiv.org/abs/2104.09864
- Peng et al., YaRN: https://arxiv.org/abs/2309.00071
- Qwen3 Technical Report: https://arxiv.org/abs/2505.09388
- Qwen3-0.6B config.json: https://huggingface.co/Qwen/Qwen3-0.6B/blob/main/config.json
- Qwen3-0.6B model card: https://huggingface.co/Qwen/Qwen3-0.6B
- Qwen3-8B model card: https://huggingface.co/Qwen/Qwen3-8B
- Transformers Qwen3 modeling: https://github.com/huggingface/transformers/blob/main/src/transformers/models/qwen3/modeling_qwen3.py
- llama.cpp Qwen3: https://github.com/ggml-org/llama.cpp/blob/master/src/models/qwen3.cpp
- Ollama Embeddings: https://docs.ollama.com/capabilities/embeddings
- Ollama embeddinggemma: https://ollama.com/library/embeddinggemma
- Ollama API: Show model details: https://docs.ollama.com/api-reference/show-model-details
- GGUF: https://github.com/ggml-org/ggml/blob/master/docs/gguf.md
- ggml type enum: https://github.com/ggml-org/ggml/blob/master/include/ggml.h

## Attention

확인일: 2027-01-02.

- Vaswani et al., Attention Is All You Need: https://arxiv.org/abs/1706.03762
- Ainslie et al., GQA: https://arxiv.org/abs/2305.13245
- Su et al., RoFormer: https://arxiv.org/abs/2104.09864
- Qwen3 Technical Report: https://arxiv.org/abs/2505.09388
- Qwen3-0.6B config.json: https://huggingface.co/Qwen/Qwen3-0.6B/blob/main/config.json
- Transformers Qwen3 modeling: https://github.com/huggingface/transformers/blob/main/src/transformers/models/qwen3/modeling_qwen3.py
- llama.cpp Qwen3: https://github.com/ggml-org/llama.cpp/blob/master/src/models/qwen3.cpp
- Ollama API: Show model details: https://docs.ollama.com/api-reference/show-model-details
- GGUF: https://github.com/ggml-org/ggml/blob/master/docs/gguf.md
- ggml type enum: https://github.com/ggml-org/ggml/blob/master/include/ggml.h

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

## 백도어

확인일: 2026-12-30.

- Zhou et al. (2025), A Survey on Backdoor Threats in Large Language Models: https://arxiv.org/abs/2502.05224
- Li et al. (2024), BackdoorLLM: https://arxiv.org/abs/2408.12798
- Reese et al. (2026), TrojAI Final Report: https://arxiv.org/abs/2602.07152
- OWASP LLM04:2025 Data and Model Poisoning: https://genai.owasp.org/llmrisk/llm042025-data-and-model-poisoning/
- Gu et al. (2017), BadNets: https://arxiv.org/abs/1708.06733
- Qi et al. (2021), Hidden Killer: https://arxiv.org/abs/2105.12400
- Goldwasser et al. (2022), Planting Undetectable Backdoors in Machine Learning Models: https://arxiv.org/abs/2204.06974
- Carlini et al. (2023), Poisoning Web-Scale Training Datasets is Practical: https://arxiv.org/abs/2302.10149
- Wan et al. (2023), Poisoning Language Models During Instruction Tuning: https://arxiv.org/abs/2305.00944
- Mithril Security (2023), PoisonGPT: https://blog.mithrilsecurity.io/poisongpt-how-we-hid-a-lobotomized-llm-on-hugging-face-to-spread-fake-news/
- Yan et al. (2023), Virtual Prompt Injection: https://arxiv.org/abs/2307.16888
- Rando and Tramèr (2024), Universal Jailbreak Backdoors from Poisoned Human Feedback: https://arxiv.org/abs/2311.14455
- Hubinger et al. (2024), Sleeper Agents: https://arxiv.org/abs/2401.05566
- Yang et al. (2024), Watch Out for Your Agents!: https://arxiv.org/abs/2402.11208
- Liu et al. (2024), LoRATK: https://arxiv.org/abs/2403.00108
- Li et al. (2024), BadEdit: https://arxiv.org/abs/2403.13355
- Egashira et al. (2024), Exploiting LLM Quantization: https://arxiv.org/abs/2405.18137
- Souly et al. (2025), Poisoning Attacks on LLMs Require a Near-constant Number of Poison Samples: https://arxiv.org/abs/2510.07192
- Fogel et al. (2026), Inference-Time Backdoors via Chat Templates: https://arxiv.org/abs/2602.04653
- Zhan et al. (2026), Widening the Gap: Exploiting LLM Quantization via Outlier Injection: https://arxiv.org/abs/2605.15152
- Chen et al. (2018), Activation Clustering: https://arxiv.org/abs/1811.03728
- Qi et al. (2021), ONION: https://arxiv.org/abs/2011.10369
- Rando et al. (2024), Competition Report: Finding Universal Jailbreak Backdoors in Aligned LLMs: https://arxiv.org/abs/2404.14461
- Anthropic (2024), Simple probes can catch sleeper agents: https://www.anthropic.com/research/probes-catch-sleeper-agents
- Li et al. (2024), Chain-of-Scrutiny: https://arxiv.org/abs/2406.05948
- Marks et al. (2025), Auditing language models for hidden objectives: https://arxiv.org/abs/2503.10965
- Shen et al. (2025), BAIT: https://doi.org/10.1109/sp61157.2025.00103
- Zhong and Raghunathan (2025), Watch the Weights: https://arxiv.org/abs/2508.00161
- Wang et al. (2025), ConfGuard: https://arxiv.org/abs/2508.01365
- Bullwinkel et al. (2026), The Trigger in the Haystack: https://arxiv.org/abs/2602.03085
- Microsoft (2026), Detecting backdoored language models at scale: https://www.microsoft.com/en-us/security/blog/2026/02/04/detecting-backdoored-language-models-at-scale/
- Puertolas Merenciano et al. (2026), Weight space Detection of Backdoors in LoRA Adapters: https://arxiv.org/abs/2602.15195
- Honyal et al. (2026), Weight-Space LoRA Backdoor Detection Measures Training Distribution, Not Backdoors: https://arxiv.org/abs/2612.28778
- Liu et al. (2018), Fine-Pruning: https://arxiv.org/abs/1805.12185
- Li et al. (2024), CleanGen: https://arxiv.org/abs/2406.12257
- Zeng et al. (2024), BEEAR: https://arxiv.org/abs/2406.17092
- Min et al. (2025), CROW: https://arxiv.org/abs/2411.12768
- Hugging Face, Pickle Scanning: https://huggingface.co/docs/hub/security-pickle
- Hugging Face, Safetensors: https://github.com/huggingface/safetensors
- OWASP LLM06:2025 Excessive Agency: https://genai.owasp.org/llmrisk/llm062025-excessive-agency/
- Ollama Modelfile: https://docs.ollama.com/modelfile

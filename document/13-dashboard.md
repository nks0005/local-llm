# 대시보드

대시보드가 답할 질문은 하나입니다. 지금 이 로컬 모델이 메모리에 올라가 있고, 쓸 만한 속도로 답하고, 메모리가 포화되지 않는가.

Grafana는 그 질문을 시간 축의 숫자로 보여 줍니다. 테스트 통과, 출력 일치, KL divergence는 [검증](10-verification.md) 기록에 남깁니다. 런타임이 기본으로 내보내는 지표에는 정답 여부가 들어 있지 않습니다.

## Grafana가 보여 주는 것과 따로 두는 것

| 구분 | 어디에 두는가 | 예 |
| --- | --- | --- |
| 실행 중 상태 | Grafana | 처리 중인 요청, 대기 중인 요청, 최근 tokens/s, KV cache 사용량 |
| 기계 상태 | Grafana | RAM, GPU 사용률, GPU 메모리 |
| 통제된 속도 측정 | [성능](11-performance.md)의 기록 | `llama-bench`의 pp, tg |
| 재현과 정답 | [검증](10-verification.md)의 기록 | 출력 일치 횟수, 테스트 통과 |

`llama-bench`는 tokenization과 sampling 시간을 빼 두고 고정된 prompt·generation 길이로 잽니다. 대시보드의 최근 속도는 그때 들어온 실제 요청의 길이, 동시 요청 수, 이미 찬 컨텍스트에 따라 달라집니다. 두 숫자는 같은 표에 넣지 않습니다.

## 수집 경로

Grafana는 데이터 소스를 조회합니다. 로컬에서는 Prometheus를 두고, Prometheus가 각 대상의 `/metrics`를 긁습니다. Prometheus 시작 문서의 전역 기본 scrape 간격은 15초입니다.

```text
런타임 /metrics  ─┐
호스트 exporter  ─┼─ Prometheus ─ Grafana
GPU exporter     ─┘
```

Grafana 기본 HTTP 포트는 3000입니다. Prometheus 시작 문서의 상태 페이지는 `localhost:9090`입니다.

패널을 만들기 전에 대상의 `/metrics`를 직접 열어, 지금 실행 중인 버전이 실제로 내보내는 이름을 확인합니다. 문서의 이름과 실행 중인 서버의 이름이 다를 수 있습니다.

## 화면을 나누는 기준

Grafana 문서의 대시보드 원칙은 아래입니다.

- 대시보드는 하나의 질문에 답합니다. 질문이 없으면 그 대시보드가 필요한지 다시 봅니다.
- 서비스에는 RED를 씁니다. Rate는 초당 요청, Errors는 실패한 요청, Duration은 걸린 시간입니다.
- 기계에는 USE를 씁니다. Utilization은 자원이 바쁜 비율, Saturation은 큐 길이나 부하처럼 자원이 해야 할 일의 양, Errors는 오류 사건 수입니다.
- 네 가지 골든 시그널은 latency, traffic, errors, saturation입니다. RED에 saturation을 더한 형태입니다.
- 모델마다, 기계마다 대시보드를 복사하지 않습니다. template variable로 같은 화면에서 대상을 바꿉니다.
- 대시보드 JSON은 버전 관리에 둡니다.
- 대시보드에는 Text panel로 목적과 측정 조건을 적고, 패널에는 description을 답니다.
- refresh 주기는 데이터가 바뀌는 주기에 맞춥니다. 값이 천천히 바뀌면 짧은 주기로 새로고침하지 않습니다.

Grafana 문서는 USE가 기계가 어떤지, RED가 사용자가 어떤지를 보여 준다고 적습니다. 로컬 화면에서는 위쪽을 요청과 속도(RED, latency)에, 아래쪽을 메모리와 GPU(USE, saturation)에 둡니다.

## 로컬용 화면 하나

개인이 모델 하나를 쓰는 경우에는 대시보드 하나로 충분합니다. 모델이 둘 이상이면 `model` 또는 `model_name`을 변수로 둡니다.

위에서 아래로 아래 순서로 둡니다.

1. **상태.** 서버가 scrape에 응답하는지, 모델이 로드되어 있는지, 처리 중인 요청과 대기 중인 요청이 몇 개인지.
2. **속도.** 최근 prompt 처리 tokens/s, 최근 생성 tokens/s. vLLM이면 time to first token과 end-to-end latency의 분위수도 같이 봅니다.
3. **대기와 포화.** 대기 요청, 거절된 admission, KV cache 사용량.
4. **기계.** 호스트 RAM, GPU 사용률, GPU 메모리. 모델이 GPU에서 CPU로 밀렸는지는 이 줄과 속도 줄이 같이 움직입니다.
5. **검증으로 가는 링크.** Text panel에 측정 조건과 [검증](10-verification.md) 기록 위치를 적습니다. 테스트 통과 수는 이 화면에 올리지 않습니다.

단위가 다른 시계열은 왼쪽·오른쪽 Y축을 나눕니다. 누적 counter는 그대로 그리지 않고, 최근 구간의 `rate()`를 봅니다. Prometheus의 `rate()`는 range 안의 초당 평균 증가율이고, 프로세스 재시작으로 counter가 0으로 돌아간 경우도 보정합니다.

## 런타임별 수집

### llama.cpp server

`/metrics`는 `--metrics` 또는 `LLAMA_ARG_ENDPOINT_METRICS`를 켰을 때만 열립니다. 기본값은 꺼짐입니다. 현재 server README의 `--port` 기본값은 9931입니다. Docker 예시처럼 포트를 바꿨으면 scrape 대상도 그 포트로 맞춥니다.

router mode에서는 `?model={model_id}`가 필요합니다. 없으면 400과 `model name is missing from the request`를 돌려줍니다.

현재 README가 적는 지표 중, 로컬 화면에 먼저 둘 것은 아래입니다.

| 지표 | 타입 | README의 설명 |
| --- | --- | --- |
| `llamacpp:prompt_tokens_total` | Counter | 처리한 prompt 토큰 수 |
| `llamacpp:prompt_seconds_total` | Counter | prompt 처리 시간(초) |
| `llamacpp:prompt_tokens_seconds` | Gauge | 평균 prompt 처리량 tokens/s |
| `llamacpp:tokens_predicted_total` | Counter | 생성 토큰 수 |
| `llamacpp:tokens_predicted_seconds_total` | Counter | 생성 처리 시간(초) |
| `llamacpp:predicted_tokens_seconds` | Gauge | 평균 생성 처리량 tokens/s |
| `llamacpp:requests_processing` | Gauge | 처리 중인 요청 수 |
| `llamacpp:requests_deferred` | Gauge | 미뤄진 요청 수 |
| `llamacpp:n_tokens_max` | Counter | 관측된 컨텍스트 크기의 high watermark |
| `llamacpp:n_busy_slots_per_decode` | Gauge | `llama_decode()` 한 번당 바쁜 slot 수의 평균 |

최근 속도는 counter로 봅니다.

```text
rate(llamacpp:prompt_tokens_total[5m])
/
rate(llamacpp:prompt_seconds_total[5m])

rate(llamacpp:tokens_predicted_total[5m])
/
rate(llamacpp:tokens_predicted_seconds_total[5m])
```

README는 두 gauge를 average throughput이라고만 적습니다. 최근 몇 분의 속도와 같은 값인지는 scrape한 값의 움직임을 보고 판단합니다. 현재 목록에는 KV cache 사용률 지표가 없습니다. 메모리는 호스트와 GPU exporter에서 봅니다.

`--cache-disk`를 쓰지 않으면 disk prompt cache 지표는 0입니다. speculative decoding을 끄면 관련 counter는 0입니다. 쓰지 않는 기능의 패널은 만들지 않습니다.

`GET /slots`는 기본으로 열려 있고, slot별 속도, 처리 토큰, 샘플링 값을 JSON으로 줍니다. Prometheus 형식이 아니므로 Grafana의 Prometheus 패널에는 바로 넣지 않습니다. `GET /metrics`와 `GET /health`는 idle sleep 타이머를 다시 시작하지 않습니다.

### vLLM

OpenAI 호환 서버는 Prometheus metric logging이 기본으로 켜져 있습니다. 공식 예시의 원본 지표 주소는 `http://localhost:8000/metrics`입니다.

공식 Grafana 예시는 Prometheus와 Grafana를 Docker로 띄우고, `grafana.json`을 import합니다. 그 대시보드가 그리는 패널은 아래입니다.

- E2E Request Latency
- Token Throughput
- Inter Token Latency
- Time Per Output Token (TPOT)
- Scheduler State
- Time To First Token Latency
- Cache Utilization
- Request Prompt Length
- Request Generation Length
- Finish Reason
- Queue Time
- Requests Prefill and Decode Time
- Max Generation Token in Sequence Group

현재 예시 JSON이 쓰는 이름과, 설계 문서의 v1 목록이 먼저 적는 이름은 아래입니다.

| 볼 것 | 이름 | 타입 |
| --- | --- | --- |
| 처리 중 요청 | `vllm:num_requests_running` | Gauge |
| 대기 요청 | `vllm:num_requests_waiting` | Gauge |
| KV cache 사용 비율 | `vllm:kv_cache_usage_perc` | Gauge |
| prompt 토큰 | `vllm:prompt_tokens_total` | Counter |
| 생성 토큰 | `vllm:generation_tokens_total` | Counter |
| 끝난 요청 | `vllm:request_success_total` | Counter, `finished_reason` 라벨 |
| time to first token | `vllm:time_to_first_token_seconds` | Histogram |
| 요청 전체 시간 | `vllm:e2e_request_latency_seconds` | Histogram |
| 토큰 사이 간격 | `vllm:inter_token_latency_seconds` | Histogram |
| 요청별 출력 토큰당 시간 | `vllm:request_time_per_output_token_seconds` | Histogram |

설계 문서의 Grafana 절은 `vllm:prompt_tokens`, `vllm:request_success`처럼 `_total`이 없는 이름도 적습니다. 패널 쿼리는 import한 JSON과 실행 중인 `/metrics`를 기준으로 고칩니다.

Histogram의 분위수는 `histogram_quantile()`로 계산합니다. 공식 대시보드는 예를 들어 아래 형태를 씁니다.

```text
histogram_quantile(
  0.95,
  sum by (le) (rate(vllm:time_to_first_token_seconds_bucket{model_name="$model_name"}[$__rate_interval]))
)
```

설계 문서는 `vllm:inter_token_latency_seconds`가 streamed output 사이의 간격이고, 출력 하나에 토큰이 여러 개면 요청 단위 TPOT와 달라진다고 적습니다. 요청 단위 TPOT는 `vllm:request_time_per_output_token_seconds`입니다. 두 패널을 같은 숫자로 읽지 않습니다.

설계 문서의 v1 목록은 `vllm:kv_cache_usage_perc`를 사용한 KV cache block의 비율(0–1)이라고 적고, 같은 문서의 Grafana 절은 percentage of used cache blocks라고 적습니다. 패널 unit을 정하기 전에 실행 중인 `/metrics` 값을 확인합니다. 이 값은 GPU 메모리 전체 사용량과 다릅니다. GPU 메모리는 DCGM exporter에서 따로 봅니다.

### Ollama

2026-12-20에 확인한 Ollama 공식 문서는 사용량 지표를 API 응답 필드로 설명합니다. Prometheus `/metrics` 안내는 공식 문서에 없습니다. `ollama/ollama`의 `/metrics` 제안 `#16998`과 `#18508`은 같은 날 기준 open입니다. 두 제안 모두 `OLLAMA_METRICS`로 켜는 형태입니다.

공식 문서가 주는 값은 아래입니다.

`GET /api/ps`는 지금 메모리에 올라간 모델을 돌려줍니다. 문서 예시의 로컬 주소는 `http://localhost:11434/api/ps`입니다. 필드에는 `size`, `size_vram`, `context_length`, `details.quantization_level`, `expires_at`가 있습니다.

generate와 chat 응답에는 아래 필드가 있습니다. 시간 값의 단위는 나노초입니다.

| 필드 | 의미 |
| --- | --- |
| `total_duration` | 응답 생성에 걸린 시간 |
| `load_duration` | 모델 로드에 걸린 시간 |
| `prompt_eval_count` | prompt 토큰 수 |
| `prompt_eval_cached_count` | cache에서 읽은 prompt 토큰 수 |
| `prompt_eval_duration` | cache에 없던 prompt 토큰을 평가한 시간 |
| `eval_count` | 출력 토큰 수 |
| `eval_duration` | 출력 토큰을 생성한 시간 |

한 번의 생성 속도는 `eval_count / (eval_duration / 1e9)`입니다. prompt 쪽은 cache된 토큰을 빼고, `prompt_eval_count - prompt_eval_cached_count`를 `prompt_eval_duration`으로 나눕니다. 이 값은 요청이 끝난 뒤에야 응답에 들어옵니다. streaming이면 `done`이 `true`인 마지막 chunk에 들어옵니다.

Ollama를 Grafana에 올리려면, 위 API 값을 Prometheus 형식으로 바꿔 내보내는 수집기가 필요합니다. 수집기는 공식 런타임이 아닙니다. 수집기가 내보내는 이름을 패널에 적기 전에, 그 수집기의 `/metrics`와 공식 API 값이 같은지 한 번 대조합니다.

로드 상태만 볼 때는 `/api/ps`를 주기적으로 읽어 `size_vram`과 `context_length`를 기록하는 것으로 시작할 수 있습니다. 요청이 없을 때는 속도 필드가 새로 생기지 않습니다.

## 호스트와 GPU

모델 서버 지표만으로는 RAM이 부족한지, GPU가 바쁜지 알기 어렵습니다. Prometheus 문서는 이런 값을 별도 exporter로 받습니다.

- Node/system metrics exporter: Prometheus 조직이 official로 표시합니다. `node_exporter`의 기본 포트는 9100입니다. `meminfo` collector가 메모리 통계를 내보냅니다.
- NVIDIA DCGM exporter: GPU 텔레메트리를 Prometheus 형식으로 내보냅니다. 저장소에 Grafana dashboard JSON이 있습니다.

DCGM exporter의 기본 collector에 들어 있는 이름 중, 로컬 화면에 쓸 것은 `DCGM_FI_DEV_GPU_UTIL`과 `DCGM_FI_DEV_FB_USED`입니다. 문서의 canonical field는 각각 `DCGM_FI_DEV_GPU_UTIL_RATIO`와 `DCGM_FI_DEV_FB_USED`입니다. 설정한 필드가 모든 시스템에서 나온다고 문서는 보장하지 않습니다. 단위는 실행 중인 exporter의 `/metrics` HELP와 값을 보고 패널 unit을 맞춥니다.

GPU가 없거나 DCGM을 쓰지 않으면, 이 줄은 호스트 RAM과 런타임이 보고하는 적재 상태만 둡니다.

## 최소 구성

1. 쓰는 런타임의 수집 방법을 정합니다. llama.cpp는 `--metrics`, vLLM은 기본 `/metrics`, Ollama는 API 값을 내보내는 수집기입니다.
2. 호스트 exporter를 켭니다. NVIDIA GPU가 있으면 DCGM exporter도 켭니다.
3. Prometheus가 각 `/metrics`를 scrape하게 설정하고, 대상이 UP인지 확인합니다.
4. Grafana에 Prometheus 데이터 소스를 추가합니다.
5. vLLM이면 공식 `grafana.json`을 import하고, 나머지 런타임은 위의 화면 순서대로 패널을 만듭니다.
6. 대시보드 JSON을 저장소에 둡니다. Text panel에 모델, 양자화, 런타임 버전, 컨텍스트를 적습니다.
7. 설정이나 모델을 바꾼 뒤에는 대시보드의 속도만 보지 않고, [성능](11-performance.md)의 고정 측정과 [검증](10-verification.md)의 테스트 통과를 다시 기록합니다.

혼자 쓰는 로컬 화면의 첫 알림 후보는 두 가지입니다. 대상 scrape가 실패한 경우, 그리고 메모리가 계속 높은 채로 생성 속도가 떨어진 경우입니다. 임계값은 내 기계에서 평소 값을 본 뒤에 정합니다.

## 출처

- [Grafana dashboard best practices](https://grafana.com/docs/grafana/latest/dashboards/build-dashboards/best-practices/)
- [Grafana configure Grafana](https://grafana.com/docs/grafana/latest/setup-grafana/configure-grafana/)
- [Prometheus getting started](https://prometheus.io/docs/prometheus/latest/getting_started/)
- [Prometheus metric types](https://prometheus.io/docs/concepts/metric_types/)
- [Prometheus query functions](https://prometheus.io/docs/prometheus/latest/querying/functions/)
- [Prometheus exporters](https://prometheus.io/docs/instrumenting/exporters/)
- [node_exporter](https://github.com/prometheus/node_exporter)
- [llama.cpp server README](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)
- [vLLM Prometheus and Grafana](https://github.com/vllm-project/vllm/blob/main/examples/observability/prometheus_grafana/README.md)
- [vLLM metrics design](https://github.com/vllm-project/vllm/blob/main/docs/design/metrics.md)
- [vLLM production metrics](https://github.com/vllm-project/vllm/blob/main/docs/usage/metrics.md)
- [Ollama API usage](https://docs.ollama.com/api/usage)
- [Ollama list running models](https://docs.ollama.com/api/ps)
- [Ollama API introduction](https://docs.ollama.com/api)
- [ollama/ollama pull 16998](https://github.com/ollama/ollama/pull/16998)
- [ollama/ollama pull 18508](https://github.com/ollama/ollama/pull/18508)
- [DCGM Exporter Metrics](https://docs.nvidia.com/datacenter/dcgm/latest/reference/dcgm-exporter-metrics.html)
- [NVIDIA/dcgm-exporter](https://github.com/NVIDIA/dcgm-exporter)

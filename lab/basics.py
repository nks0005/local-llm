import json, math, sys, time, urllib.request

BASE = "http://127.0.0.1:11434"
MODEL = "qwen3:0.6b"


def post(path, body):
    req = urllib.request.Request(BASE + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read())


def get(path):
    with urllib.request.urlopen(BASE + path, timeout=60) as r:
        return json.loads(r.read())


def gen(prompt, **kw):
    body = {"model": MODEL, "prompt": prompt, "stream": False, **kw}
    return post("/api/generate", body)


def structure():
    info = post("/api/show", {"model": MODEL})
    mi = info["model_info"]
    arch = mi["general.architecture"]
    g = lambda k: mi.get(f"{arch}.{k}")
    d, L, H, KV = g("embedding_length"), g("block_count"), g("attention.head_count"), g("attention.head_count_kv")
    hd = g("attention.key_length") or d // H
    ff = g("feed_forward_length")
    keys = {k: v for k, v in mi.items() if not isinstance(v, list) and v is not None}
    return {
        "details": info.get("details"),
        "model_info": keys,
        "computed": {"head_dim": hd, "kv_bytes_per_token_f16": 2 * L * KV * hd * 2, "ffn": ff},
    }


def tokens():
    pairs = {
        "ko": "로컬 LLM이 어떻게 동작하는지 공부하고 있습니다.",
        "en": "I am studying how a local LLM works.",
        "ko_repeat": "로컬 LLM이 어떻게 동작하는지 공부하고 있습니다. " * 4,
    }
    out = {}
    for name, text in pairs.items():
        r = gen(text, raw=True, options={"num_predict": 1, "temperature": 0})
        out[name] = {"chars": len(text), "utf8_bytes": len(text.encode()), "prompt_eval_count": r["prompt_eval_count"]}
    r = gen(pairs["ko"], think=False, options={"num_predict": 1, "temperature": 0})
    out["ko_with_template"] = {"prompt_eval_count": r["prompt_eval_count"]}
    # 모델이 그대로 따라 쓰게 해서, 생성된 토큰 조각을 본다
    echo = "다음 문장을 그대로 한 번만 써라: 토크나이저는 한국어를 이렇게 나눕니다. Tokenizers split English like this."
    r = gen(echo, think=False, logprobs=True, options={"num_predict": 40, "temperature": 0})
    out["pieces"] = [lp["token"] for lp in r.get("logprobs", [])]
    return out


def probs():
    prompt = "대한민국의 수도는"
    r = gen(prompt, raw=True, logprobs=True, top_logprobs=5, options={"num_predict": 4, "temperature": 0})
    steps = []
    for lp in r["logprobs"]:
        steps.append({
            "chosen": lp["token"],
            "p": round(math.exp(lp["logprob"]), 4),
            "top": [(t["token"], round(math.exp(t["logprob"]), 4)) for t in lp["top_logprobs"]],
        })
    samples = {}
    for temp in (0, 1.0, 1.5):
        samples[str(temp)] = [
            gen("옛날 옛적에", raw=True, options={"num_predict": 12, "temperature": temp, "seed": s})["response"]
            for s in range(4)
        ]
    return {"steps": steps, "samples": samples}


def speed():
    unit = "로컬 LLM은 내 컴퓨터에서 실행하는 언어 모델입니다. "
    rows = []
    for reps in (1, 20, 80, 160):
        prompt = f"[{reps}] " + unit * reps
        r = gen(prompt, raw=True, options={"num_predict": 64, "temperature": 0, "num_ctx": 4096})
        rows.append({
            "prompt_tokens": r["prompt_eval_count"],
            "cached": r.get("prompt_eval_cached_count", 0),
            "prefill_ms": round(r["prompt_eval_duration"] / 1e6),
            "prefill_tps": round(r["prompt_eval_count"] / r["prompt_eval_duration"] * 1e9, 1),
            "gen_tokens": r["eval_count"],
            "gen_tps": round(r["eval_count"] / r["eval_duration"] * 1e9, 1),
        })
    return rows


def kv_memory():
    rows = []
    for ctx in (2048, 8192, 16384):
        post("/api/generate", {"model": MODEL, "keep_alive": 0})
        time.sleep(2)
        gen("hi", raw=True, options={"num_predict": 1, "num_ctx": ctx})
        ps = [m for m in get("/api/ps")["models"] if m["name"].startswith(MODEL)]
        rows.append({"num_ctx": ctx, "size_bytes": ps[0]["size"], "context_length": ps[0].get("context_length")})
    return rows


if __name__ == "__main__":
    steps = sys.argv[1:] or ["structure", "tokens", "probs", "speed", "kv_memory"]
    result = {s: globals()[s]() for s in steps}
    print(json.dumps(result, ensure_ascii=False, indent=1))

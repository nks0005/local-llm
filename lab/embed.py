#!/usr/bin/env python3
"""qwen3:0.6b의 입력 임베딩을 GGUF에서 읽고, 같은 토큰이 문맥에 따라 어떻게 이어지는지 잰다."""
import json, math, os, random, struct, urllib.request

BASE = "http://127.0.0.1:11434"
ROOT = os.path.expanduser("~/.ollama/models")
OUT = os.path.join(os.path.dirname(__file__), "results", "2026-12-31", "embeddings.json")
MODEL = "qwen3:0.6b"


def post(path, body, timeout=600):
    req = urllib.request.Request(BASE + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def blob():
    m = json.load(open(f"{ROOT}/manifests/registry.ollama.ai/library/qwen3/0.6b"))
    return [ROOT + "/blobs/" + l["digest"].replace(":", "-") for l in m["layers"] if l["mediaType"].endswith(".model")][0]


def read_gguf(path):
    f = open(path, "rb")
    rd = lambda fmt: struct.unpack(fmt, f.read(struct.calcsize(fmt)))[0]

    def rs():
        return f.read(rd("<Q"))

    simple = {0: "<B", 1: "<b", 2: "<H", 3: "<h", 4: "<I", 5: "<i", 6: "<f", 7: "<?", 10: "<Q", 11: "<q", 12: "<d"}

    def val(t):
        if t in simple:
            return rd(simple[t])
        if t == 8:
            return rs().decode("utf-8", "replace")
        et, n = rd("<I"), rd("<Q")
        return [val(et) for _ in range(n)]

    if f.read(4) != b"GGUF":
        raise SystemExit("GGUF가 아닙니다")
    rd("<I")
    nt, nk = rd("<Q"), rd("<Q")
    kv = {}
    for _ in range(nk):
        key = rs().decode()
        kv[key] = val(rd("<I"))
    tensors = {}
    for _ in range(nt):
        name = rs().decode()
        dims = [rd("<Q") for _ in range(rd("<I"))]
        tensors[name] = {"dims": dims, "type": rd("<I"), "offset": rd("<Q")}
    align = kv.get("general.alignment", 32)
    data = (f.tell() + align - 1) // align * align
    f.close()
    return kv, tensors, data


def fp16(u):
    return struct.unpack("<e", struct.pack("<H", u))[0]


def scale_min(j, q):
    if j < 4:
        return q[j] & 63, q[j + 4] & 63
    return (q[j + 4] & 0xF) | ((q[j - 4] >> 6) << 4), (q[j + 4] >> 4) | ((q[j] >> 6) << 4)


def dequant_q4k(raw):
    """ggml Q4_K 한 줄을 float로 푼다. 블록 256개, 144바이트."""
    out = []
    for i in range(0, len(raw), 144):
        blk = raw[i : i + 144]
        d = fp16(struct.unpack_from("<H", blk, 0)[0])
        dmin = fp16(struct.unpack_from("<H", blk, 2)[0])
        scales, qs = blk[4:16], blk[16:144]
        y = [0.0] * 256
        qi = yi = is_ = 0
        for _ in range(0, 256, 64):
            sc, m = scale_min(is_, scales)
            d1, m1 = d * sc, dmin * m
            sc, m = scale_min(is_ + 1, scales)
            d2, m2 = d * sc, dmin * m
            for l in range(32):
                y[yi] = d1 * (qs[qi + l] & 0xF) - m1
                yi += 1
            for l in range(32):
                y[yi] = d2 * (qs[qi + l] >> 4) - m2
                yi += 1
            qi += 32
            is_ += 2
        out.extend(y)
    return out


def cosine(a, b):
    dot = na = nb = 0.0
    for x, y in zip(a, b):
        dot += x * y
        na += x * x
        nb += y * y
    return dot / math.sqrt(na * nb)


def alphabet():
    bs = list(range(33, 127)) + list(range(161, 173)) + list(range(174, 256))
    cs = bs[:]
    n = 0
    for b in range(256):
        if b not in bs:
            bs.append(b)
            cs.append(256 + n)
            n += 1
    b2u = {b: chr(c) for b, c in zip(bs, cs)}
    return b2u, {v: k for k, v in b2u.items()}


B2U, U2B = alphabet()


def decode_piece(t):
    try:
        return bytes(U2B[ch] for ch in t).decode()
    except Exception:
        return t


def bpe(text, rank):
    x = [B2U[b] for b in text.encode()]
    while len(x) > 1:
        cands = [(rank[(x[i], x[i + 1])], i) for i in range(len(x) - 1) if (x[i], x[i + 1]) in rank]
        if not cands:
            break
        _, i = min(cands)
        x = x[:i] + [x[i] + x[i + 1]] + x[i + 2 :]
    return x


def main():
    path = blob()
    kv, tensors, data = read_gguf(path)
    vocab = kv["tokenizer.ggml.tokens"]
    rank = {tuple(m.split(" ")): i for i, m in enumerate(kv["tokenizer.ggml.merges"])}
    index = {t: i for i, t in enumerate(vocab)}
    emb = tensors["token_embd.weight"]
    dim, rows = emb["dims"]
    if emb["type"] != 12 or dim % 256:
        raise SystemExit(f"예상과 다른 임베딩 형식: {emb}")
    row_bytes = (dim // 256) * 144
    cache = {}

    def row(i):
        if i not in cache:
            with open(path, "rb") as f:
                f.seek(data + emb["offset"] + i * row_bytes)
                cache[i] = dequant_q4k(f.read(row_bytes))
        return cache[i]

    def token_ids(text):
        pieces = bpe(text, rank)
        return [{"piece": decode_piece(p), "id": index[p]} for p in pieces]

    words = [
        "king", "queen", " king", " queen", " man", " woman", "apple", "banana",
        " cat", " dog", " car", " bus", " Paris", " Seoul", " Korea", " France",
        " 서울", " 한국", " 일본", " 중국", " 미국", "배", " 배",
        "서울", "부산", " 부산",
    ]
    tokens = {w: token_ids(w) for w in words}

    pairs = [
        (" king", " queen"), (" man", " woman"), ("king", "queen"),
        ("apple", "banana"), (" cat", " dog"), (" car", " bus"), (" cat", " car"),
        (" Paris", " Seoul"), (" Seoul", " Korea"), (" Paris", " France"),
        (" 서울", " 한국"), (" 한국", " 일본"), (" 한국", " 미국"), (" 일본", " 중국"),
        ("king", "apple"), ("배", " 배"),
    ]
    sims = []
    for a, b in pairs:
        if len(tokens[a]) != 1 or len(tokens[b]) != 1:
            continue
        ia, ib = tokens[a][0]["id"], tokens[b][0]["id"]
        sims.append({"a": tokens[a][0]["piece"], "b": tokens[b][0]["piece"], "id_a": ia, "id_b": ib, "cosine": round(cosine(row(ia), row(ib)), 4)})

    rng = random.Random(1)
    rand = []
    for _ in range(200):
        i, j = rng.randrange(2000, 150000), rng.randrange(2000, 150000)
        if i != j:
            rand.append(cosine(row(i), row(j)))
    rand.sort()

    sample = row(tokens["king"][0]["id"])
    sentences = [
        "개가 사람을 물었다.",
        "사람이 개를 물었다.",
        "The river bank was",
        "The bank loan was",
        "나는 배를 타고",
        "나는 배를 먹고",
    ]
    gens = []
    for prompt in sentences:
        r = post("/api/generate", {
            "model": MODEL, "prompt": prompt, "raw": True, "stream": False,
            "options": {"num_predict": 12, "temperature": 0, "seed": 0},
        })
        gens.append({
            "prompt": prompt,
            "tokens": token_ids(prompt),
            "response": r.get("response"),
            "prompt_eval_count": r.get("prompt_eval_count"),
        })

    info = post("/api/show", {"model": MODEL})["model_info"]
    result = {
        "date": "2026-12-31",
        "model": MODEL,
        "note": "입력 임베딩은 GGUF의 Q4_K를 역양자화한 값이다. 원본 16비트와 다를 수 있다.",
        "gguf": {
            "embedding_length": kv.get("qwen3.embedding_length"),
            "rope_freq_base": kv.get("qwen3.rope.freq_base"),
            "context_length": kv.get("qwen3.context_length"),
            "token_embd": emb,
            "output_weight": tensors.get("output.weight"),
            "vocab": len(vocab),
            "params": rows * dim,
            "q4k_bytes": rows * row_bytes,
        },
        "ollama_show": {
            "embedding_length": info.get("qwen3.embedding_length"),
            "rope.freq_base": info.get("qwen3.rope.freq_base"),
        },
        "vector_king": {
            "dim": dim,
            "l2": round(math.sqrt(sum(x * x for x in sample)), 4),
            "first8": [round(x, 5) for x in sample[:8]],
        },
        "tokens": tokens,
        "pairs": sims,
        "random_cosine": {
            "n": len(rand),
            "min": round(rand[0], 4),
            "median": round(rand[len(rand) // 2], 4),
            "mean": round(sum(rand) / len(rand), 4),
            "p90": round(rand[int(len(rand) * 0.9)], 4),
            "p99": round(rand[int(len(rand) * 0.99)], 4),
            "max": round(rand[-1], 4),
        },
        "generations": gens,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(OUT)


if __name__ == "__main__":
    main()

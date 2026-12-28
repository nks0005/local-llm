import json, re, sys, unicodedata, urllib.request
from collections import Counter

BASE = "http://127.0.0.1:11434"


def post(path, body):
    req = urllib.request.Request(BASE + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as r:
        return json.loads(r.read())


KO = [
    "오늘은 날씨가 맑아서 공원에 산책을 다녀왔습니다.",
    "회의는 다음 주 화요일 오후 세 시로 미뤄졌습니다.",
    "이 함수는 입력된 문자열을 뒤집어서 반환합니다.",
    "서버의 메모리 사용량이 갑자기 늘어나서 원인을 찾고 있습니다.",
    "정부는 내년부터 대중교통 요금을 동결하기로 했습니다.",
    "아이들은 방학 동안 할머니 댁에서 지낼 예정입니다.",
    "새로 나온 스마트폰은 배터리가 하루 종일 갑니다.",
    "그 영화는 결말이 예상과 달라서 관객들이 놀랐습니다.",
    "데이터베이스 백업은 매일 새벽 두 시에 자동으로 실행됩니다.",
    "김치찌개를 끓일 때는 잘 익은 김치를 쓰는 것이 좋습니다.",
    "학생들은 시험이 끝나자마자 운동장으로 뛰어나갔습니다.",
    "이 문서는 로컬 언어 모델의 동작 원리를 설명합니다.",
]
EN = [
    "The weather was clear today, so I took a walk in the park.",
    "The meeting has been moved to next Tuesday at three in the afternoon.",
    "This function reverses the input string and returns it.",
    "The server's memory usage suddenly increased, and we are looking for the cause.",
    "The government decided to freeze public transportation fares starting next year.",
    "The children plan to stay at their grandmother's house during the vacation.",
    "The new smartphone has a battery that lasts all day.",
    "The movie's ending was different from what people expected, so the audience was surprised.",
    "The database backup runs automatically every day at two in the morning.",
    "When making kimchi stew, it is best to use well-fermented kimchi.",
    "The students ran out to the playground as soon as the exam was over.",
    "This document explains how a local language model works.",
]

QA = [
    ("대한민국의 수도는 어디야?", "What is the capital of South Korea?", ["서울", "seoul"]),
    ("일본의 수도는 어디야?", "What is the capital of Japan?", ["도쿄", "동경", "tokyo"]),
    ("프랑스의 수도는 어디야?", "What is the capital of France?", ["파리", "paris"]),
    ("물의 화학식은 뭐야?", "What is the chemical formula of water?", ["h2o", "h₂o"]),
    ("지구에서 가장 큰 바다는?", "What is the largest ocean on Earth?", ["태평양", "pacific"]),
    ("1년은 며칠이야? 숫자로 답해.", "How many days are in a year? Answer with a number.", ["365"]),
    ("태양계에서 가장 큰 행성은?", "What is the largest planet in the solar system?", ["목성", "jupiter"]),
    ("셰익스피어가 쓴 비극으로, 덴마크 왕자가 주인공인 작품은?", "Which Shakespeare tragedy has a Danish prince as its hero?", ["햄릿", "hamlet"]),
    ("한글을 만든 조선의 왕은?", "Which Joseon king created Hangul?", ["세종", "sejong"]),
    ("세계에서 가장 높은 산은?", "What is the highest mountain in the world?", ["에베레스트", "everest"]),
    ("사람의 정상 체온은 섭씨 약 몇 도야?", "About how many degrees Celsius is normal human body temperature?", ["37", "36.5"]),
    ("식물이 광합성에 쓰는 기체는?", "Which gas do plants use for photosynthesis?", ["이산화탄소", "co2", "co₂", "carbon dioxide"]),
    ("한국에서 가장 큰 섬은?", "What is the largest island in South Korea?", ["제주", "jeju"]),
    ("이순신 장군이 쓴 것으로 유명한 철갑선은?", "What armored ship is Admiral Yi Sun-sin famous for using?", ["거북선", "turtle ship"]),
    ("7 곱하기 8은?", "What is 7 times 8?", ["56"]),
    ("모나리자를 그린 화가는?", "Who painted the Mona Lisa?", ["다빈치", "다 빈치", "레오나르도", "leonardo", "vinci"]),
    ("상대성 이론을 발표한 과학자는?", "Which scientist published the theory of relativity?", ["아인슈타인", "einstein"]),
    ("배추김치의 주재료인 채소는?", "What vegetable is the main ingredient of baechu kimchi?", ["배추", "cabbage"]),
    ("1기압에서 물이 끓는 온도는 섭씨 몇 도야?", "At what temperature in Celsius does water boil at 1 atm?", ["100"]),
    ("아프리카에 있으며 세계에서 가장 긴 강으로 흔히 꼽히는 강은?", "Which African river is often called the longest in the world?", ["나일", "nile"]),
]


def byte_decoder():
    bs = list(range(33, 127)) + list(range(161, 173)) + list(range(174, 256))
    cs = bs[:]
    n = 0
    for b in range(256):
        if b not in bs:
            bs.append(b)
            cs.append(256 + n)
            n += 1
    return {chr(c): b for b, c in zip(bs, cs)}


U2B = byte_decoder()


def decode(tok, kind):
    if kind == "gpt2":
        return bytes(U2B[c] for c in tok).decode("utf-8")
    return tok.replace("\u2581", " ")


def script(ch):
    o = ord(ch)
    if 0xAC00 <= o <= 0xD7A3 or 0x1100 <= o <= 0x11FF or 0x3130 <= o <= 0x318F:
        return "hangul"
    if 0x4E00 <= o <= 0x9FFF or 0x3400 <= o <= 0x4DBF or 0x20000 <= o <= 0x2FFFF:
        return "han"
    if 0x3040 <= o <= 0x30FF:
        return "kana"
    if ch.isascii() and ch.isalpha():
        return "latin"
    if unicodedata.category(ch).startswith("L"):
        return "other_letter"
    return None


def vocab(model):
    info = post("/api/show", {"model": model, "verbose": True})
    mi = info["model_info"]
    arch = mi["general.architecture"]
    kind = mi["tokenizer.ggml.model"]
    toks = mi["tokenizer.ggml.tokens"]
    types = mi.get("tokenizer.ggml.token_type") or [1] * len(toks)
    cnt = Counter()
    syllables = set()
    for t, ty in zip(toks, types):
        if ty != 1:
            cnt["special_or_byte"] += 1
            continue
        try:
            s = decode(t, kind)
        except (UnicodeDecodeError, KeyError):
            cnt["partial_bytes"] += 1
            continue
        letters = [x for x in map(script, s) if x]
        cnt[Counter(letters).most_common(1)[0][0] if letters else "symbol_space_digit"] += 1
        core = s.strip()
        if len(core) == 1 and 0xAC00 <= ord(core) <= 0xD7A3:
            syllables.add(core)
    emb = mi.get(f"{arch}.embedding_length")
    params = mi.get("general.parameter_count")
    return {
        "arch": arch,
        "tokenizer": kind,
        "pre": mi.get("tokenizer.ggml.pre"),
        "vocab": len(toks),
        "embedding_length": emb,
        "parameter_count": params,
        "embedding_share": round(len(toks) * emb / params, 3) if emb and params else None,
        "scripts": dict(cnt),
        "hangul_share": round(cnt["hangul"] / len(toks), 4),
        "hangul_single_syllables": len(syllables),
        "capabilities": info.get("capabilities", []),
        "quantization": info["details"].get("quantization_level"),
    }


def count_tokens(model, text):
    one = post("/api/generate", {"model": model, "prompt": text, "raw": True, "stream": False,
                                  "options": {"num_predict": 1, "temperature": 0}})["prompt_eval_count"]
    two = post("/api/generate", {"model": model, "prompt": text + "\n" + text, "raw": True, "stream": False,
                                  "options": {"num_predict": 1, "temperature": 0}})["prompt_eval_count"]
    return two - one


def efficiency(model):
    ko, en = " ".join(KO), " ".join(EN)
    k, e = count_tokens(model, ko), count_tokens(model, en)
    return {"ko_chars": len(ko), "ko_tokens": k, "ko_chars_per_token": round(len(ko) / k, 2),
            "en_chars": len(en), "en_tokens": e, "en_chars_per_token": round(len(en) / e, 2),
            "ko_over_en_tokens": round(k / e, 2)}


def ask(model, q, think, n=48):
    body = {"model": model, "prompt": q, "stream": False, "options": {"num_predict": n, "temperature": 0}}
    if think:
        body["think"] = False
    return post("/api/generate", body)


def accuracy(model, think):
    rows = []
    for ko, en, keys in QA:
        row = {}
        for lang, q in (("ko", ko + " 짧게 답해."), ("en", en + " Answer briefly.")):
            text = ask(model, q, think)["response"].strip()
            row[lang] = {"ok": any(k in text.lower() for k in keys), "answer": text}
        rows.append(row)
    return {"ko": sum(r["ko"]["ok"] for r in rows), "en": sum(r["en"]["ok"] for r in rows), "rows": rows}


def speed(model, think):
    out = {}
    for lang, q in (("ko", "봄에 대해 한국어로 한 문단을 써 줘."), ("en", "Write one paragraph about spring in English.")):
        runs = []
        for _ in range(2):
            r = ask(model, q, think, n=128)
            text = r["response"]
            sec = r["eval_duration"] / 1e9
            runs.append({"tokens_per_s": r["eval_count"] / sec, "chars_per_s": len(text) / sec,
                         "chars_per_token": len(text) / r["eval_count"]})
        out[lang] = {k: round(sum(x[k] for x in runs) / len(runs), 2) for k in runs[0]}
    return out


if __name__ == "__main__":
    model = sys.argv[1]
    v = vocab(model)
    think = "thinking" in v["capabilities"]
    result = {"model": model, "vocab": v, "efficiency": efficiency(model),
              "accuracy": accuracy(model, think), "speed": speed(model, think)}
    post("/api/generate", {"model": model, "keep_alive": 0})
    print(json.dumps(result, ensure_ascii=False, indent=1))

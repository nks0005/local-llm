import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tokbench as tb

QWEN, EXAONE = "qwen3:0.6b", "exaone3.5:2.4b"


def call(model, prompt):
    body = {"model": model, "prompt": prompt, "stream": False,
            "options": {"num_predict": 96, "temperature": 0, "num_ctx": 2048}}
    if model == QWEN:
        body["think"] = False
    r = tb.post("/api/generate", body)
    return r["response"].strip(), r["total_duration"] / 1e9


def to_en(model, q):
    return call(model, "Translate the following Korean question into clear English. "
                       "Output only the English question.\n\n" + q)


def to_ko(model, a):
    return call(model, "Translate the following English text into Korean. "
                       "Output only the Korean translation.\n\n" + a)


def run(name, translator, answerer):
    rows, total = [], 0.0
    for ko, en, keys in tb.QA:
        steps = {}
        if translator is None:
            ans, t = call(answerer, ko + " 짧게 답해.")
            final, total = ans, total + t
        else:
            q_en, t1 = to_en(translator, ko)
            a_en, t2 = call(answerer, q_en + " Answer briefly.")
            final, t3 = to_ko(translator, a_en)
            total += t1 + t2 + t3
            steps = {"q_en": q_en, "a_en": a_en}
        rows.append({"q": ko, **steps, "final": final, "ok": any(k in final.lower() for k in keys)})
    return {"name": name, "ok": sum(r["ok"] for r in rows), "seconds": round(total, 1), "rows": rows}


if __name__ == "__main__":
    out = [
        run("qwen_alone_ko", None, QWEN),
        run("qwen_self_translate", QWEN, QWEN),
        run("exaone_translate_qwen_answer", EXAONE, QWEN),
        run("exaone_alone_ko", None, EXAONE),
    ]
    print(json.dumps(out, ensure_ascii=False, indent=1))

import argparse, json, re, sys, unicodedata
AR_DIAC = re.compile(r"[\u064B-\u0652]")
def normalise(text: str) -> str:
    t = unicodedata.normalize("NFC", text)
    t = AR_DIAC.sub("", t)
    t = re.sub(r"\s+", " ", t).strip()
    if not re.search(r"[\u0600-\u06FF]", t): t = t.lower()
    return t
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    seen, out, bad = set(), [], 0
    for line in open(a.inp, encoding="utf-8"):
        if not line.strip(): continue
        r = json.loads(line)
        if not all(k in r for k in ("id","text","region","category","source")): bad += 1; continue
        r["text"] = normalise(r["text"])
        key = r["text"]
        if key in seen: continue
        seen.add(key); out.append(r)
    with open(a.out, "w", encoding="utf-8") as f:
        for r in out: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"clean: kept={len(out)} dropped_dupes_or_bad={bad} out={a.out}")
if __name__ == "__main__": main()

import re
ARABIC = re.compile(r"[\u0600-\u06FF]")
DERJA_WORDS = {"ahla","labas","chnahwelek","yesser"," barcha","famma","mafamech","tawa","haka","علاش","كيفاش","قداش","برشا","توة","شنحوالك","لاباس","يعيشك","بربي"}
ARABIZI = {"chnahwelek","ahla","labas","yesser","barcha","tawa","kifech","3lech","9adech","ye3aychek","barbi","nheb","ma3adech"}
FRENCH = {"bonjour","merci","comment","pourquoi","est-ce","je","vous","avec","mais","alors","svp","sil vous"}
ENGLISH = {"hello","please","what","why","how","the","is","can you","thanks"}

def detect_language(text: str) -> str:
    t = text.strip().lower()
    if ARABIC.search(text):
        words = set(re.findall(r"[\u0600-\u06FF]+", text))
        if words & DERJA_WORDS: return "derja"
        return "arabic"
    toks = set(re.findall(r"[a-z\']+", t))
    if toks & ARABIZI or re.search(r"\b[379]\w+", t): return "derja"
    if toks & FRENCH: return "french"
    return "english"

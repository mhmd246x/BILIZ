import re
from collections import Counter
from difflib import SequenceMatcher

NEGATIONS = {"not", "no", "never", "false", "denied", "isn't", "wasn't",
             "yok", "değil", "hayır", "gerçekleşmedi", "bulunmuyor"}
STOPWORDS = {
    "the","and","for","that","with","this","from","was","were","are","has","have",
    "bir","ve","ile","için","bu","şu","olarak","olan","olduğu","çok","daha","gibi",
    "the","a","an","of","to","in","on","at","by","is","it","as","be","or"
}

def tokenize(text):
    return [w.lower() for w in re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿÇĞİÖŞÜçğıöşü0-9']+", text)
            if len(w) > 2 and w.lower() not in STOPWORDS]

def similarity(a, b):
    ta, tb = set(tokenize(a)), set(tokenize(b))
    if not ta or not tb:
        return 0.0
    jaccard = len(ta & tb) / len(ta | tb)
    sequence = SequenceMatcher(None, " ".join(sorted(ta)), " ".join(sorted(tb))).ratio()
    return round(0.65 * jaccard + 0.35 * sequence, 3)

def keyword_summary(text, limit=12):
    words = Counter(tokenize(text))
    return words.most_common(limit)

def source_quality(source):
    """Transparent heuristic indicator; never a truth score."""
    score, reasons = 0, []
    if source.get("url", "").startswith("https://"):
        score += 1; reasons.append("HTTPS URL provided")
    if source.get("publisher", "").strip():
        score += 1; reasons.append("Publisher identified")
    if source.get("published_at", "").strip():
        score += 1; reasons.append("Publication date provided")
    if len(source.get("content", "")) >= 500:
        score += 1; reasons.append("Substantive text provided")
    if source.get("source_type", "").lower() in {"official document", "research paper", "official statement"}:
        score += 1; reasons.append("Source type marked as primary/official")
    return {"score": score, "out_of": 5, "reasons": reasons,
            "label": ["Limited metadata","Some metadata","Moderate metadata",
                      "Good metadata","Strong metadata","Strong metadata"][score]}

def detect_contradictions(claim, sources):
    """Flags possible textual tension for human review; not a fact checker."""
    claim_tokens = set(tokenize(claim))
    results = []
    for src in sources:
        text = src.get("content", "")
        score = similarity(claim, text)
        lower = text.lower()
        negated = any(n in lower for n in NEGATIONS)
        if score >= 0.08:
            results.append({
                "source_id": src["id"], "title": src["title"],
                "similarity": score,
                "possible_tension": bool(negated and score >= 0.12),
                "reason": ("Related wording and negation detected; manual review required."
                           if negated and score >= 0.12 else
                           "Related wording detected; this is not proof of support.")
            })
    return sorted(results, key=lambda x: x["similarity"], reverse=True)

def analyze_claim(claim, sources):
    combined = " ".join(s.get("content", "") for s in sources)
    return {
        "claim": claim,
        "source_count": len(sources),
        "keywords": keyword_summary(combined),
        "source_assessments": [
            {"id": s["id"], "title": s["title"], **source_quality(s)} for s in sources
        ],
        "textual_review": detect_contradictions(claim, sources),
        "notice": ("Automated indicators are exploratory. They do not establish truth, "
                   "credibility, intent, or wrongdoing. Verify each source independently.")
    }

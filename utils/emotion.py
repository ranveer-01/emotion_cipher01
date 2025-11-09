# utils/emotion.py
"""
Improved lexicon-based emotion detector.

- Larger lexicon covering many emotion words and variants.
- Better token normalization (keeps contractions, strips punctuation).
- Simple suffix handling (ing/ed/s/ly) to increase matches without heavy NLP libs.
- Returns a list of (emotion, score) tuples (same as before) for compatibility.
"""

import re
from collections import Counter

# --------------------------------------------------------------------
# Expanded lexicon (12 categories)
# --------------------------------------------------------------------
LEXICON = {
    "joy": {
        "happy", "happiness", "joy", "ecstatic", "excited", "pleased", "delighted",
        "thrilled", "glad", "optimistic", "hopeful", "cheerful", "satisfied",
        "content", "grateful", "thankful", "relieved", "good", "great", "amazing",
        "awesome", "wonderful", "celebration", "celebrate", "success", "winning",
        "winner", "first", "accomplished", "achievement", "proud", "victory", "party",
        "blessed", "triumph"
    },
    "sadness": {
        "sad", "sadness", "down", "unhappy", "depressed", "mournful", "sorrow",
        "sorrowful", "blue", "heartbroken", "cry", "crying", "tears", "lonely", "alone",
        "grief", "miserable", "pain", "regret", "loss", "hopeless", "miss", "hurt",
        "broken"
    },
    "anger": {
        "angry", "anger", "mad", "furious", "irritated", "annoyed", "resentful",
        "rage", "hate", "disgusted", "outraged", "hostile", "offended", "jealous",
        "envious", "fuming", "bitter", "vengeful", "frustrated"
    },
    "fear": {
        "afraid", "fear", "scared", "fearful", "terrified", "panic", "worried",
        "concerned", "frightened", "horrified", "nervous", "alarmed", "uneasy",
        "shaken", "trembling", "paranoid", "dread"
    },
    "anxiety": {
        "anxious", "anxiety", "nervous", "uneasy", "tense", "stressed", "stress",
        "pressure", "insecure", "uncertain", "restless", "apprehensive", "overwhelmed",
        "worry", "worried"
    },
    "surprise": {
        "surprised", "astonished", "amazed", "shocked", "startled", "unexpected",
        "speechless", "stunned", "wow", "astonish"
    },
    "pride": {
        "proud", "pride", "accomplished", "successful", "achieved", "confidence",
        "honor", "glory", "recognition"
    },
    "love": {
        "love", "loved", "loving", "affection", "affectionate", "fond", "caring",
        "adore", "adoring", "devoted", "passionate", "romantic", "dear", "beloved"
    },
    "gratitude": {
        "grateful", "thankful", "appreciative", "indebted", "blessed", "thanks"
    },
    "hope": {
        "hope", "hopeful", "expect", "expecting", "positive", "optimistic", "faith", "believe"
    },
    "guilt": {
        "guilty", "ashamed", "sorry", "regretful", "remorseful", "apologetic", "fault",
        "blame", "mistake"
    },
    "disgust": {
        "disgust", "disgusted", "gross", "nauseated", "revolted", "repulsed", "sickened"
    },
}

# Build reverse lookup
WORD_TO_EMOTION = {}
for emo, words in LEXICON.items():
    for w in words:
        WORD_TO_EMOTION[w] = emo

# tokenization: include contractions and words with apostrophes
WORD_RE = re.compile(r"\b[\w']+\b", flags=re.UNICODE)


def normalize_token(tok: str) -> str:
    """Lowercase and reduce common suffixes to improve matches (lightweight stemming)."""
    tok = tok.lower().strip(".,!?;:\"()[]{}<>")
    # simple normalization for common English endings
    if len(tok) > 4:
        for suf in ("ing", "ed", "ly", "es", "s"):
            if tok.endswith(suf) and len(tok) - len(suf) >= 2:
                return tok[:-len(suf)]
    return tok


def tokenize(text: str):
    """Return list of normalized tokens from text."""
    if not isinstance(text, str):
        return []
    raw = WORD_RE.findall(text)
    return [normalize_token(t) for t in raw if t.strip()]


def detect_emotions(text: str, top_k: int = 2):
    """
    Return top_k emotions and their normalized scores as a list of (emotion, score).
    If no emotion words found, returns [('neutral', 1.0)].
    """
    tokens = tokenize(text)
    counts = Counter()

    for t in tokens:
        # exact match
        if t in WORD_TO_EMOTION:
            counts[WORD_TO_EMOTION[t]] += 1
        else:
            # fallback: try original token as-is (for words we didn't normalize)
            if t in WORD_TO_EMOTION:
                counts[WORD_TO_EMOTION[t]] += 1

    if not counts:
        return [("neutral", 1.0)]

    total = sum(counts.values())
    ranked = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)
    result = [(emo, round(cnt / total, 3)) for emo, cnt in ranked[:top_k]]
    return result


# quick manual test when running this file directly
if __name__ == "__main__":
    tests = [
        "I got good marks in my exams and my family is planning a celebration for getting first.",
        "I'm proud and grateful for the award.",
        "I am anxious and nervous about the meeting.",
        "The smell made me nauseated and disgusted."
    ]
    for t in tests:
        print(t)
        print("->", detect_emotions(t))
        print("---")

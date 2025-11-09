"""
utils/emotion.py

Emotion detection utility for the Emotion Cipher demo.
Uses a keyword-based lexicon approach to infer emotions from text.
"""

import re
from collections import Counter

LEXICON = {
    "joy": {
        "happy", "joy", "excited", "pleased", "delighted", "thrilled", "cheerful",
        "content", "grateful", "thankful", "good", "great", "amazing", "awesome",
        "wonderful", "celebration", "success", "winning", "first", "accomplished",
        "achievement", "achieved", "proud", "victory", "party", "blessed"
    },
    "sadness": {
        "sad", "down", "unhappy", "depressed", "blue", "heartbroken", "cry",
        "lonely", "grief", "miserable", "pain", "regret", "loss", "hopeless", "hurt"
    },
    "anger": {
        "angry", "mad", "furious", "irritated", "annoyed", "rage", "hate",
        "offended", "bitter", "jealous", "resentful", "envious", "fuming"
    },
    "fear": {
        "afraid", "scared", "fearful", "terrified", "worried", "frightened",
        "nervous", "alarmed", "uneasy", "shaken", "dread"
    },
    "anxiety": {
        "anxious", "nervous", "tense", "stressed", "insecure", "uncertain",
        "restless", "apprehensive", "overwhelmed"
    },
    "surprise": {
        "surprised", "amazed", "shocked", "startled", "astonished", "unexpected"
    },
    "pride": {
        "proud", "accomplished", "successful", "confidence", "honor", "glory"
    },
    "love": {
        "love", "loved", "affection", "fond", "caring", "adore", "devoted",
        "passionate", "romantic", "beloved"
    },
    "gratitude": {
        "grateful", "thankful", "appreciative", "indebted", "blessed"
    },
    "hope": {
        "hope", "hopeful", "positive", "optimistic", "faith", "believe"
    },
    "guilt": {
        "guilty", "ashamed", "sorry", "regretful", "apologetic", "fault", "mistake"
    },
    "disgust": {
        "disgusted", "gross", "nauseated", "revolted", "repulsed", "sickened"
    }
}

WORD_RE = re.compile(r"\b[a-zA-Z']+\b")


def tokenize(text: str):
    """Tokenize text into lowercase words."""
    return [t.lower() for t in WORD_RE.findall(text)]


def detect_emotions(text: str, top_k: int = 2):
    """
    Detect dominant emotions from text using a keyword-based lexicon approach.

    Args:
        text: Input text string.
        top_k: Number of top emotions to return (default 2).

    Returns:
        List of (emotion, score) tuples sorted by score descending.
    """
    tokens = tokenize(text)
    counts = Counter()

    for token in tokens:
        for emotion, words in LEXICON.items():
            if token in words or token.rstrip('s') in words:
                counts[emotion] += 1

    if not counts:
        return [("neutral", 1.0)]

    total = sum(counts.values())
    ranked = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)
    result = [(emo, round(cnt / total, 2)) for emo, cnt in ranked[:top_k]]
    return result


if __name__ == "__main__":
    # Quick test
    sample = "I am so happy and proud of my success!"
    print(detect_emotions(sample))

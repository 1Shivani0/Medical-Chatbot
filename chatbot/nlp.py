"""
MediBot NLP Utilities
Handles text normalisation, fuzzy matching, and free-text symptom extraction.
Designed to understand simple, broken, and misspelled English from any user.
"""

import re
from typing import List, Tuple, Optional

# ── Contraction expansion ──────────────────────────────────────────────────────
CONTRACTIONS = {
    "i'm": "i am", "i've": "i have", "i'd": "i would", "i'll": "i will",
    "can't": "cannot", "cant": "cannot", "won't": "will not", "don't": "do not",
    "doesn't": "does not", "didn't": "did not", "isn't": "is not",
    "aren't": "are not", "wasn't": "was not", "weren't": "were not",
    "it's": "it is", "that's": "that is", "there's": "there is",
    "what's": "what is", "how's": "how is", "he's": "he is", "she's": "she is",
    "they're": "they are", "we're": "we are", "you're": "you are",
    "i'm having": "i am having", "i'm feeling": "i am feeling",
    "i'm getting": "i am getting", "i've been": "i have been",
    "shouldn't": "should not", "couldn't": "could not", "wouldn't": "would not",
    "haven't": "have not", "hasn't": "has not", "hadn't": "had not",
    "i'm not": "i am not", "it's not": "it is not",
}

# ── Typo / shorthand corrections ──────────────────────────────────────────────
TYPO_MAP = {
    # fever
    "faver": "fever", "fevr": "fever", "fevar": "fever", "fevver": "fever",
    "hoot": "hot", "hoat": "hot", "hott": "hot", "hote": "hot",
    "temprature": "temperature", "tempreture": "temperature", "temperture": "temperature",
    # headache
    "headche": "headache", "headach": "headache", "hedache": "headache",
    "headake": "headache", "headeck": "headache",
    # stomach
    "stomache": "stomach", "stomack": "stomach", "stomak": "stomach",
    "stomuch": "stomach", "stomich": "stomach",
    # cough
    "coff": "cough", "cogh": "cough", "caugh": "cough", "cof": "cough",
    # diarrhea
    "diarea": "diarrhea", "diarrhoea": "diarrhea", "diarhea": "diarrhea",
    "diarrea": "diarrhea", "diarreah": "diarrhea",
    # vomiting
    "vommiting": "vomiting", "vomitting": "vomiting", "vomting": "vomiting",
    # dizziness
    "dizzyness": "dizziness", "dizzines": "dizziness", "dizznes": "dizziness",
    # insomnia
    "insomia": "insomnia", "insomnea": "insomnia", "insomnia": "insomnia",
    # fatigue
    "fatiqe": "fatigue", "fatiuge": "fatigue", "fateeg": "fatigue",
    # nausea
    "nausious": "nauseous", "nausous": "nauseous", "nauseas": "nausea",
    # throat
    "throath": "throat", "throut": "throat", "troat": "throat",
    # pain
    "painn": "pain", "pian": "pain", "paine": "pain",
    # body
    "bady": "body", "boody": "body", "bodi": "body",
    # feeling
    "feelling": "feeling", "feelng": "feeling", "feling": "feeling",
    # suddenly
    "sudenly": "suddenly", "suddeny": "suddenly", "suddenlly": "suddenly",
    # breathing
    "breathng": "breathing", "brething": "breathing", "breating": "breathing",
    # weakness
    "weaknes": "weakness", "weekness": "weakness", "weaknss": "weakness",
    # shorthand
    "bp": "blood pressure",
    "loosemotion": "loose motion", "loosemotions": "loose motions",
    "stomachache": "stomach ache", "tummyache": "tummy ache",
    "backache": "back ache",
}

# ── Body part → symptom mapping ────────────────────────────────────────────────
# When user says "my X hurts/pain/problem" → map to symptom
BODY_PART_MAP = {
    "head":       "headache",
    "skull":      "headache",
    "forehead":   "headache",
    "temple":     "headache",
    "stomach":    "abdominal pain",
    "tummy":      "abdominal pain",
    "belly":      "abdominal pain",
    "abdomen":    "abdominal pain",
    "gut":        "abdominal pain",
    "chest":      "chest pain",
    "heart":      "chest pain",
    "back":       "back pain",
    "spine":      "back pain",
    "waist":      "back pain",
    "throat":     "sore throat",
    "neck":       "sore throat",
    "knee":       "joint pain",
    "elbow":      "joint pain",
    "shoulder":   "joint pain",
    "hip":        "joint pain",
    "ankle":      "joint pain",
    "wrist":      "joint pain",
    "joint":      "joint pain",
    "joints":     "joint pain",
    "skin":       "rash",
    "eye":        "headache",
    "eyes":       "headache",
    "ear":        "headache",
    "nose":       "cough",
    "lung":       "shortness of breath",
    "lungs":      "shortness of breath",
    "breath":     "shortness of breath",
    "breathing":  "shortness of breath",
}

# ── Feeling/state words → symptom ─────────────────────────────────────────────
FEELING_MAP = {
    "hot":        "fever",
    "warm":       "fever",
    "burning":    "fever",
    "feverish":   "fever",
    "cold":       "fever",
    "chills":     "fever",
    "shivering":  "fever",
    "sweating":   "fever",
    "sweaty":     "fever",
    "heavy":      "headache",
    "tired":      "fatigue",
    "exhausted":  "fatigue",
    "weak":       "fatigue",
    "drained":    "fatigue",
    "lethargic":  "fatigue",
    "sleepy":     "fatigue",
    "dizzy":      "dizziness",
    "spinning":   "dizziness",
    "giddy":      "dizziness",
    "lightheaded":"dizziness",
    "nauseous":   "nausea",
    "queasy":     "nausea",
    "sick":       "nausea",
    "vomiting":   "vomiting",
    "puking":     "vomiting",
    "itchy":      "rash",
    "itching":    "rash",
    "swollen":    "joint pain",
    "stiff":      "joint pain",
    "bloated":    "abdominal pain",
    "cramping":   "abdominal pain",
    "constipated":"abdominal pain",
    "breathless": "shortness of breath",
    "anxious":    "insomnia",
    "restless":   "insomnia",
    "awake":      "insomnia",
}

# ── Fuzzy character similarity ─────────────────────────────────────────────────
def _char_similarity(a: str, b: str) -> float:
    """Simple character-overlap similarity ratio (0.0 – 1.0)."""
    if not a or not b:
        return 0.0
    a, b = a.lower(), b.lower()
    if a == b:
        return 1.0
    # Levenshtein-lite: count matching chars in order
    longer = a if len(a) >= len(b) else b
    shorter = b if len(a) >= len(b) else a
    matches = sum(1 for c in shorter if c in longer)
    return matches / len(longer)


def _levenshtein(s1: str, s2: str) -> int:
    """Compute Levenshtein edit distance between two strings."""
    if len(s1) < len(s2):
        return _levenshtein(s2, s1)
    if not s2:
        return len(s1)
    prev = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr = [i + 1]
        for j, c2 in enumerate(s2):
            curr.append(min(prev[j + 1] + 1, curr[j] + 1, prev[j] + (c1 != c2)))
        prev = curr
    return prev[-1]


# ── Common English words that must NOT be fuzzy-corrected ─────────────────────
_PROTECTED = {
    "well","hard","heavy","skin","head","back","body","feel","felt","very",
    "good","bad","pain","hurt","ache","sore","sick","weak","warm","cold",
    "hot","stop","keep","have","been","from","with","that","this","they",
    "them","then","than","when","what","your","mine","some","more","much",
    "also","just","only","even","over","into","onto","upon","like","make",
    "take","give","come","know","time","year","long","high","left","right",
    "hand","face","eyes","nose","ears","arms","legs","feet","toes","lips",
    "neck","knee","hip","rib","jaw","gum","lip","toe","arm","leg","eye",
    "ear","gut","gas","dry","wet","red","raw","new","old","big","fat","fit",
    "run","sit","lie","eat","try","say","see","get","put","set","let","cut",
    "hit","bit","sit","lot","bit","few","all","any","one","two","six","ten",
    "day","ago","now","yet","too","not","but","and","for","nor","the","are",
    "was","has","had","did","its","our","his","her","him","she","who","how",
    "why","yes","yep","nah","nope","okay","ok","sure","fine","done","gone",
    "morning","evening","night","today","yesterday","week","month","year",
    "since","after","before","during","while","until","unless","though",
    "because","although","however","therefore","suddenly","slowly","quickly",
    "always","never","often","sometimes","usually","already","still","again",
    # Action words that must not be corrected
    "call","ask","tell","show","give","help","need","want","know","find",
    "home","more","other","another","also","same","next","last","first",
    "what","when","where","which","about","with","from","into","onto",
}

def fuzzy_correct(word: str, candidates: List[str], max_dist: int = 2) -> Optional[str]:
    """Return the closest candidate within max_dist edit distance, or None."""
    if len(word) <= 3 or word in _PROTECTED:
        return None
    best, best_dist = None, max_dist + 1
    for cand in candidates:
        d = _levenshtein(word, cand)
        if d < best_dist:
            best_dist = d
            best = cand
    return best if best_dist <= max_dist else None


# ── Main normaliser ────────────────────────────────────────────────────────────
_KNOWN_WORDS = list(TYPO_MAP.keys()) + [
    "fever", "headache", "cough", "pain", "stomach", "back", "chest",
    "throat", "dizzy", "tired", "weak", "nausea", "vomiting", "diarrhea",
    "rash", "insomnia", "fatigue", "breathing", "blood", "pressure",
    "sugar", "heart", "body", "feeling", "hot", "cold", "burning",
]

def normalise(text: str) -> str:
    """
    Full normalisation pipeline:
    1. Lowercase + strip
    2. Expand contractions
    3. Fix known typos (exact)
    4. Fuzzy-correct unknown words against known medical vocabulary
    5. Collapse whitespace
    """
    text = text.lower().strip()

    # 1. Expand contractions (longest first to avoid partial matches)
    for contraction in sorted(CONTRACTIONS, key=len, reverse=True):
        text = text.replace(contraction, CONTRACTIONS[contraction])

    # 2. Fix known typos word by word
    words = text.split()
    corrected = []
    for w in words:
        # strip punctuation for lookup
        clean = re.sub(r"[^a-z]", "", w)
        if clean in TYPO_MAP:
            corrected.append(TYPO_MAP[clean])
        else:
            # fuzzy correct if word looks medical-ish (length > 3)
            if len(clean) > 3:
                fix = fuzzy_correct(clean, _KNOWN_WORDS, max_dist=2)
                corrected.append(fix if fix else w)
            else:
                corrected.append(w)
    text = " ".join(corrected)

    # 3. Collapse whitespace
    text = re.sub(r"\s+", " ", text).strip()
    return text


# ── Free-text symptom extractor ────────────────────────────────────────────────
def extract_symptoms_from_freetext(text: str) -> List[str]:
    """
    Extract symptom keywords from completely free-form text.
    Handles patterns like:
      - "body feeling hot suddenly"
      - "my head is very heavy"
      - "stomach is paining since morning"
      - "cant stop coughing"
      - "eyes are burning"
    Returns list of canonical symptom names.
    """
    found = set()
    words = text.split()

    # 1. Check each word against feeling map
    for w in words:
        clean = re.sub(r"[^a-z]", "", w)
        if clean in FEELING_MAP:
            found.add(FEELING_MAP[clean])

    # 2. Check body part + pain/problem pattern
    pain_words = {"hurt", "hurts", "hurting", "pain", "paining", "ache",
                  "aching", "sore", "burning", "heavy", "tight", "problem",
                  "issue", "bad", "terrible", "awful", "killing", "bothering"}

    for i, w in enumerate(words):
        clean = re.sub(r"[^a-z]", "", w)
        if clean in BODY_PART_MAP:
            # Check surrounding words for pain indicators
            context = set()
            for j in range(max(0, i-2), min(len(words), i+3)):
                context.add(re.sub(r"[^a-z]", "", words[j]))
            if context & pain_words or True:  # body part alone is enough
                found.add(BODY_PART_MAP[clean])

    # 3. Check for "since X days/hours" → likely symptom context
    # (already handled by alias matching in engine)

    return list(found)


# ── Duration / severity extractor ─────────────────────────────────────────────
def extract_duration(text: str) -> Optional[str]:
    """Extract duration mentions like 'since 2 days', 'for 3 hours'."""
    patterns = [
        r"since\s+(\d+\s+(?:day|days|hour|hours|week|weeks|month|months))",
        r"for\s+(\d+\s+(?:day|days|hour|hours|week|weeks|month|months))",
        r"(\d+\s+(?:day|days|hour|hours|week|weeks|month|months))\s+ago",
        r"since\s+(yesterday|morning|last night|last week|last month)",
        r"since\s+(today|this morning|this evening)",
    ]
    for p in patterns:
        m = re.search(p, text)
        if m:
            return m.group(1)
    return None


def extract_severity_words(text: str) -> str:
    """Detect severity descriptors in text."""
    if any(w in text for w in ["very", "severe", "terrible", "worst", "extreme",
                                 "unbearable", "killing", "awful", "bad", "badly",
                                 "lot", "lots", "much", "really", "so much"]):
        return "severe"
    if any(w in text for w in ["little", "slight", "mild", "bit", "small",
                                 "minor", "tiny", "not much"]):
        return "mild"
    return "moderate"

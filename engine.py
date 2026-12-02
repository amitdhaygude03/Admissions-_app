"""Prediction engine for the Stream & Career Predictor.

The model is a transparent, weighted scoring system (not a black box):

    fit = academic part  +  interest part  -  reality-check penalties

* academic part  = how well your marks match what the path demands
                   (65 % absolute marks + 35 % "is this where your strengths are")
* interest part  = how many of your chosen interests match the path (25 % weight)
* penalties      = weak marks in must-have subjects, not meeting the usual cut-off,
                   or a mismatch with your entrance-exam comfort / study-length wish

Because every number is visible in data.py, the result can always be explained.
"""
from __future__ import annotations

from data import (CAREERS_12, INTERESTS, STREAMS_10, STREAMS_12, SUBJECTS_10)

INTEREST_WEIGHT = 0.25   # share of the final score coming from interests
ABS_SHARE = 0.65         # share of the academic part that is absolute marks
REL_SHARE = 0.35         # share of the academic part that is relative strength


def _clamp(x: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, x))


def _weighted(marks: dict, weights: dict):
    """Weighted average over the subjects the student actually has.

    Weights of missing subjects are dropped and the rest are re-normalised.
    Returns (weighted_average, relative_strength_deviation, used_weight_share).
    """
    present = {k: w for k, w in weights.items() if k in marks}
    total = sum(present.values())
    if total == 0:
        return None
    norm = {k: w / total for k, w in present.items()}
    avg_all = sum(marks.values()) / len(marks)
    acc = sum(marks[k] * w for k, w in norm.items())
    dev = sum((marks[k] - avg_all) * w for k, w in norm.items())
    return acc, dev, total


def _interest_score(selected: list, tags: list):
    """0-100 score for how well chosen interests match a path's tags."""
    if not selected:
        return None
    matches = len(set(selected) & set(tags))
    denom = max(1, min(len(selected), len(tags), 3))
    return _clamp(100.0 * matches / denom)


def _confidence(scores: list) -> tuple[str, str]:
    """Describe how decisive the top result is (based on the gap to #2)."""
    if len(scores) < 2:
        return "High", "The top match is clear."
    gap = scores[0] - scores[1]
    if gap >= 8:
        return "High", "Your profile clearly points to the top match."
    if gap >= 3:
        return "Medium", "The top match leads, but the next option is also reasonable."
    return "Close call", "The top two options are very close — explore both before deciding."


def _level(score: float) -> str:
    if score >= 80:
        return "Excellent fit"
    if score >= 68:
        return "Strong fit"
    if score >= 55:
        return "Good fit"
    if score >= 42:
        return "Possible fit"
    return "Needs extra effort"


# ==========================================================================
# AFTER 10th
# ==========================================================================
def predict_after_10th(marks: dict, interests: list | None = None) -> dict:
    """marks: keys of SUBJECTS_10 -> 0-100.  interests: keys of INTERESTS."""
    interests = interests or []
    avg = sum(marks.values()) / len(marks)
    results = []

    for key, s in STREAMS_10.items():
        acc, dev, _ = _weighted(marks, s["weights"])
        rel = _clamp(50 + 2.5 * dev)
        academic = (ABS_SHARE * acc + REL_SHARE * rel) * s["scale"]

        penalty = 0.0
        weak = []
        if s["key_subjects"]:
            low = min(marks[k] for k in s["key_subjects"])
            if low < s["min_key"]:
                penalty = min(30.0, (s["min_key"] - low) * 0.8)
            weak = [SUBJECTS_10[k] for k in s["key_subjects"] if marks[k] < s["min_key"]]

        inter = _interest_score(interests, s["tags"])
        base = academic - penalty
        score = base if inter is None else (1 - INTEREST_WEIGHT) * base + INTEREST_WEIGHT * inter
        score = _clamp(score)

        strong = sorted(s["weights"], key=lambda k: -s["weights"][k] * marks[k])
        strong = [SUBJECTS_10[k] for k in strong if marks[k] >= 70][:2]

        results.append({
            "key": key, "score": round(score, 1), "level": _level(score),
            "academic": round(academic, 1), "interest": None if inter is None else round(inter),
            "weak_subjects": weak, "strong_subjects": strong,
            "matched_interests": [INTERESTS[t] for t in interests if t in s["tags"]],
            **{k: s[k] for k in ("name", "emoji", "tagline", "next", "careers")},
        })

    results.sort(key=lambda r: -r["score"])
    conf, conf_msg = _confidence([r["score"] for r in results])

    # Science sub-group hint (PCM vs PCB)
    sci_hint = None
    top = results[0]["key"]
    if top in ("pcm", "pcb"):
        if marks["math"] >= marks["science"] + 8:
            sci_hint = "Your Maths is clearly stronger than Science — PCM suits you better than PCB."
        elif marks["science"] >= marks["math"] + 8:
            sci_hint = "Your Science is clearly stronger than Maths — PCB (or PCMB if you can handle both) may suit you."
        else:
            sci_hint = "Your Maths and Science are balanced — you could even consider PCMB (both Maths & Biology)."

    return {"average": round(avg, 1), "results": results, "confidence": conf,
            "confidence_msg": conf_msg, "science_hint": sci_hint}


# ==========================================================================
# AFTER 12th
# ==========================================================================
def predict_after_12th(stream: str, marks: dict, interests: list | None = None,
                       exam_comfort: str = "Medium", study_length: str = "Any") -> dict:
    """
    stream        : key of STREAMS_12
    marks         : subject key -> 0-100 (only the subjects of that stream)
    interests     : keys of INTERESTS
    exam_comfort  : "High" | "Medium" | "Low"  – comfort with tough entrance-exam preparation
    study_length  : "Short" (≤ 3-4 yrs) | "Any"
    """
    interests = interests or []
    overall = sum(marks.values()) / len(marks)
    out = []

    for c in CAREERS_12:
        if stream not in c["streams"]:
            continue
        w = _weighted(marks, c["weights"])
        if w is None:
            continue
        acc, dev, used = w
        rel = _clamp(50 + 2.5 * dev)
        academic = ABS_SHARE * acc + REL_SHARE * rel

        notes = []
        # 1) cut-off reality check
        penalty = 0.0
        if acc < c["cutoff"]:
            penalty += min(35.0, (c["cutoff"] - acc) * 0.8)
            notes.append(f"Usually needs about {c['cutoff']}%+ in the key subjects")
        # 1b) ambition nudge: top-tier (competitive-exam) paths you clear comfortably
        if c["exam_level"] == 2 and acc >= c["cutoff"] + 5:
            penalty -= 3.0
        # 2) low coverage – path's main subjects aren't in the student's stream
        if used < 0.55:
            penalty += 8
        # 3) exam comfort
        if c["exam_level"] == 2:
            penalty += {"High": 0, "Medium": 2, "Low": 14}.get(exam_comfort, 2)
            if exam_comfort == "Low":
                notes.append("Needs serious entrance-exam preparation")
        elif c["exam_level"] == 1 and exam_comfort == "Low":
            penalty += 4
        # 4) study length
        if study_length == "Short" and c["years"] >= 4.5:
            penalty += 8
            notes.append("Long course duration")

        inter = _interest_score(interests, c["tags"])
        base = academic - penalty
        score = base if inter is None else (1 - INTEREST_WEIGHT) * base + INTEREST_WEIGHT * inter
        score = _clamp(score)

        strong = sorted(c["weights"], key=lambda k: -(c["weights"][k] * marks.get(k, 0)))
        sub_names = STREAMS_12[stream]["subjects"]
        strong = [sub_names[k].split(" (")[0] for k in strong if k in marks and marks[k] >= 70][:2]

        out.append({
            "name": c["name"], "emoji": c["emoji"], "score": round(score, 1), "level": _level(score),
            "exams": c["exams"], "careers": c["careers"], "years": c["years"],
            "exam_level": c["exam_level"], "notes": notes, "strong_subjects": strong,
            "matched_interests": [INTERESTS[t] for t in interests if t in c["tags"]],
        })

    out.sort(key=lambda r: -r["score"])
    conf, conf_msg = _confidence([r["score"] for r in out])
    safe = next((r for r in out if r["exam_level"] == 0 and r["score"] >= 45), None)
    return {"overall": round(overall, 1), "results": out, "confidence": conf,
            "confidence_msg": conf_msg, "backup": safe}

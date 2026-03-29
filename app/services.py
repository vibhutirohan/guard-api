from datetime import datetime
from typing import Dict, List

POINTS_MAP = {
    1: -10,
    2: -5,
    3: 5,
    4: 10,
    5: 20,
}

FEEDBACK_BONUS = {
    100: 5,
    50: 2,
    10: 0,
}

TIER_THRESHOLDS = [
    (200, "Expert"),
    (100, "Senior"),
    (40, "Member"),
    (0, "New"),
]


def calculate_points(stars: int, feedback: str = "") -> Dict[str, int]:
    if stars not in POINTS_MAP:
        raise ValueError("Stars must be between 1 and 5.")

    base = POINTS_MAP[stars]
    bonus = 0

    if stars >= 3 and feedback.strip():
        length = len(feedback.strip())
        for threshold in sorted(FEEDBACK_BONUS.keys(), reverse=True):
            if length >= threshold:
                bonus = FEEDBACK_BONUS[threshold]
                break

    return {
        "base": base,
        "bonus": bonus,
        "total": base + bonus,
    }


def get_tier(points: int) -> str:
    for threshold, tier in TIER_THRESHOLDS:
        if points >= threshold:
            return tier
    return "New"


def new_helper(helper_id: int, name: str, speciality: str = "General") -> dict:
    return {
        "id": helper_id,
        "name": name,
        "speciality": speciality,
        "points": 0,
        "reviews": [],
    }


def apply_review(helper: dict, stars: int, feedback: str, seeker_name: str = "Anonymous") -> dict:
    result = calculate_points(stars, feedback)

    points_before = helper["points"]
    tier_before = get_tier(points_before)

    helper["points"] = max(0, helper["points"] + result["total"])

    review_record = {
        "seeker": seeker_name,
        "stars": stars,
        "feedback": feedback,
        "base": result["base"],
        "bonus": result["bonus"],
        "total": result["total"],
        "before": points_before,
        "after": helper["points"],
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    helper["reviews"].append(review_record)

    points_after = helper["points"]
    tier_after = get_tier(points_after)

    return {
        "helper_id": helper["id"],
        "helper_name": helper["name"],
        "base": result["base"],
        "bonus": result["bonus"],
        "total": result["total"],
        "points_before": points_before,
        "points_after": points_after,
        "tier_before": tier_before,
        "tier_after": tier_after,
        "tier_changed": tier_before != tier_after,
        "review": review_record,
    }


def get_helper_summary(helper: dict) -> dict:
    reviews = helper["reviews"]
    total = len(reviews)
    avg = round(sum(r["stars"] for r in reviews) / total, 2) if total else 0.0

    breakdown = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    for review in reviews:
        breakdown[review["stars"]] += 1

    return {
        "helper_id": helper["id"],
        "name": helper["name"],
        "speciality": helper["speciality"],
        "points": helper["points"],
        "tier": get_tier(helper["points"]),
        "total_reviews": total,
        "average_rating": avg,
        "breakdown": breakdown,
    }


def get_leaderboard(helpers: List[dict]) -> List[dict]:
    ranked = sorted(helpers, key=lambda h: h["points"], reverse=True)
    leaderboard = []

    for index, helper in enumerate(ranked, start=1):
        reviews = helper["reviews"]
        avg = round(sum(r["stars"] for r in reviews) / len(reviews), 2) if reviews else 0.0

        leaderboard.append(
            {
                "rank": index,
                "helper_id": helper["id"],
                "name": helper["name"],
                "speciality": helper["speciality"],
                "points": helper["points"],
                "tier": get_tier(helper["points"]),
                "total_reviews": len(reviews),
                "average_rating": avg,
            }
        )

    return leaderboard

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

import app.store as store_module
from app.schemas import (
    ApplyReviewResponse,
    CalculatePointsRequest,
    CalculatePointsResponse,
    CreateHelperRequest,
    HelperResponse,
    HelperSummaryResponse,
    LeaderboardEntry,
    ReviewRequest,
)
from app.services import (
    apply_review,
    calculate_points,
    get_helper_summary,
    get_leaderboard,
    get_tier,
    new_helper,
)
from app.store import helpers_store, seed_helpers

app = FastAPI(
    title="GuardAI Feedback Points API",
    description="REST API for helper points, reviews, summaries, and leaderboard.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event() -> None:
    if not helpers_store:
        seed_helpers()


@app.get("/")
def root() -> dict:
    return {
        "message": "GuardAI Feedback Points API is running.",
        "docs": "/docs",
    }


@app.post("/calculate-points", response_model=CalculatePointsResponse)
def calculate_points_api(payload: CalculatePointsRequest) -> dict:
    try:
        return calculate_points(payload.stars, payload.feedback)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/helpers")
def create_helper(payload: CreateHelperRequest) -> dict:
    helper_id = store_module.next_helper_id
    helper = new_helper(helper_id, payload.name, payload.speciality)

    helpers_store[helper_id] = helper
    store_module.next_helper_id += 1

    return {
        "message": "Helper created successfully",
        "helper": {
            "id": helper["id"],
            "name": helper["name"],
            "speciality": helper["speciality"],
            "points": helper["points"],
            "tier": get_tier(helper["points"]),
            "reviews": helper["reviews"],
        },
    }


@app.get("/helpers")
def list_helpers() -> list:
    results = []
    for helper in helpers_store.values():
        results.append(
            {
                "id": helper["id"],
                "name": helper["name"],
                "speciality": helper["speciality"],
                "points": helper["points"],
                "tier": get_tier(helper["points"]),
                "reviews_count": len(helper["reviews"]),
            }
        )
    return results


@app.get("/helpers/{helper_id}", response_model=HelperResponse)
def get_helper(helper_id: int) -> dict:
    helper = helpers_store.get(helper_id)
    if not helper:
        raise HTTPException(status_code=404, detail="Helper not found")

    return {
        "id": helper["id"],
        "name": helper["name"],
        "speciality": helper["speciality"],
        "points": helper["points"],
        "tier": get_tier(helper["points"]),
        "reviews": helper["reviews"],
    }


@app.post("/helpers/{helper_id}/reviews", response_model=ApplyReviewResponse)
def submit_review(helper_id: int, payload: ReviewRequest) -> dict:
    helper = helpers_store.get(helper_id)
    if not helper:
        raise HTTPException(status_code=404, detail="Helper not found")

    try:
        return apply_review(
            helper=helper,
            stars=payload.stars,
            feedback=payload.feedback,
            seeker_name=payload.seeker_name,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/helpers/{helper_id}/summary", response_model=HelperSummaryResponse)
def helper_summary(helper_id: int) -> dict:
    helper = helpers_store.get(helper_id)
    if not helper:
        raise HTTPException(status_code=404, detail="Helper not found")

    return get_helper_summary(helper)


@app.get("/leaderboard", response_model=list[LeaderboardEntry])
def leaderboard() -> list:
    return get_leaderboard(list(helpers_store.values()))

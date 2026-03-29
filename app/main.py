from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.schemas import (
    ReviewRequest,
    CalculatePointsRequest,
    CreateHelperRequest,
)
from app.services import (
    calculate_points,
    get_tier,
    apply_review,
    get_helper_summary,
    get_leaderboard,
    new_helper,
)
from app.store import helpers_store, seed_helpers
import app.store as store_module

app = FastAPI(
    title="GuardAI Feedback Points API",
    description="REST API for helper points, reviews, summaries, and leaderboard",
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
def startup_event():
    if not helpers_store:
        seed_helpers()


@app.get("/")
def root():
    return {
        "message": "GuardAI Feedback Points API is running",
        "docs": "/docs",
    }


@app.post("/calculate-points")
def calculate_points_api(payload: CalculatePointsRequest):
    try:
        return calculate_points(payload.stars, payload.feedback)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/helpers")
def create_helper(payload: CreateHelperRequest):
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
def list_helpers():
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


@app.get("/helpers/{helper_id}")
def get_helper(helper_id: int):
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


@app.post("/helpers/{helper_id}/reviews")
def submit_review(helper_id: int, payload: ReviewRequest):
    helper = helpers_store.get(helper_id)
    if not helper:
        raise HTTPException(status_code=404, detail="Helper not found")

    try:
        result = apply_review(
            helper=helper,
            stars=payload.stars,
            feedback=payload.feedback,
            seeker_name=payload.seeker_name,
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/helpers/{helper_id}/summary")
def helper_summary(helper_id: int):
    helper = helpers_store.get(helper_id)
    if not helper:
        raise HTTPException(status_code=404, detail="Helper not found")

    return get_helper_summary(helper)


@app.get("/leaderboard")
def leaderboard():
    return get_leaderboard(list(helpers_store.values()))
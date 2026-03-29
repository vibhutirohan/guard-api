from typing import Dict, List

from pydantic import BaseModel, Field


class ReviewRequest(BaseModel):
    seeker_name: str = "Anonymous"
    stars: int = Field(..., ge=1, le=5)
    feedback: str = ""


class CalculatePointsRequest(BaseModel):
    stars: int = Field(..., ge=1, le=5)
    feedback: str = ""


class CreateHelperRequest(BaseModel):
    name: str
    speciality: str = "General"


class ReviewRecord(BaseModel):
    seeker: str
    stars: int
    feedback: str
    base: int
    bonus: int
    total: int
    before: int
    after: int
    time: str


class HelperResponse(BaseModel):
    id: int
    name: str
    speciality: str
    points: int
    tier: str
    reviews: List[ReviewRecord]


class CalculatePointsResponse(BaseModel):
    base: int
    bonus: int
    total: int


class ApplyReviewResponse(BaseModel):
    helper_id: int
    helper_name: str
    base: int
    bonus: int
    total: int
    points_before: int
    points_after: int
    tier_before: str
    tier_after: str
    tier_changed: bool
    review: ReviewRecord


class HelperSummaryResponse(BaseModel):
    helper_id: int
    name: str
    speciality: str
    points: int
    tier: str
    total_reviews: int
    average_rating: float
    breakdown: Dict[int, int]


class LeaderboardEntry(BaseModel):
    rank: int
    helper_id: int
    name: str
    speciality: str
    points: int
    tier: str
    total_reviews: int
    average_rating: float

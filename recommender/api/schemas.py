from pydantic import BaseModel, Field
from typing import Literal, List, Dict, Any
from uuid import uuid4

class RecommendRequest(BaseModel):
    user_id: str
    message: str
    session_id: str = Field(default_factory=lambda: str(uuid4()))

class FeedbackRequest(BaseModel):
    user_id: str
    item_id: str
    feedback_type: Literal["like", "dislike", "save"]

class RecommendationItem(BaseModel):
    id: str
    domain: str
    title: str
    description: str
    url: str
    thumbnail: str
    reason: str
    score: float
    metadata: Dict[str, Any]

class RecommendResponse(BaseModel):
    session_id: str
    recommendations: List[RecommendationItem]
    set_narrative: str
    intent: Dict[str, Any]

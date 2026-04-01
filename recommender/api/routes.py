import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from agents.graph import run_recommendation_graph
from api.schemas import FeedbackRequest, RecommendRequest, RecommendResponse
from memory import profile_store

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/api/recommend", response_model=RecommendResponse)
async def recommend(request: RecommendRequest):
    try:
        final_state = await run_recommendation_graph(
            user_id=request.user_id,
            session_id=request.session_id,
            message=request.message,
        )

        if final_state.get("error") and not final_state.get("final_recommendations"):
            raise HTTPException(status_code=500, detail=str(final_state.get("error")))

        return RecommendResponse(
            session_id=final_state["session_id"],
            recommendations=final_state.get("final_recommendations", []),
            set_narrative=final_state.get("set_narrative", "Sorry, I couldn't find anything for you."),
            intent=final_state.get("intent", {}),
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Unhandled /api/recommend failure: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc))

@router.post("/api/feedback")
async def feedback(request: FeedbackRequest):
    try:
        await profile_store.save_feedback(
            user_id=request.user_id,
            item_id=request.item_id,
            feedback_type=request.feedback_type,
        )
        return {"status": "ok"}
    except Exception as exc:
        logger.exception("/api/feedback failure: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to save feedback")

@router.get("/api/health")
async def health_check():
    return {"status": "ok", "version": "1.0.0"}

@router.get("/")
async def serve_index():
    return FileResponse("static/index.html")

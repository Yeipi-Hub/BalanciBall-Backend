from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, status
from google.cloud import firestore
from app.auth import get_current_user
from app.firebase_db import get_firestore_client
from app.models import ScoreCreate, ScoreResponse

router = APIRouter(prefix="/scores", tags=["Scores"])
COLLECTION_NAME = "scores"


@router.post("", response_model=ScoreResponse, status_code=status.HTTP_201_CREATED)
def create_score(
    payload: ScoreCreate,
    current_user: dict = Depends(get_current_user),
):
    try:
        db = get_firestore_client()
        now = datetime.now(timezone.utc)

        doc_data = {
            "user_id": current_user["user_id"],
            "player_name": current_user["username"],
            "score": payload.score,
            "level_reached": payload.level_reached,
            "duration_sec": round(payload.duration_sec, 2),
            "created_at": now,
        }

        doc_ref = db.collection(COLLECTION_NAME).document()
        doc_ref.set(doc_data)

        return ScoreResponse(id=doc_ref.id, **doc_data)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al guardar puntaje: {exc}",
        ) from exc


@router.get("", response_model=list[ScoreResponse])
def list_scores(
    limit: int = Query(default=10, ge=1, le=50),
    current_user: dict = Depends(get_current_user),
):
    try:
        db = get_firestore_client()
        docs = (
            db.collection(COLLECTION_NAME)
            .order_by("score", direction=firestore.Query.DESCENDING)
            .limit(limit)
            .stream()
        )

        results: list[ScoreResponse] = []
        for doc in docs:
            data = doc.to_dict() or {}
            results.append(
                ScoreResponse(
                    id=doc.id,
                    player_name=data.get("player_name", "Jugador"),
                    score=data.get("score", 0),
                    level_reached=data.get("level_reached", 1),
                    duration_sec=data.get("duration_sec", 0.0),
                    created_at=data.get("created_at", datetime.now(timezone.utc)),
                )
            )
        return results
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener ranking: {exc}",
        ) from exc
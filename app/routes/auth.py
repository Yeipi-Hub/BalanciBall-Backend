from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from app.auth import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)
from app.firebase_db import get_firestore_client
from app.models import TokenResponse, UserAuthRequest

router = APIRouter(prefix="/auth", tags=["Auth"])
USERS_COLLECTION = "users"


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserAuthRequest):
    db = get_firestore_client()
    username_clean = payload.username.strip()
    username_lower = username_clean.lower()

    # Verificar si el usuario ya existe
    existing = (
        db.collection(USERS_COLLECTION)
        .where("username_lower", "==", username_lower)
        .limit(1)
        .get()
    )
    if len(existing) > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ese nombre de usuario ya está registrado",
        )

    doc_ref = db.collection(USERS_COLLECTION).document()
    doc_ref.set(
        {
            "username": username_clean,
            "username_lower": username_lower,
            "password_hash": hash_password(payload.password),
            "created_at": datetime.now(timezone.utc),
        }
    )

    token = create_access_token(user_id=doc_ref.id, username=username_clean)
    return TokenResponse(access_token=token, username=username_clean)


@router.post("/login", response_model=TokenResponse)
def login(payload: UserAuthRequest):
    db = get_firestore_client()
    username_lower = payload.username.strip().lower()

    docs = (
        db.collection(USERS_COLLECTION)
        .where("username_lower", "==", username_lower)
        .limit(1)
        .get()
    )
    if len(docs) == 0:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
        )

    user_doc = docs[0]
    user_data = user_doc.to_dict() or {}

    if not verify_password(payload.password, user_data.get("password_hash", "")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
        )

    real_username = user_data.get("username", payload.username.strip())
    token = create_access_token(user_id=user_doc.id, username=real_username)
    return TokenResponse(access_token=token, username=real_username)


@router.get("/me")
def get_me(current_user: dict = Depends(get_current_user)):
    """Endpoint útil para verificar si el token guardado en Android sigue vigente."""
    return current_user
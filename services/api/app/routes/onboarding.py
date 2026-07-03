from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import UserPreferences, UserProfile
from ..schemas import PreferenceCreate, PreferenceOut, UserOut
from ..security import get_current_user

router = APIRouter(prefix="/onboarding", tags=["onboarding"])


@router.get("/me", response_model=UserOut)
def get_me(current_user: UserProfile = Depends(get_current_user)) -> UserProfile:
    return current_user


@router.post("/preferences", response_model=PreferenceOut)
def upsert_preferences(
    payload: PreferenceCreate,
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(get_current_user),
) -> UserPreferences:
    user_id = current_user.id

    prefs = db.query(UserPreferences).filter(UserPreferences.user_id == user_id).first()
    if not prefs:
        prefs = UserPreferences(user_id=user_id)
        db.add(prefs)

    for key, value in payload.model_dump().items():
        setattr(prefs, key, value)

    db.commit()
    db.refresh(prefs)
    return prefs

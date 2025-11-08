from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File 
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List

from src.core.db import get_db
from src.api.deps import get_current_active_user, get_profile_from_user
from src.models.user import User, Profile
from src.schemas.profile import ProfileCreate, ProfileResponse
from src.services.upload_service import UploadService 


router = APIRouter()

@router.post("/", response_model=ProfileResponse, status_code=status.HTTP_201_CREATED)
async def create_profile(
    profile_in: ProfileCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # TODO: Добавить проверку на максимальное кол-во профилей (напр. 5)
    db_profile = Profile(**profile_in.model_dump(), user_id=current_user.id)
    db.add(db_profile)
    await db.flush()
    await db.refresh(db_profile)
    return db_profile

@router.get("/", response_model=List[ProfileResponse])
async def get_my_profiles(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return current_user.profiles

@router.get("/{profile_id}", response_model=ProfileResponse)
async def get_profile_details(
    profile: Profile = Depends(get_profile_from_user)
):
    return profile

@router.patch("/{profile_id}", response_model=ProfileResponse)
async def update_profile(
    profile_in: ProfileCreate, 
    profile: Profile = Depends(get_profile_from_user) 
):
    profile_data = profile_in.model_dump(exclude_unset=True)
    
    profile_data.pop("avatar_url", None) 
    
    for key, value in profile_data.items():
        setattr(profile, key, value)
        
    # db.add(profile) - не нужно, так как сессия уже отслеживает 'profile'
    await profile.session.flush() # Используем сессию из объекта
    await profile.session.refresh(profile)
    return profile

@router.delete("/{profile_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_profile(
    profile: Profile = Depends(get_profile_from_user)
):
    # TODO: Добавить проверку, что это не последний профиль
    await profile.session.delete(profile)
    return None

@router.post("/{profile_id}/avatar", response_model=ProfileResponse)
async def upload_avatar(
    profile: Profile = Depends(get_profile_from_user),
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db) 
):
    upload_service = UploadService()
    try:
        file_data = await file.read()
        file_key = upload_service.upload_file(file, file_data, prefix="avatars")
        
        profile.avatar_url = file_key
        db.add(profile)
        await db.flush()
        await db.refresh(profile)
        
        return profile
    except Exception as e:
        print(f"Avatar upload failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not upload avatar"
        )

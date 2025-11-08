from pydantic import BaseModel
from typing import Optional

class ProfileBase(BaseModel):
    name: str
    avatar_url: Optional[str] = None

class ProfileCreate(ProfileBase):
    pass

class ProfileResponse(ProfileBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True
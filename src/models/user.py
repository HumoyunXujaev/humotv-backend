from sqlalchemy import Column, String, Boolean, ForeignKey, Integer
from sqlalchemy.orm import relationship
from .base import BaseModel
from sqlalchemy.orm.exc import DetachedInstanceError
# from src.models.history import WatchHistory 

class User(BaseModel):
    __tablename__ = "users"

    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    
    profiles = relationship("Profile", back_populates="user", cascade="all, delete-orphan", lazy="selectin")

    def __str__(self):
        return self.email
    
class Profile(BaseModel):
    __tablename__ = "profiles"
    
    name = Column(String, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    avatar_url = Column(String, nullable=True) 
    
    user = relationship("User", back_populates="profiles", lazy="selectin") 
    favorites = relationship("UserFavorite", back_populates="profile", cascade="all, delete-orphan", lazy="selectin")
    history = relationship("WatchHistory", back_populates="profile", cascade="all, delete-orphan", lazy="selectin")

    def __str__(self):
        try:
            if self.user:
                return f"{self.name} ({self.user.email})"
        except DetachedInstanceError:
            pass
        return self.name
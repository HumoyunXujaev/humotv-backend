from sqlalchemy import Column, Integer, ForeignKey, Float, DateTime, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .base import BaseModel

class WatchHistory(BaseModel):
    __tablename__ = "watch_history"
    
    id = Column(Integer, primary_key=True, index=True) 
    
    profile_id = Column(Integer, ForeignKey("profiles.id"), nullable=False, index=True)
    media_id = Column(Integer, ForeignKey("media.id"), nullable=False)
    episode_id = Column(Integer, ForeignKey("episodes.id"), nullable=True) # NULL для фильмов
    
    progress_seconds = Column(Float, nullable=False, default=0)
    last_watched = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    profile = relationship("Profile", back_populates="history")
    media = relationship("Media", back_populates="history_entries", lazy="joined")
    episode = relationship("Episode", back_populates="history_entries", lazy="joined")

    __table_args__ = (
        UniqueConstraint('profile_id', 'media_id', 'episode_id', name='_profile_media_episode_uc'),
    )


    def __str__(self):
        profile_name = self.profile.name if self.profile else "Unknown Profile"
        media_title = self.media.title if self.media else "Unknown Media"
        return f"History: {profile_name} watching {media_title}"
from sqlalchemy import Column, String, Integer, ForeignKey, Table, Text, PrimaryKeyConstraint
from sqlalchemy.orm import relationship
from .base import BaseModel

collection_media_association = Table(
    "collection_media_association",
    BaseModel.metadata,
    Column("collection_id", Integer, ForeignKey("collections.id"), primary_key=True),
    Column("media_id", Integer, ForeignKey("media.id"), primary_key=True),
)

class Collection(BaseModel):
    __tablename__ = "collections"
    
    name = Column(String, unique=True, nullable=False)
    description = Column(Text, nullable=True)
    
    media_items = relationship("Media", secondary=collection_media_association, lazy="selectin")

    def __str__(self):
        return self.name

class UserFavorite(BaseModel):
    __tablename__ = "user_favorites"
    
    profile_id = Column(Integer, ForeignKey("profiles.id"), primary_key=True)
    media_id = Column(Integer, ForeignKey("media.id"), primary_key=True)
    
    profile = relationship("Profile", back_populates="favorites")
    media = relationship("Media", lazy="selectin")

    __table_args__ = (
        PrimaryKeyConstraint('profile_id', 'media_id'),
    )

    id = None
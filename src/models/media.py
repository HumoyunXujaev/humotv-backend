from sqlalchemy import Column, String, Text, Integer, ForeignKey, Table, Float, Enum
from sqlalchemy.orm import relationship
from .base import BaseModel
import enum
from sqlalchemy.dialects.postgresql import TSVECTOR 

class MediaType(str, enum.Enum):
    MOVIE = "movie"
    SERIES = "series"

media_genre_association = Table(
    "media_genre_association",
    BaseModel.metadata,
    Column("media_id", Integer, ForeignKey("media.id"), primary_key=True),
    Column("genre_id", Integer, ForeignKey("genres.id"), primary_key=True),
)

class Genre(BaseModel):
    __tablename__ = "genres"
    name = Column(String, unique=True, index=True, nullable=False)
    media_items = relationship("Media", secondary=media_genre_association, back_populates="genres")

    def __str__(self):
        return self.name

class VideoFile(BaseModel):
    __tablename__ = "video_files"
    file_path = Column(String, unique=True, nullable=False)
    file_size = Column(Integer, nullable=True)
    duration = Column(Float, nullable=True)
    resolution = Column(String, nullable=True)
    episode = relationship("Episode", back_populates="video_file", uselist=False)
    movie = relationship("Movie", back_populates="video_file", uselist=False)

    def __str__(self):
        return self.file_path

class Media(BaseModel):
    __tablename__ = "media"
    
    title = Column(String, index=True, nullable=False)
    description = Column(Text, nullable=True)
    release_year = Column(Integer, nullable=True)
    poster_url = Column(String, nullable=True)
    media_type = Column(Enum(MediaType), nullable=False)
    
    ts_vector = Column(TSVECTOR, nullable=True, index=True)

    genres = relationship("Genre", secondary=media_genre_association, back_populates="media_items", lazy="selectin")
    history_entries = relationship("WatchHistory", back_populates="media", cascade="all, delete-orphan")
    
    __mapper_args__ = {
        "polymorphic_identity": "media",
        "polymorphic_on": media_type,
    }

    def __str__(self):
        return self.title 

class Movie(Media):
    __tablename__ = "movies"
    id = Column(Integer, ForeignKey("media.id"), primary_key=True)
    video_file_id = Column(Integer, ForeignKey("video_files.id"), unique=True)
    video_file = relationship("VideoFile", back_populates="movie", lazy="selectin", uselist=False)
    __mapper_args__ = { "polymorphic_identity": MediaType.MOVIE }

    def __str__(self):
        return f"{self.title} (Movie)" 

class Series(Media):
    __tablename__ = "series"
    id = Column(Integer, ForeignKey("media.id"), primary_key=True)
    episodes = relationship("Episode", back_populates="series", cascade="all, delete-orphan", lazy="selectin", order_by="Episode.season_number, Episode.episode_number")
    __mapper_args__ = { "polymorphic_identity": MediaType.SERIES }

    def __str__(self):
        return f"{self.title} (Series)" 

class Episode(BaseModel):
    __tablename__ = "episodes"
    
    title = Column(String, nullable=False)
    episode_number = Column(Integer, nullable=False)
    season_number = Column(Integer, nullable=False, default=1)
    description = Column(Text, nullable=True)
    
    series_id = Column(Integer, ForeignKey("series.id"), nullable=False)
    video_file_id = Column(Integer, ForeignKey("video_files.id"), unique=True, nullable=False)
    
    series = relationship("Series", back_populates="episodes")
    video_file = relationship("VideoFile", back_populates="episode", lazy="selectin", uselist=False)
    history_entries = relationship("WatchHistory", back_populates="episode", cascade="all, delete-orphan")


    def __str__(self):
        return f"S{self.season_number}E{self.episode_number} - {self.title}"
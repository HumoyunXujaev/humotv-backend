from pydantic import BaseModel
from typing import Optional, List
from src.models.media import MediaType

class GenreResponse(BaseModel):
    id: int
    name: str
    class Config:
        from_attributes = True

class VideoFileResponse(BaseModel):
    id: int
    file_path: str
    duration: Optional[float] = None
    resolution: Optional[str] = None
    class Config:
        from_attributes = True

class EpisodeResponse(BaseModel):
    id: int
    title: str
    episode_number: int
    season_number: int
    video_file: VideoFileResponse
    class Config:
        from_attributes = True

class MovieResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    release_year: Optional[int] = None
    poster_url: Optional[str] = None
    media_type: MediaType
    genres: List[GenreResponse] = []
    video_file: VideoFileResponse
    
    class Config:
        from_attributes = True

class SeriesResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    release_year: Optional[int] = None
    poster_url: Optional[str] = None
    media_type: MediaType
    genres: List[GenreResponse] = []
    episodes: List[EpisodeResponse] = []
    
    class Config:
        from_attributes = True

class MediaResponse(BaseModel):
    id: int
    title: str
    poster_url: Optional[str] = None
    media_type: MediaType
    
    class Config:
        from_attributes = True
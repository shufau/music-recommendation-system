# 5-22
from typing import List, Optional
from sqlmodel import Field, Relationship, SQLModel


class Artist(SQLModel, table=True):
    __tablename__ = "artists"
    artist_id: str = Field(primary_key=True)
    artist_name: str
    artist_hotness: float
    songs: List["Song"] = Relationship(back_populates="artist")


class Song(SQLModel, table=True):
    __tablename__ = "songs"
    song_id: str = Field(primary_key=True)
    song_title: str = Field(index=True)
    artist_id: str = Field(foreign_key="artists.artist_id")
    song_hotness: Optional[float] = Field(default=None)
    year: Optional[int] = Field(default=None)

    artist: Optional["Artist"] = Relationship(back_populates="songs")
    audio_features: Optional["AudioFeatures"] = Relationship(
        back_populates="song", sa_relationship_kwargs={"uselist": False}
    )


class AudioFeatures(SQLModel, table=True):
    __tablename__ = "audio_features"
    song_id: str = Field(foreign_key="songs.song_id", primary_key=True)
    danceability: float
    energy: float
    key: int
    loudness: float
    tempo: float

    song: Optional["Song"] = Relationship(back_populates="audio_features")


class UserSongPlay(SQLModel, table=True):
    __tablename__ = "user_song_plays"
    user_id: str = Field(primary_key=True)
    song_id: str = Field(primary_key=True)
    play_count: int
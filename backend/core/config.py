from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    MONGO_URI: str
    MONGO_DB: str
    REDIS_URL: str
    FFMPEG_LOCATION: str
    CLOUDINARY_NAME: str
    CLOUDINARY_KEY: str
    CLOUDINARY_SECRET: str

    model_config = SettingsConfigDict(
        env_file= ".env",
        extra= "ignore"
    )
        


settings = Settings()
from datetime import datetime, timezone
from pydantic import BaseModel, Field, field_validator

def utc_now():
    return datetime.now(timezone.utc)

class DownloadJob(BaseModel):
    id: str
    url: str
    format_id: str
    media_type: str

    status: str = "pending"
    progress: int = 0
    output_base: str | None = None
    file_path: str | None = None
    file_url: str | None = None
    error: str | None = None

    retry_count: int = 0
    max_retries: int = 3

    worker_id: str | None = None
    started_at: datetime | None = None

    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)

    @field_validator("started_at", "created_at", "updated_at")
    @classmethod
    def to_utc(cls, value):
        if value is None:
            return None

        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)

        return value.astimezone(timezone.utc)
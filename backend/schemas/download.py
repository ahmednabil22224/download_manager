from pydantic import BaseModel, Field
from typing import Literal 

class DownloadRequest(BaseModel):
    url: str
    format_id: str
    media_type: Literal["video", "audio"]


class DownloadJob(BaseModel):
    id: str
    url: str
    format_id: str
    media_type: Literal["video", "audio"]
  
    status: Literal[
        "pending",
        "downloading",
        "completed",
        "failed",
    ] = "pending"

    progress: int = Field(default=0, ge=0, le=100)
    error: str | None = None
    file_path: str | None = None
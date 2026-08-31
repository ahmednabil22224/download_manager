import cloudinary
import cloudinary.uploader
from pathlib import Path
from services.storage import StorageService
from core.config import settings


class CloudinaryStorage(StorageService):

    def __init__(self):
        cloudinary.config(
            cloud_name=settings.CLOUDINARY_NAME,
            api_key=settings.CLOUDINARY_KEY,
            api_secret=settings.CLOUDINARY_SECRET,
        )

    def upload(self, file_path: Path) -> str:
        result = cloudinary.uploader.upload(
            str(file_path),
            resource_type="video",
            # public_id=f"downloads/{job.id}",
            # overwrite=True
        )

        return result["secure_url"]
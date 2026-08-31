from fastapi import APIRouter, HTTPException
# from fastapi.responses import FileResponse
from services.download_manager import download_manager
from services.downloader import downloader_service
from schemas.download import DownloadRequest
# from pathlib import Path
import yt_dlp

router = APIRouter()

@router.post("/downloads")
def create_download(request: DownloadRequest):
    job = download_manager.create_job(
        request.url,
        request.format_id,
        request.media_type
    )

    return job


@router.get("/downloads/{job_id}")
def get_download(job_id: str):

    job = download_manager.get_job(job_id)

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Download job not found"
        )

    return job


# @router.get("/downloads/{job_id}/file")
# def download_file(job_id: str):
#     job = download_manager.get_job(job_id)

#     if not job:
#         raise HTTPException(
#             status_code=404,
#             detail="Download job not found",
#         )

#     if job.status != "completed":
#         raise HTTPException(
#             status_code=409,
#             detail="Download is not completed",
#         )

#     if not job.file_path:
#         raise HTTPException(
#             status_code=404,
#             detail="Downloaded file not found",
#         )

#     file_path = Path(job.file_path)

#     if not file_path.exists():
#         raise HTTPException(
#             status_code=404,
#             detail="Downloaded file not found on disk",
#         )
 
#     return FileResponse(
#         path=file_path,
#         filename=file_path.name,
#         media_type="applicaion/octet-stream"
#     )


@router.get("/formats")
def get_formats(url: str):
    try:
        return downloader_service.get_formats(url)

    except yt_dlp.utils.DownloadError as e:
        raise HTTPException(
            status_code=400,
            detail="Invalid or unsupported URL"
        )
    
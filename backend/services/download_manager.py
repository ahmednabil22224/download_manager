import uuid
from models.download import DownloadJob
from repositories.download_job import DownloadJobRepository
from services.download_queue import download_queue

class DownloadManager:

    def __init__(self):
        self.repository = DownloadJobRepository()

    def create_job(self, url: str, format_id: str, media_type: str) -> DownloadJob:
        job = DownloadJob(
            id=str(uuid.uuid4()),
            url=url,
            format_id=format_id,
            media_type=media_type,
            status="queued"
        )

        self.repository.create(job)

        download_queue.enqueue(job.id)

        return job

    
    def get_job(self, job_id: str) -> DownloadJob | None: 
        return self.repository.get_by_id(job_id)


download_manager = DownloadManager()

        
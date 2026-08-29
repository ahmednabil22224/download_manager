from datetime import datetime, timezone
from core.db import download_jobs_collection
from models.download import DownloadJob
from pymongo import ReturnDocument

def utc_now():
    return datetime.now(timezone.utc)

class DownloadJobRepository:

    def create(self, job: DownloadJob):
        document = job.model_dump(mode="json")

        download_jobs_collection.insert_one(document)
  
        return job


    def get_by_id(self, job_id: str):
        document = download_jobs_collection.find_one(
            {"id": job_id}
        )

        if not document: 
            return None

        document.pop("_id", None)

        return DownloadJob(**document)


    def update_status(self, job_id: str, status: str, error: str | None = None):
        update = { "status": status, "updated_at": datetime.now(timezone.utc) }

        if error is not None:
            update["error"] = error

        result = download_jobs_collection.update_one(
            {"id": job_id},
            {"$set": update},
        )

        return result.modified_count > 0


    def claim(self, job_id: str, worker_id: str):
        document = download_jobs_collection.find_one_and_update(
            {
                "id": job_id,
                "status": "queued",
            },
            {
                "$set": {
                    "status": "downloading",
                    "worker_id": worker_id,
                    "started_at": utc_now(),
                    "updated_at": utc_now(),
                }
            },
            return_document=ReturnDocument.AFTER,
        )

        if not document: 
            return None

        return DownloadJob(**document)


    def requeue(self, job_id: str, cutoff: datetime):
        result =  download_jobs_collection.update_one(
            {
                "id": job_id,
                "status": "downloading",
                "updated_at": {"$lt": cutoff},
            },
            {
                "$set": {
                    "status": "queued",
                    "worker_id": None,
                    "started_at": None,
                    "updated_at": datetime.now(timezone.utc),
                }
            },
        )

        return result.modified_count == 1


    def retry_job(self, job_id: str):
        now = datetime.now(timezone.utc)

        result = download_jobs_collection.update_one(
            {
                "id": job_id,
                "status": "failed",
                "$expr": {
                    "$lt": ["$retry_count", "$max_retries"]
                },
            },
            {
                "$set": {
                    "status": "queued",
                    "worker_id": None,
                    "started_at": None,
                    "updated_at": now,
                },
                "$inc": {
                    "retry_count": 1,
                },
            },
        )

        return result.modified_count == 1


    def heartbeat(self, job_id: str, worker_id: str) -> bool:
        result = download_jobs_collection.update_one(
            {
                "id": job_id,
                "status": "downloading",
                "worker_id": worker_id,
            },
            {
                "$set": {
                    "updated_at": datetime.now(timezone.utc),
                }
            },
        )

        return result.modified_count > 0


    def update_progress(self, job_id: str, progress: int):
        download_jobs_collection.update_one(
            {"id": job_id},
            {
                "$set": {
                    "progress": progress,
                }
            },
        )


    def mark_completed(self, job_id: str, file_path: str):
        result = download_jobs_collection.update_one(
            {"id": job_id},
            {
                "$set": {
                    "status": "completed",
                    "progress": 100,
                    "file_path": file_path,
                    "updated_at": datetime.now(timezone.utc),
                }
            },
        )

        return result.modified_count == 1


    def update_output_base(self, job_id: str, output_base: str):
        return download_jobs_collection.update_one(
            {"id": job_id},
            {
                "$set": {
                    "output_base": output_base,
                    "updated_at": utc_now(),
                }
            },
        )

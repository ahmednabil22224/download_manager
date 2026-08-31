import redis
from core.redis import redis_client
from services.download_queue import DownloadQueue
from repositories.download_job import DownloadJobRepository
from services.downloader import downloader_service
from models.download import DownloadJob
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from services.cloudinary_storage import CloudinaryStorage
from pathlib import Path
import threading


HEARTBEAT_TIMEOUT_SECONDS = 30
MAX_CONCURRENT_DOWNLOADS = 3

class DownloadWorker:

    def __init__(self, consumer_name: str):
        self.consumer_name = consumer_name
        self.repository = DownloadJobRepository()
        self.queue = DownloadQueue()
        self.downloader = downloader_service
        self.executor = ThreadPoolExecutor(max_workers=MAX_CONCURRENT_DOWNLOADS)
        self.download_slots = threading.Semaphore(MAX_CONCURRENT_DOWNLOADS)
        self.storage = CloudinaryStorage()


    def run(self):
        while True:
            try:
                # Recovery
                self.recover_pending()

                # New messages
                messages = redis_client.xreadgroup(
                    groupname=self.queue.GROUP_NAME,
                    consumername=self.consumer_name,
                    streams={self.queue.STREAM_NAME: ">"},
                    count=1,
                    block=5000,
                )

            except redis.exceptions.TimeoutError:
                continue


            if not messages:
                continue

            for stream_name, entries in messages:

                for message_id, data in entries:

                    self.handle_message(message_id, data)


    def _run_job(self, message_id: str, job_id: str):
        try:
            self.process_job(job_id)

            self.ack(message_id)

        except Exception:
            import traceback
            traceback.print_exc()

        finally:
            self.download_slots.release()

    # =========================================================
    def handle_message(self, message_id: str, data: dict):
        job_id = data.get("job_id")
        
        if not job_id:
            self.ack(message_id)
            return

        self.download_slots.acquire()

        self.executor.submit(self._run_job, message_id, job_id)

    # =========================================================
    def process_job(self, job_id: str):
        job = self.repository.claim(job_id, self.consumer_name)

        if not job:
            return

        stop_event = threading.Event()

        heartbeat_thread = threading.Thread(
            target=self.heartbeat_loop,
            args=(job_id, stop_event),
            daemon=True
        )

        heartbeat_thread.start()

        try:
            file_path = Path(self.downloader.download(job))

            file_url = self.storage.upload(file_path)
           
            self.repository.mark_completed(job_id, file_url)

            file_path.unlink(missing_ok=True)

        except Exception as exc:
            self.repository.update_status(job_id, "failed", str(exc))

            if job.retry_count >= job.max_retries:
                output_base = self.downloader.get_download_path(job_id)

                if output_base:
                    self.downloader.cleanup_download(output_base)

            raise

        finally:
            stop_event.set()
            heartbeat_thread.join()

    # =========================================================
    def handle_recovered_job(self, message_id: str, data: dict):
        job_id = data.get("job_id")

        if not job_id:
            self.ack(message_id)
            return

        job = self.repository.get_by_id(job_id)

        if not job:
            self.ack(message_id)
            return

        status = job.status

        if status == "completed":
            self.ack(message_id)
            return

        if status == "queued":
            self.download_slots.acquire()
            self.executor.submit(self._run_recovered_job, message_id, job_id)
            return

        if status == "downloading":
            self.handle_downloading_recovery(message_id, job)
            return

        if status == "failed":
            self.handle_failed_recovery(message_id, job)
            return

        self.ack(message_id)

    # =========================================================
    def heartbeat_loop(
        self,
        job_id: str,
        stop_event: threading.Event,
    ):
        while not stop_event.wait(10):
            success = self.repository.heartbeat(job_id, self.consumer_name)

            if not success:
                break
    
    # =========================================================
    def ack(self, message_id: str):
        redis_client.xack(
            self.queue.STREAM_NAME,
            self.queue.GROUP_NAME,
            message_id
        )

    # =========================================================
    def handle_downloading_recovery(self, message_id: str, job: DownloadJob):
        
        cutoff = datetime.now(timezone.utc) - timedelta(seconds=HEARTBEAT_TIMEOUT_SECONDS) 

        success = self.repository.requeue(job.id, cutoff)

        if not success:
            return

        self.queue.enqueue(job.id)

        self.ack(message_id)

    # =========================================================
    def handle_failed_recovery(self, message_id: str, job: DownloadJob):
        retry_count = job.retry_count
        max_retries = job.max_retries

        if retry_count >= max_retries:
            self.ack(message_id)
            return

        success = self.repository.retry_job(job.id)

        if not success:
            return

        self.queue.enqueue(job.id)

        self.ack(message_id)

    # =========================================================
    def recover_pending(self):
        start_id = "0-0"

        while True:
            next_start_id, messages, deleted_ids = self.queue.autoclaim(
                self.consumer_name,
                start_id,
            )

            for message_id, data in messages:
                self.handle_recovered_job(message_id, data)

            if next_start_id == "0-0":
                break

            start_id = next_start_id
            

if __name__ == "__main__":
    queue = DownloadQueue()
    queue.create_group()

    worker = DownloadWorker("worker-1")
    worker.run()
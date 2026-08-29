from core.redis import redis_client
import redis


class DownloadQueue:

    STREAM_NAME = "download_jobs"
    GROUP_NAME = "download_workers"

    def enqueue(self, job_id: str):

        message_id = redis_client.xadd(
            self.STREAM_NAME,
            {
                "job_id": job_id,
            },
        )
 
        return message_id

    # ==============================================
    def create_group(self):
        try:
            redis_client.xgroup_create(
                self.STREAM_NAME,
                self.GROUP_NAME,
                id="0",
                mkstream=True,
            )

        except redis.exceptions.ResponseError as e:
            if "BUSYGROUP" in str(e):
                print("[REDIS] Consumer group already exists")
            else:
                raise

    # ==============================================
    def recover(
        self,
        consumer_name: str,
        min_idle_ms: int = 10_000,
    ):
        return redis_client.xautoclaim(
            name=self.STREAM_NAME,
            groupname=self.GROUP_NAME,
            consumername=consumer_name,
            min_idle_time=min_idle_ms,
            start_id="0-0",
            count=10,
        )

    # ==============================================
    def autoclaim(self, consumer_name: str, start_id: str):
        return redis_client.xautoclaim(
            name=self.STREAM_NAME,
            groupname=self.GROUP_NAME,
            consumername=consumer_name,
            min_idle_time=30_000,
            start_id=start_id,
            count=10,
        )


download_queue = DownloadQueue()
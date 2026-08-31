from fastapi import FastAPI
from core.db import client
from core.redis import redis_client
from fastapi.middleware.cors import CORSMiddleware
from routes.download import router as download_router
from services.download_queue import download_queue
 
app = FastAPI(
    title="Video Downloader API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173",],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
) 
 
# result = redis_client.xautoclaim(
#     name=download_queue.STREAM_NAME,
#     groupname=download_queue.GROUP_NAME,
#     consumername="worker-2",
#     min_idle_time=5_000,
#     start_id="0-0",
#     count=10,
# )   

# next_id, messages, deleted_ids = result

# for message_id, data in messages: 
#     print(f"[WORKER 2] Recovered: {message_id}")
#     print(f"[WORKER 2] Data: {data}") 
 
# print(   
#     redis_client.xpending(
#         "download_jobs", 
#         "download_workers", 
#     )  
# )  
# redis_client.flushall()
app.include_router(download_router)   

@app.get("/health")
def health_check():
    client.admin.command("ping")

    redis_client.ping()

    return {
        "status": "ok",
        "mongodb": "connected",
        "redis": "connected",
    }
 
# {
#   "url": "https://www.youtube.com/shorts/uybEe2vcqAY",
#   "format_id": "269"
# }


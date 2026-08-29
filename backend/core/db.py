from pymongo import MongoClient

from core.config import settings


client = MongoClient(settings.MONGO_URI)

db = client[settings.MONGO_DB]

download_jobs_collection = db["download_jobs"] 

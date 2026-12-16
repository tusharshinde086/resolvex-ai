"""Lazy MongoDB Atlas connection for non-relational conversation records."""
import os
from functools import lru_cache
from pymongo import MongoClient

@lru_cache(maxsize=1)
def get_mongo_database():
    uri = os.getenv("MONGODB_URI", "").strip()
    if not uri:
        raise RuntimeError("MONGODB_URI is not configured. Add it to backend/.env")
    client = MongoClient(uri, serverSelectionTimeoutMS=5000)
    client.admin.command("ping")
    return client[os.getenv("MONGODB_DATABASE", "resolvex_ai")]

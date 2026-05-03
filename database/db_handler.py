# database/db_handler.py
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from datetime import date
from config import MONGO_URI, DB_NAME


def get_database():
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
        client.admin.command("ping")
        return client[DB_NAME]
    except (ConnectionFailure, ServerSelectionTimeoutError):
        return None


def save_log(db, user_name, entries, totals):
    """Save today's full food log as one document."""
    doc = {
        "user":     user_name,
        "date":     str(date.today()),
        "entries":  entries,
        "calories": totals["calories"],
        "protein":  totals["protein"],
        "carbs":    totals["carbs"],
        "fat":      totals["fat"],
    }
    try:
        db["food_logs"].insert_one(doc)
        return True
    except Exception:
        return False


def get_history(db, user_name):
    """Return last 10 logs for this user, newest first."""
    try:
        cursor = db["food_logs"].find(
            {"user": user_name},
            {"_id": 0}
        ).sort("date", -1).limit(10)
        return list(cursor)
    except Exception:
        return []

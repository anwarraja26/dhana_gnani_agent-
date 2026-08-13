from fastapi import FastAPI, HTTPException
from pymongo import MongoClient
from dotenv import load_dotenv
import os
from datetime import datetime

load_dotenv()

app = FastAPI(title="Collections Voice Agent API")

# MongoDB connection
MONGO_URI = os.getenv("MONGO_URI")
DATABASE_NAME = os.getenv("DATABASE_NAME", "collections_db")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "call_outcomes")

client = MongoClient(MONGO_URI)
db = client[DATABASE_NAME]
collection = db[COLLECTION_NAME]


VALID_DISPOSITIONS = {
    "PROMISE_TO_PAY",
    "PAYMENT_DELAY",
    "FINANCIAL_DIFFICULTY",
    "ALREADY_PAID",
    "CALLBACK_REQUESTED",
    "BUSY",
    "PAYMENT_REFUSED",
    "WRONG_NUMBER",
    "DND_REQUEST",
    "ACCOUNT_DISPUTE",
    "DISPUTE",
    "SENSITIVE_CASE",
    "HUMAN_ESCALATION",
    "NO_RESPONSE",
    "THIRD_PARTY_ANSWER"
}


@app.get("/")
def home():
    return {
        "message": "Collections Voice Agent API is running"
    }


@app.post("/api/call-outcome")
def create_call_outcome(data: dict):

    disposition = data.get("disposition")

    if not disposition:
        raise HTTPException(
            status_code=400,
            detail="DISPOSITION is required"
        )

    if disposition not in VALID_DISPOSITIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid DISPOSITION: {disposition}"
        )

    data["created_at"] = datetime.utcnow()

    result = collection.insert_one(data)

    return {
        "success": True,
        "message": "Call outcome stored successfully",
        "document_id": str(result.inserted_id),
        "disposition": disposition
    }
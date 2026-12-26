
import sys
import sqlite3
import subprocess
from contextlib import closing
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
IMAGES = DATA_DIR / "images"

sys.path.insert(0, str(BASE_DIR / "src"))

from hybrid import HybridRecommender

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from content import similar_items
from popularity import load_purchases, popular_items, info

# Kaggle executable inside backend virtual environment
KAGGLE = Path(sys.executable).parent / "kaggle.exe"

BASE_URL = "http://127.0.0.1:8000"

# Create data directory if missing
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Load datasets
purchases = pd.concat(
    [
        load_purchases(str(DATA_DIR / f"{name}.csv"))
        for name in ("train", "valid", "test")
    ],
    ignore_index=True
)

# Initialize recommendation model
recommender = HybridRecommender(purchases, alpha=0.4)


# Database connection
def db():
    return sqlite3.connect(str(DATA_DIR / "app.db"))


# Create interactions table
with closing(db()) as con, con:
    con.execute("""
        CREATE TABLE IF NOT EXISTS interactions (
            id INTEGER PRIMARY KEY,
            user_id TEXT,
            article_id TEXT,
            action TEXT,
            created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)


# FastAPI application
app = FastAPI(title="E-Commerce Recommendation Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"]
)


# Request model
class Interaction(BaseModel):
    user_id: str
    article_id: str
    action: str = "view"


# Add image URLs to products
def add_images(items):
    for item in items:
        item["image_url"] = (
            f"{BASE_URL}/images/{item['article_id']}"
        )
    return items


# Root endpoint
@app.get("/")
def home():
    return {
        "message": "E-Commerce Recommendation API is running",
        "status": "success",
        "docs": "/docs"
    }


# Customers endpoint
@app.get("/customers")
def customers():
    return list(recommender.customers[:5])


# Popular products
@app.get("/popular")
def popular(k: int = Query(10, ge=1, le=50)):
    return add_images(popular_items(purchases, k))


# Similar products
@app.get("/similar/{item_id}")
def similar(item_id: str, k: int = Query(10, ge=1, le=50)):

    if item_id not in info.index:
        raise HTTPException(404, "Unknown product")

    return add_images(similar_items(item_id, k))


# Personalized recommendations
@app.get("/recommendations/{user_id}")
def recommendations(
    user_id: str,
    k: int = Query(10, ge=1, le=50)
):

    if user_id not in recommender.customers:

        with closing(db()) as con:
            last = con.execute(
                """
                SELECT article_id
                FROM interactions
                WHERE user_id = ?
                ORDER BY id DESC
                LIMIT 1
                """,
                (user_id,)
            ).fetchone()

        if last:
            return add_images(similar_items(last[0], k))

    return add_images(recommender.recommend(user_id, k))


# Save customer interactions
@app.post("/interactions")
def add_interaction(i: Interaction):

    if i.article_id not in info.index:
        raise HTTPException(404, "Unknown product")

    with closing(db()) as con, con:
        con.execute(
            """
            INSERT INTO interactions
            (user_id, article_id, action)
            VALUES (?, ?, ?)
            """,
            (i.user_id, i.article_id, i.action)
        )

    return {"status": "saved"}


# Product image endpoint
@app.get("/images/{article_id}")
def image(article_id: str):

    if article_id not in info.index:
        raise HTTPException(404, "Unknown product")

    filename = f"{article_id}.jpg"

    # Possible image locations
    image_paths = [
        IMAGES / "images" / article_id[:3] / filename,
        IMAGES / article_id[:3] / filename,
        IMAGES / filename
    ]

    # Check whether image already exists
    for path in image_paths:
        if path.is_file():
            return FileResponse(path)

    # Download image from Kaggle if missing
    if not KAGGLE.is_file():
        raise HTTPException(
            500,
            "Kaggle executable not found in backend virtual environment"
        )

    IMAGES.mkdir(parents=True, exist_ok=True)

    try:
        result = subprocess.run(
            [
                str(KAGGLE),
                "competitions",
                "download",
                "-c",
                "h-and-m-personalized-fashion-recommendations",
                "-f",
                f"images/{article_id[:3]}/{filename}",
                "-p",
                str(IMAGES)
            ],
            capture_output=True,
            text=True,
            timeout=120
        )

        if result.returncode != 0:
            raise HTTPException(
                500,
                f"Kaggle image download failed: {result.stderr[-500:]}"
            )

    except subprocess.TimeoutExpired:
        raise HTTPException(504, "Image download timed out")

    # Check image again after download
    for path in image_paths:
        if path.is_file():
            return FileResponse(path)

    raise HTTPException(
        404,
        f"Image file not found after download: {article_id}"
    )

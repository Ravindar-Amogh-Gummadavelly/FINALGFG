"""InsightFlow AI — FastAPI application entry point."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
import logging

from dotenv import load_dotenv

load_dotenv()

from config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="InsightFlow AI",
    description="Conversational Business Intelligence Platform",
    version="1.0.0",
    docs_url="/docs",
    openapi_url="/openapi.json",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import and register routers
from app.api import query, upload, chat, suggestions, export, health, feedback, analytics, datasets

app.include_router(query.router)
app.include_router(upload.router)
app.include_router(chat.router)
app.include_router(suggestions.router)
app.include_router(export.router)
app.include_router(health.router)
app.include_router(feedback.router)
app.include_router(analytics.router)
app.include_router(datasets.router)


@app.on_event("startup")
async def startup_event():
    """Initialize database and seed sample data on startup."""
    logger.info("InsightFlow AI backend starting up...")
    logger.info(f"Database path: {settings.DATABASE_PATH}")
    logger.info(f"Gemini configured: {bool(settings.GOOGLE_API_KEY)}")

    # Seed sample data if database is empty
    from app.services import database_service
    tables = database_service.get_table_names()
    if not tables:
        logger.info("No tables found — seeding Nykaa sample dataset...")
        _seed_sample_data()
    else:
        logger.info(f"Existing tables: {tables}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    from app.services import database_service
    database_service.close_connection()
    logger.info("InsightFlow AI backend shut down.")


def _seed_sample_data():
    """Seed the marketing_campaigns sample dataset."""
    import pandas as pd
    import random
    from datetime import datetime, timedelta

    random.seed(42)

    campaign_types = ["Social Media", "Paid Ads", "Influencer", "Email"]
    target_audiences = ["College Students", "Tier 2 City Customers", "Working Women", "Premium Segment"]
    channels = ["WhatsApp", "YouTube", "Instagram", "Facebook", "Email", "Google Ads"]
    languages = ["Hindi", "English", "Regional"]
    customer_segments = ["College Students", "Working Women", "Homemakers", "Premium Buyers"]

    rows = []
    start_date = datetime(2024, 1, 1)

    for i in range(1, 201):
        camp_type = random.choice(campaign_types)
        channel = random.choice(channels)
        audience = random.choice(target_audiences)

        impressions = random.randint(10000, 500000)
        clicks = random.randint(int(impressions * 0.01), int(impressions * 0.15))
        leads = random.randint(int(clicks * 0.05), int(clicks * 0.3))
        conversions = random.randint(int(leads * 0.1), int(leads * 0.5))
        revenue = round(random.uniform(10000, 500000), 2)
        acq_cost = round(random.uniform(1000, 50000), 2)
        roi = round((revenue - acq_cost) / acq_cost * 100, 2) if acq_cost > 0 else 0
        engagement = round(random.uniform(1.0, 10.0), 2)
        duration = random.randint(7, 90)
        date = start_date + timedelta(days=random.randint(0, 364))

        rows.append({
            "Campaign_ID": f"CAMP-{i:04d}",
            "Campaign_Type": camp_type,
            "Target_Audience": audience,
            "Duration": duration,
            "Channel_Used": channel,
            "Impressions": impressions,
            "Clicks": clicks,
            "Leads": leads,
            "Conversions": conversions,
            "Revenue": revenue,
            "Acquisition_Cost": acq_cost,
            "ROI": roi,
            "Language": random.choice(languages),
            "Engagement_Score": engagement,
            "Customer_Segment": random.choice(customer_segments),
            "Date": date.strftime("%Y-%m-%d"),
        })

    df = pd.DataFrame(rows)

    from app.services import database_service
    database_service.create_table_from_df(df, "marketing_campaigns")
    logger.info(f"Seeded marketing_campaigns with {len(df)} rows")


@app.get("/")
async def root():
    return {
        "name": "InsightFlow AI",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.ENVIRONMENT == "development",
    )

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import logging
from contextlib import asynccontextmanager

# Import ML models and services
from models.prophet_model import ProphetForecaster
from models.ai_insights import AIInsightGenerator
from models.rankings import RankingAnalyzer
from services.data_processor import DataProcessor
from services.external_apis import ExternalDataService
from services.correlation import CorrelationAnalyzer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Define data models
class TrendRequest(BaseModel):
    category: Optional[str] = None
    startDate: Optional[str] = None
    endDate: Optional[str] = None
    periods: Optional[int] = 30

class InsightRequest(BaseModel):
    category: str
    insightType: str = "trend_analysis"
    confidence: Optional[float] = 0.7
    limit: Optional[int] = 20

class RankingRequest(BaseModel):
    category: str
    rankingType: str = "growth"
    period: str = "monthly"
    limit: Optional[int] = 5

class PredictionRequest(BaseModel):
    category: str
    periods: int = 30
    confidenceLevel: float = 0.95

class CorrelationRequest(BaseModel):
    category: str
    subcategory: str
    timeRange: Optional[str] = "6months"

# Global variables for models and services
forecaster = None
insight_generator = None
ranking_analyzer = None
data_processor = None
external_service = None
correlation_analyzer = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize services on startup
    logger.info("Initializing CPI Trends ML Service...")

    global forecaster, insight_generator, ranking_analyzer, data_processor, external_service, correlation_analyzer

    try:
        forecaster = ProphetForecaster()
        insight_generator = AIInsightGenerator()
        ranking_analyzer = RankingAnalyzer()
        data_processor = DataProcessor()
        external_service = ExternalDataService()
        correlation_analyzer = CorrelationAnalyzer()

        # Load initial data
        await data_processor.load_initial_data()

        logger.info("ML Service initialization completed successfully")
    except Exception as e:
        logger.error(f"Failed to initialize ML Service: {e}")
        raise

    yield

    # Cleanup on shutdown
    logger.info("Shutting down ML Service...")

# Create FastAPI app
app = FastAPI(
    title="CPI Trends ML Service",
    description="Machine Learning service for CPI trend analysis, predictions, and AI insights",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "CPI Trends ML Service",
        "version": "1.0.0"
    }

# Prediction endpoints
@app.post("/predict")
async def predict_trends(request: PredictionRequest):
    """Generate trend predictions using Prophet model"""
    try:
        logger.info(f"Generating predictions for category: {request.category}")

        predictions = await forecaster.predict(
            category=request.category,
            periods=request.periods,
            confidence_level=request.confidenceLevel
        )

        return {
            "success": True,
            "predictions": predictions,
            "metadata": {
                "category": request.category,
                "periods": request.periods,
                "confidence_level": request.confidenceLevel,
                "generated_at": datetime.now().isoformat()
            }
        }
    except Exception as e:
        logger.error(f"Prediction failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/forecast")
async def get_forecast(
    category: Optional[str] = None,
    startDate: Optional[str] = None,
    endDate: Optional[str] = None,
    categories: Optional[str] = None
):
    """Get forecasts for CPI trends"""
    try:
        logger.info(f"Getting forecast for category: {category}")

        forecast_data = await forecaster.get_forecast(
            category=category,
            start_date=startDate,
            end_date=endDate,
            categories=categories
        )

        return {
            "success": True,
            "forecasts": forecast_data,
            "metadata": {
                "generated_at": datetime.now().isoformat()
            }
        }
    except Exception as e:
        logger.error(f"Forecast generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# AI Insights endpoints
@app.post("/generate-insights")
async def generate_insights(request: InsightRequest, background_tasks: BackgroundTasks):
    """Generate AI-powered insights for trends"""
    try:
        logger.info(f"Generating insights for category: {request.category}")

        # Generate insights in background for performance
        background_tasks.add_task(
            insight_generator.generate_batch_insights,
            category=request.category,
            insight_type=request.insightType,
            confidence_threshold=request.confidence
        )

        # Return quick insights immediately
        quick_insights = await insight_generator.get_quick_insights(
            category=request.category,
            limit=request.limit
        )

        return {
            "success": True,
            "insights": quick_insights,
            "metadata": {
                "category": request.category,
                "insight_type": request.insightType,
                "confidence_threshold": request.confidence,
                "generated_at": datetime.now().isoformat()
            }
        }
    except Exception as e:
        logger.error(f"Insight generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Ranking endpoints
@app.post("/update-rankings")
async def update_rankings(request: RankingRequest):
    """Update category rankings based on current trends"""
    try:
        logger.info(f"Updating rankings for category: {request.category}")

        rankings = await ranking_analyzer.update_rankings(
            category=request.category,
            ranking_type=request.rankingType,
            period=request.period,
            limit=request.limit
        )

        return {
            "success": True,
            "rankings": rankings,
            "metadata": {
                "category": request.category,
                "ranking_type": request.rankingType,
                "period": request.period,
                "updated_at": datetime.now().isoformat()
            }
        }
    except Exception as e:
        logger.error(f"Ranking update failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/rankings")
async def get_rankings(
    category: str,
    rankingType: str = "growth",
    period: str = "monthly",
    limit: int = 5
):
    """Get current rankings"""
    try:
        rankings = await ranking_analyzer.get_rankings(
            category=category,
            ranking_type=rankingType,
            period=period,
            limit=limit
        )

        return {
            "success": True,
            "rankings": rankings
        }
    except Exception as e:
        logger.error(f"Failed to get rankings: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Model training endpoints
@app.post("/train-model")
async def train_model(request: TrendRequest):
    """Train or retrain prediction models"""
    try:
        logger.info(f"Training model for category: {request.category}")

        success = await forecaster.train_model(
            category=request.category
        )

        return {
            "success": success,
            "metadata": {
                "category": request.category,
                "trained_at": datetime.now().isoformat()
            }
        }
    except Exception as e:
        logger.error(f"Model training failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Correlation analysis endpoint
@app.get("/correlation")
async def get_correlation(
    category: str,
    subcategory: str,
    timeRange: str = "6months"
):
    """Get correlation analysis between trends"""
    try:
        correlation_data = await correlation_analyzer.analyze_correlation(
            category=category,
            subcategory=subcategory,
            time_range=timeRange
        )

        return {
            "success": True,
            "correlation": correlation_data.correlation,
            "factors": correlation_data.factors,
            "metadata": {
                "category": category,
                "subcategory": subcategory,
                "time_range": timeRange,
                "analyzed_at": datetime.now().isoformat()
            }
        }
    except Exception as e:
        logger.error(f"Correlation analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Data processing endpoints
@app.post("/process-csv")
async def upload_csv_data(background_tasks: BackgroundTasks):
    """Process CSV data files"""
    try:
        logger.info("Processing CSV data files...")

        # Process in background
        background_tasks.add_task(data_processor.process_cpi_csv)
        background_tasks.add_task(data_processor.process_external_csv)

        return {
            "success": True,
            "message": "CSV processing started",
            "metadata": {
                "started_at": datetime.now().isoformat()
            }
        }
    except Exception as e:
        logger.error(f"CSV processing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# External data endpoints
@app.get("/external-data")
async def get_external_data(
    sourceType: str,
    category: Optional[str] = None,
    timeRange: str = "30days"
):
    """Get external data from various sources"""
    try:
        data = await external_service.get_data(
            source_type=sourceType,
            category=category,
            time_range=timeRange
        )

        return {
            "success": True,
            "data": data,
            "metadata": {
                "source_type": sourceType,
                "category": category,
                "time_range": timeRange,
                "retrieved_at": datetime.now().isoformat()
            }
        }
    except Exception as e:
        logger.error(f"External data retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Analytics endpoints
@app.get("/analytics/summary")
async def get_analytics_summary(
    category: Optional[str] = None,
    timeRange: str = "30days"
):
    """Get analytics summary"""
    try:
        summary = await data_processor.get_analytics_summary(
            category=category,
            time_range=timeRange
        )

        return {
            "success": True,
            "summary": summary,
            "metadata": {
                "category": category,
                "time_range": timeRange,
                "generated_at": datetime.now().isoformat()
            }
        }
    except Exception as e:
        logger.error(f"Analytics summary failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Batch operations endpoint
@app.post("/batch/refresh-all")
async def refresh_all_data(background_tasks: BackgroundTasks):
    """Refresh all data and models"""
    try:
        logger.info("Starting batch refresh of all data...")

        # Queue multiple background tasks
        background_tasks.add_task(data_processor.refresh_all_data)
        background_tasks.add_task(external_service.refresh_external_data)
        background_tasks.add_task(forecaster.retrain_all_models)
        background_tasks.add_task(insight_generator.generate_all_insights)
        background_tasks.add_task(ranking_analyzer.update_all_rankings)

        return {
            "success": True,
            "message": "Batch refresh started",
            "metadata": {
                "started_at": datetime.now().isoformat()
            }
        }
    except Exception as e:
        logger.error(f"Batch refresh failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=5000,
        reload=True,
        log_level="info"
    )
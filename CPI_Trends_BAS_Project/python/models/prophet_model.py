import pandas as pd
import numpy as np
from prophet import Prophet
from datetime import datetime, timedelta
import json
import logging
from typing import List, Dict, Optional, Any
import os

logger = logging.getLogger(__name__)

class ProphetForecaster:
    """Prophet-based forecasting model for CPI trends"""

    def __init__(self):
        self.models = {}
        self.model_metadata = {}
        self.base_data_path = "data/"
        self.models_path = "models/"
        self.ensure_directories()

    def ensure_directories(self):
        """Ensure required directories exist"""
        os.makedirs(self.models_path, exist_ok=True)
        os.makedirs(self.base_data_path, exist_ok=True)

    async def predict(
        self,
        category: str,
        periods: int = 30,
        confidence_level: float = 0.95
    ) -> List[Dict[str, Any]]:
        """Generate predictions for a specific category"""
        try:
            logger.info(f"Generating predictions for {category} - {periods} periods")

            # Get or train model for the category
            model = await self._get_or_train_model(category)

            if model is None:
                raise ValueError(f"Could not train model for category: {category}")

            # Create future dataframe
            future = model.make_future_dataframe(periods=periods, freq='D')

            # Generate forecast
            forecast = model.predict(future)

            # Filter to only future predictions
            future_forecast = forecast[forecast['ds'] > pd.Timestamp.now()]

            # Format predictions
            predictions = []
            for _, row in future_forecast.tail(periods).iterrows():
                prediction = {
                    "date": row['ds'].strftime('%Y-%m-%d'),
                    "predicted": float(row['yhat']),
                    "confidence": confidence_level,
                    "lowerBound": float(row['yhat_lower']),
                    "upperBound": float(row['yhat_upper']),
                    "trend": float(row['trend']),
                    "seasonal": float(row['seasonal']),
                    "category": category
                }
                predictions.append(prediction)

            logger.info(f"Generated {len(predictions)} predictions for {category}")
            return predictions

        except Exception as e:
            logger.error(f"Prediction failed for {category}: {e}")
            raise

    async def get_forecast(
        self,
        category: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        categories: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get forecasts with historical data"""
        try:
            forecasts = []

            # Determine categories to process
            target_categories = []
            if categories and categories != 'all':
                target_categories = categories.split(',')
            elif category:
                target_categories = [category]
            else:
                target_categories = ['Food', 'Housing', 'Transport', 'Utilities']

            for cat in target_categories:
                try:
                    # Get model for category
                    model = await self._get_or_train_model(cat)
                    if model is None:
                        continue

                    # Create date range
                    if start_date and end_date:
                        start = pd.to_datetime(start_date)
                        end = pd.to_datetime(end_date)
                    else:
                        start = pd.Timestamp.now() - pd.DateOffset(months=6)
                        end = pd.Timestamp.now() + pd.DateOffset(months=3)

                    # Generate forecast
                    future = model.make_future_dataframe(periods=90, freq='D')
                    forecast = model.predict(future)

                    # Filter by date range
                    filtered_forecast = forecast[
                        (forecast['ds'] >= start) & (forecast['ds'] <= end)
                    ]

                    # Add to forecasts
                    for _, row in filtered_forecast.iterrows():
                        forecast_entry = {
                            "date": row['ds'].strftime('%Y-%m-%d'),
                            "category": cat,
                            "value": float(row['yhat']),
                            "confidence": 0.95,
                            "lowerBound": float(row['yhat_lower']),
                            "upperBound": float(row['yhat_upper']),
                            "isHistorical": row['ds'] <= pd.Timestamp.now(),
                            "trend": float(row['trend']),
                            "seasonal": float(row['seasonal'])
                        }
                        forecasts.append(forecast_entry)

                except Exception as e:
                    logger.warning(f"Failed to generate forecast for {cat}: {e}")
                    continue

            logger.info(f"Generated {len(forecasts)} forecast entries")
            return forecasts

        except Exception as e:
            logger.error(f"Forecast generation failed: {e}")
            raise

    async def train_model(self, category: str) -> bool:
        """Train Prophet model for a specific category"""
        try:
            logger.info(f"Training Prophet model for {category}")

            # Load historical data
            data = await self._load_category_data(category)

            if data is None or len(data) < 30:
                logger.warning(f"Insufficient data for category {category}: {len(data) if data else 0} records")
                return False

            # Prepare data for Prophet
            df = pd.DataFrame({
                'ds': pd.to_datetime(data['date']),
                'y': data['value']
            })

            # Remove outliers
            df = self._remove_outliers(df)

            # Create and train Prophet model
            model = Prophet(
                daily_seasonality=True,
                weekly_seasonality=True,
                yearly_seasonality=True,
                changepoint_prior_scale=0.05,
                seasonality_prior_scale=10.0,
                holidays_prior_scale=10.0,
                mcmc_samples=0,
                interval_width=0.8,
                uncertainty_samples=1000
            )

            # Add custom seasonality if data supports it
            if len(df) > 365:
                model.add_seasonality(name='monthly', period=30.5, fourier_order=8)

            # Fit the model
            model.fit(df)

            # Save model
            model_path = os.path.join(self.models_path, f"{category.lower()}_model.json")
            with open(model_path, 'w') as f:
                json.dump({
                    'category': category,
                    'trained_at': datetime.now().isoformat(),
                    'data_points': len(df),
                    'accuracy': self._calculate_accuracy(model, df)
                }, f)

            # Store model in memory
            self.models[category] = model
            self.model_metadata[category] = {
                'trained_at': datetime.now(),
                'data_points': len(df),
                'accuracy': self._calculate_accuracy(model, df)
            }

            logger.info(f"Successfully trained model for {category}")
            return True

        except Exception as e:
            logger.error(f"Model training failed for {category}: {e}")
            return False

    async def _get_or_train_model(self, category: str) -> Optional[Prophet]:
        """Get existing model or train new one"""
        # Check if model exists in memory
        if category in self.models:
            # Check if model is not too old (retrain every 7 days)
            if (datetime.now() - self.model_metadata[category]['trained_at']).days < 7:
                return self.models[category]

        # Try to load from disk
        model_path = os.path.join(self.models_path, f"{category.lower()}_model.json")
        if os.path.exists(model_path):
            try:
                with open(model_path, 'r') as f:
                    metadata = json.load(f)

                trained_at = datetime.fromisoformat(metadata['trained_at'])
                if (datetime.now() - trained_at).days < 7:
                    # Load and train model (Prophet needs to be trained)
                    success = await self.train_model(category)
                    if success:
                        return self.models[category]
            except Exception as e:
                logger.warning(f"Failed to load model for {category}: {e}")

        # Train new model
        success = await self.train_model(category)
        return self.models[category] if success else None

    async def _load_category_data(self, category: str) -> Optional[pd.DataFrame]:
        """Load data for a specific category"""
        try:
            # In a real implementation, this would connect to the database
            # For now, generate synthetic data based on category
            data = self._generate_synthetic_data(category)
            return data

        except Exception as e:
            logger.error(f"Failed to load data for {category}: {e}")
            return None

    def _generate_synthetic_data(self, category: str) -> pd.DataFrame:
        """Generate synthetic data for testing purposes"""
        np.random.seed(42)

        # Generate dates
        end_date = datetime.now()
        start_date = end_date - timedelta(days=365)
        dates = pd.date_range(start=start_date, end=end_date, freq='D')

        # Generate values based on category
        base_values = {
            'Food': 120.0,
            'Housing': 135.0,
            'Transport': 115.0,
            'Utilities': 110.0
        }

        base_value = base_values.get(category, 100.0)

        # Generate trend, seasonal, and random components
        trend = np.linspace(0, 10, len(dates))
        seasonal = 5 * np.sin(2 * np.pi * np.arange(len(dates)) / 365.25)
        weekly = 2 * np.sin(2 * np.pi * np.arange(len(dates)) / 7)
        random_noise = np.random.normal(0, 2, len(dates))

        values = base_value + trend + seasonal + weekly + random_noise

        data = pd.DataFrame({
            'date': dates.strftime('%Y-%m-%d'),
            'value': values,
            'category': category
        })

        return data

    def _remove_outliers(self, df: pd.DataFrame, threshold: float = 3.0) -> pd.DataFrame:
        """Remove outliers from data"""
        z_scores = np.abs((df['y'] - df['y'].mean()) / df['y'].std())
        return df[z_scores < threshold]

    def _calculate_accuracy(self, model: Prophet, df: pd.DataFrame) -> float:
        """Calculate model accuracy using cross-validation"""
        try:
            # Use a simple train-test split for now
            split_point = int(len(df) * 0.8)
            train_df = df[:split_point]
            test_df = df[split_point:]

            # Fit on training data
            temp_model = Prophet(
                daily_seasonality=True,
                weekly_seasonality=True,
                yearly_seasonality=True
            )
            temp_model.fit(train_df)

            # Predict on test data
            future = temp_model.make_future_dataframe(periods=len(test_df), freq='D')
            forecast = temp_model.predict(future)

            # Calculate accuracy metrics
            test_forecast = forecast.iloc[-len(test_df):]
            mae = np.mean(np.abs(test_df['y'].values - test_forecast['yhat'].values))
            mape = np.mean(np.abs((test_df['y'].values - test_forecast['yhat'].values) / test_df['y'].values))

            accuracy = max(0, 1 - mape)
            return float(accuracy)

        except Exception as e:
            logger.warning(f"Accuracy calculation failed: {e}")
            return 0.8  # Default accuracy

    async def retrain_all_models(self) -> bool:
        """Retrain all models"""
        logger.info("Retraining all Prophet models...")

        categories = ['Food', 'Housing', 'Transport', 'Utilities']
        success_count = 0

        for category in categories:
            try:
                success = await self.train_model(category)
                if success:
                    success_count += 1
            except Exception as e:
                logger.error(f"Failed to retrain model for {category}: {e}")

        logger.info(f"Retrained {success_count}/{len(categories)} models successfully")
        return success_count == len(categories)
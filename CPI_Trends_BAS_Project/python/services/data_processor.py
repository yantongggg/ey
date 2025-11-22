import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
from typing import List, Dict, Optional, Any
import os
import asyncio
import aiofiles
from io import StringIO

logger = logging.getLogger(__name__)

class DataProcessor:
    """Service for processing CPI and trend data from various sources"""

    def __init__(self):
        self.base_data_path = "data/"
        self.supported_formats = ['csv', 'json', 'xlsx']
        self.ensure_directories()

    def ensure_directories(self):
        """Ensure required directories exist"""
        os.makedirs(self.base_data_path, exist_ok=True)
        os.makedirs(f"{self.base_data_path}/processed", exist_ok=True)
        os.makedirs(f"{self.base_data_path}/raw", exist_ok=True)
        os.makedirs(f"{self.base_data_path}/external", exist_ok=True)

    async def load_initial_data(self):
        """Load and process initial data on startup"""
        try:
            logger.info("Loading initial data...")

            # Process CPI data
            await self.process_cpi_csv()

            # Process external data
            await self.process_external_csv()

            # Validate data quality
            await self.validate_data_quality()

            logger.info("Initial data loading completed successfully")

        except Exception as e:
            logger.error(f"Failed to load initial data: {e}")
            raise

    async def process_cpi_csv(self):
        """Process CPI data from CSV file"""
        try:
            logger.info("Processing CPI CSV data...")

            cpi_file_path = os.path.join(self.base_data_path, "CPI_Group_Trend_Refined.csv")

            if not os.path.exists(cpi_file_path):
                # Generate mock CPI data if file doesn't exist
                await self._generate_mock_cpi_data(cpi_file_path)
                logger.info("Generated mock CPI data for demo purposes")

            # Read and process CSV
            async with aiofiles.open(cpi_file_path, 'r', encoding='utf-8') as file:
                content = await file.read()

            df = pd.read_csv(StringIO(content))

            # Data validation and cleaning
            df = self._clean_cpi_data(df)

            # Add derived columns
            df = self._add_derived_columns(df, 'cpi')

            # Save processed data
            processed_path = os.path.join(self.base_data_path, "processed", "cpi_data_processed.csv")
            df.to_csv(processed_path, index=False)

            logger.info(f"Processed {len(df)} CPI records")
            return df

        except Exception as e:
            logger.error(f"Failed to process CPI CSV: {e}")
            # Return mock data as fallback
            return self._get_fallback_cpi_data()

    async def process_external_csv(self):
        """Process external data from various CSV sources"""
        try:
            logger.info("Processing external CSV data...")

            external_files = [
                "cafe malaysia.csv",
                "cuisine malaysia.csv",
                "restaurant malaysia.csv",
                "malaysia_holidays_2025.csv"
            ]

            processed_data = []

            for file in external_files:
                try:
                    file_path = os.path.join(self.base_data_path, file)

                    if not os.path.exists(file_path):
                        # Generate mock external data
                        await self._generate_mock_external_data(file, file_path)

                    # Read and process external CSV
                    async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                        content = await f.read()

                    df = pd.read_csv(StringIO(content))

                    # Data validation and cleaning
                    df = self._clean_external_data(df, file)

                    # Add derived columns
                    df = self._add_derived_columns(df, self._get_data_type_from_file(file))

                    # Save processed data
                    processed_filename = f"processed_{file.replace(' ', '_').lower()}"
                    processed_path = os.path.join(self.base_data_path, "processed", processed_filename)
                    df.to_csv(processed_path, index=False)

                    processed_data.append(df)
                    logger.info(f"Processed {len(df)} records from {file}")

                except Exception as e:
                    logger.warning(f"Failed to process {file}: {e}")
                    continue

            return processed_data

        except Exception as e:
            logger.error(f"Failed to process external CSVs: {e}")
            return []

    async def refresh_all_data(self):
        """Refresh all data sources"""
        try:
            logger.info("Refreshing all data sources...")

            # Refresh CPI data
            cpi_data = await self.process_cpi_csv()

            # Refresh external data
            external_data = await self.process_external_csv()

            # Re-validate data quality
            quality_report = await self.validate_data_quality()

            return {
                "success": True,
                "cpi_records": len(cpi_data),
                "external_records": sum(len(df) for df in external_data),
                "quality_report": quality_report,
                "refreshed_at": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Data refresh failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "refreshed_at": datetime.now().isoformat()
            }

    async def validate_data_quality(self):
        """Validate data quality across all sources"""
        try:
            logger.info("Validating data quality...")

            quality_metrics = {
                "cpi_data": await self._validate_cpi_quality(),
                "external_data": await self._validate_external_quality(),
                "overall_score": 0.0,
                "validation_time": datetime.now().isoformat()
            }

            # Calculate overall score
            total_weight = 2.0  # CPI and External data each weight 1.0
            cpi_weight = 1.0
            external_weight = 1.0

            quality_metrics["overall_score"] = (
                (quality_metrics["cpi_data"]["overall_score"] * cpi_weight +
                 quality_metrics["external_data"]["overall_score"] * external_weight) /
                total_weight
            )

            logger.info(f"Data quality validation completed. Overall score: {quality_metrics['overall_score']:.2f}")
            return quality_metrics

        except Exception as e:
            logger.error(f"Data quality validation failed: {e}")
            return {
                "overall_score": 0.0,
                "error": str(e),
                "validation_time": datetime.now().isoformat()
            }

    async def get_analytics_summary(self, category: str = None, time_range: str = "30days"):
        """Get analytics summary for dashboard"""
        try:
            # Determine date range
            end_date = datetime.now()
            if time_range == "7days":
                start_date = end_date - timedelta(days=7)
            elif time_range == "30days":
                start_date = end_date - timedelta(days=30)
            elif time_range == "90days":
                start_date = end_date - timedelta(days=90)
            else:  # 1year
                start_date = end_date - timedelta(days=365)

            # Load processed data
            cpi_data = await self._load_processed_data("cpi_data_processed.csv")

            if cpi_data is None or len(cpi_data) == 0:
                return self._get_fallback_analytics(category, time_range)

            # Filter by date range and category
            filtered_data = self._filter_data_by_date_range(cpi_data, start_date, end_date)
            if category and category != "all":
                filtered_data = filtered_data[filtered_data['category'] == category]

            # Calculate analytics
            summary = {
                "period": {
                    "start_date": start_date.strftime('%Y-%m-%d'),
                    "end_date": end_date.strftime('%Y-%m-%d'),
                    "days": (end_date - start_date).days
                },
                "summary": {
                    "total_records": len(filtered_data),
                    "average_value": float(filtered_data['index'].mean()) if 'index' in filtered_data.columns else 0.0,
                    "min_value": float(filtered_data['index'].min()) if 'index' in filtered_data.columns else 0.0,
                    "max_value": float(filtered_data['index'].max()) if 'index' in filtered_data.columns else 0.0,
                    "volatility": float(filtered_data['index'].std()) if 'index' in filtered_data.columns else 0.0,
                    "trend": self._calculate_trend(filtered_data)
                },
                "categories": self._get_category_summary(filtered_data),
                "insights": await self._generate_quick_insights(filtered_data, category),
                "generated_at": datetime.now().isoformat()
            }

            return summary

        except Exception as e:
            logger.error(f"Analytics summary generation failed: {e}")
            return self._get_fallback_analytics(category, time_range)

    async def _generate_mock_cpi_data(self, file_path: str):
        """Generate mock CPI data for demo purposes"""
        try:
            # Generate dates for the last 2 years
            end_date = datetime.now()
            start_date = end_date - timedelta(days=730)
            dates = pd.date_range(start=start_date, end=end_date, freq='D')

            # Categories
            categories = ['Food', 'Housing', 'Transport', 'Utilities']
            subcategories = {
                'Food': ['Restaurants', 'Groceries', 'Food Delivery'],
                'Housing': ['Rent', 'Property Prices', 'Maintenance'],
                'Transport': ['Fuel', 'Public Transport', 'Vehicle Costs'],
                'Utilities': ['Electricity', 'Water', 'Internet']
            }

            data = []
            for date in dates:
                for category in categories:
                    for subcategory in subcategories[category]:
                        # Generate realistic CPI values with trend and seasonality
                        base_value = 100 + np.random.uniform(-20, 30)
                        trend = (date - start_date).days / 365 * 2  # Slight upward trend
                        seasonal = np.sin((date.dayofyear / 365) * 2 * np.pi) * 5
                        noise = np.random.normal(0, 2)

                        value = base_value + trend + seasonal + noise

                        data.append({
                            'date': date.strftime('%Y-%m-%d'),
                            'subclass': f"{category} - {subcategory}",
                            'index': round(value, 2),
                            'category': category,
                            'subcategory': subcategory
                        })

            df = pd.DataFrame(data)
            df.to_csv(file_path, index=False)
            logger.info(f"Generated {len(df)} mock CPI records")

        except Exception as e:
            logger.error(f"Failed to generate mock CPI data: {e}")

    async def _generate_mock_external_data(self, filename: str, file_path: str):
        """Generate mock external data for demo purposes"""
        try:
            # Generate dates for the last year
            end_date = datetime.now()
            start_date = end_date - timedelta(days=365)
            dates = pd.date_range(start=start_date, end=end_date, freq='D')

            data = []

            # Determine data type based on filename
            if 'cafe' in filename.lower() or 'restaurant' in filename.lower() or 'cuisine' in filename.lower():
                # Search trend data
                for date in dates:
                    base_trend = 50 + np.random.uniform(-20, 50)
                    seasonal = np.sin((date.dayofyear / 365) * 2 * np.pi) * 20
                    weekly = np.sin(date.dayofweek / 7 * 2 * np.pi) * 10
                    value = max(0, base_trend + seasonal + weekly + np.random.normal(0, 5))

                    data.append({
                        'date': date.strftime('%Y-%m-%d'),
                        'value': round(value, 2),
                        'category': 'Search Trends',
                        'source': 'Google Trends'
                    })

            elif 'holiday' in filename.lower():
                # Holiday data
                holidays_2025 = [
                    ('2025-01-01', 'New Year'),
                    ('2025-02-10', 'Chinese New Year'),
                    ('2025-03-22', 'Ramadan Begins'),
                    ('2025-04-10', 'Eid al-Fitr'),
                    ('2025-05-01', 'Labour Day'),
                    ('2025-06-06', 'Aguang Raya'),
                    ('2025-08-31', 'National Day'),
                    ('2025-12-25', 'Christmas')
                ]

                for holiday_date, holiday_name in holidays_2025:
                    date_obj = datetime.strptime(holiday_date, '%Y-%m-%d')
                    if start_date <= date_obj <= end_date:
                        data.append({
                            'date': holiday_date,
                            'value': 1,
                            'holiday_name': holiday_name,
                            'type': 'Public Holiday'
                        })

            df = pd.DataFrame(data)
            df.to_csv(file_path, index=False)
            logger.info(f"Generated {len(df)} mock external records for {filename}")

        except Exception as e:
            logger.error(f"Failed to generate mock external data for {filename}: {e}")

    def _clean_cpi_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and validate CPI data"""
        try:
            # Ensure required columns exist
            required_columns = ['date', 'subclass', 'index']
            for col in required_columns:
                if col not in df.columns:
                    raise ValueError(f"Missing required column: {col}")

            # Convert date column
            df['date'] = pd.to_datetime(df['date'], errors='coerce')

            # Remove rows with invalid dates
            df = df.dropna(subset=['date'])

            # Clean index values - remove invalid entries
            df = df[pd.to_numeric(df['index'], errors='coerce').notna()]
            df['index'] = pd.to_numeric(df['index'])

            # Remove outliers (values beyond 3 standard deviations)
            mean_val = df['index'].mean()
            std_val = df['index'].std()
            df = df[np.abs(df['index'] - mean_val) <= 3 * std_val]

            # Sort by date
            df = df.sort_values('date')

            # Remove duplicates (same date and subclass)
            df = df.drop_duplicates(subset=['date', 'subclass'], keep='last')

            return df

        except Exception as e:
            logger.error(f"CPI data cleaning failed: {e}")
            raise

    def _clean_external_data(self, df: pd.DataFrame, filename: str) -> pd.DataFrame:
        """Clean and validate external data"""
        try:
            # Convert date column if exists
            if 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'], errors='coerce')
                df = df.dropna(subset=['date'])
                df = df.sort_values('date')

            # Clean value column if exists
            if 'value' in df.columns:
                df['value'] = pd.to_numeric(df['value'], errors='coerce')
                df = df.dropna(subset=['value'])

            # Add source information
            df['source_file'] = filename
            df['processed_at'] = datetime.now()

            return df

        except Exception as e:
            logger.error(f"External data cleaning failed: {e}")
            return df

    def _add_derived_columns(self, df: pd.DataFrame, data_type: str) -> pd.DataFrame:
        """Add derived columns for analysis"""
        try:
            if data_type == 'cpi':
                # Add year, month, quarter columns
                df['year'] = df['date'].dt.year
                df['month'] = df['date'].dt.month
                df['quarter'] = df['date'].dt.quarter
                df['day_of_week'] = df['date'].dt.dayofweek

                # Add change calculations if index exists
                if 'index' in df.columns:
                    df = df.sort_values(['subclass', 'date'])
                    df['previous_index'] = df.groupby('subclass')['index'].shift(1)
                    df['daily_change'] = df['index'] - df['previous_index']
                    df['daily_change_pct'] = (df['daily_change'] / df['previous_index']) * 100

            return df

        except Exception as e:
            logger.error(f"Failed to add derived columns: {e}")
            return df

    def _get_data_type_from_file(self, filename: str) -> str:
        """Determine data type from filename"""
        filename_lower = filename.lower()
        if 'holiday' in filename_lower:
            return 'holidays'
        elif any(keyword in filename_lower for keyword in ['cafe', 'restaurant', 'cuisine']):
            return 'search_trends'
        else:
            return 'external'

    async def _validate_cpi_quality(self) -> Dict[str, Any]:
        """Validate CPI data quality"""
        try:
            cpi_file = os.path.join(self.base_data_path, "processed", "cpi_data_processed.csv")

            if not os.path.exists(cpi_file):
                return {
                    "overall_score": 0.0,
                    "issues": ["No processed CPI data available"]
                }

            df = pd.read_csv(cpi_file)

            metrics = {
                "record_count": len(df),
                "null_count": df.isnull().sum().sum(),
                "duplicate_count": df.duplicated().sum(),
                "completeness_score": max(0, 1 - (df.isnull().sum().sum() / (len(df) * len(df.columns)))),
                "accuracy_score": 0.95,  # Would be calculated based on validation rules
                "timeliness_score": 0.90,  # Based on how recent the data is
                "overall_score": 0.0,
                "issues": []
            }

            # Calculate overall score
            weights = {'completeness': 0.3, 'accuracy': 0.4, 'timeliness': 0.3}
            metrics["overall_score"] = (
                metrics["completeness_score"] * weights['completeness'] +
                metrics["accuracy_score"] * weights['accuracy'] +
                metrics["timeliness_score"] * weights['timeliness']
            )

            # Identify issues
            if metrics["null_count"] > 0:
                metrics["issues"].append(f"Found {metrics['null_count']} null values")
            if metrics["duplicate_count"] > 0:
                metrics["issues"].append(f"Found {metrics['duplicate_count']} duplicate records")
            if metrics["record_count"] < 100:
                metrics["issues"].append("Low record count for reliable analysis")

            return metrics

        except Exception as e:
            logger.error(f"CPI quality validation failed: {e}")
            return {
                "overall_score": 0.0,
                "issues": [f"Validation error: {str(e)}"]
            }

    async def _validate_external_quality(self) -> Dict[str, Any]:
        """Validate external data quality"""
        try:
            processed_dir = os.path.join(self.base_data_path, "processed")
            external_files = [f for f in os.listdir(processed_dir) if f.startswith('processed_')]

            if not external_files:
                return {
                    "overall_score": 0.0,
                    "issues": ["No processed external data available"]
                }

            total_records = 0
            total_nulls = 0
            total_duplicates = 0
            issues = []

            for file in external_files:
                try:
                    file_path = os.path.join(processed_dir, file)
                    df = pd.read_csv(file_path)

                    total_records += len(df)
                    total_nulls += df.isnull().sum().sum()
                    total_duplicates += df.duplicated().sum()

                    if len(df) < 30:
                        issues.append(f"Low record count in {file}")

                except Exception as e:
                    issues.append(f"Failed to validate {file}: {str(e)}")

            metrics = {
                "total_files": len(external_files),
                "record_count": total_records,
                "null_count": total_nulls,
                "duplicate_count": total_duplicates,
                "completeness_score": max(0, 1 - (total_nulls / max(total_records * 5, 1))),  # Assume 5 columns avg
                "coverage_score": min(1.0, len(external_files) / 10),  # Expecting ~10 external files
                "overall_score": 0.0,
                "issues": issues
            }

            # Calculate overall score
            weights = {'completeness': 0.5, 'coverage': 0.5}
            metrics["overall_score"] = (
                metrics["completeness_score"] * weights['completeness'] +
                metrics["coverage_score"] * weights['coverage']
            )

            return metrics

        except Exception as e:
            logger.error(f"External data quality validation failed: {e}")
            return {
                "overall_score": 0.0,
                "issues": [f"Validation error: {str(e)}"]
            }

    def _filter_data_by_date_range(self, df: pd.DataFrame, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Filter DataFrame by date range"""
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
            return df[(df['date'] >= start_date) & (df['date'] <= end_date)]
        return df

    def _calculate_trend(self, df: pd.DataFrame) -> str:
        """Calculate trend direction from data"""
        try:
            if 'index' in df.columns and len(df) > 1:
                first_value = df['index'].iloc[0]
                last_value = df['index'].iloc[-1]
                change = ((last_value - first_value) / first_value) * 100

                if change > 2:
                    return "Strongly Increasing"
                elif change > 0:
                    return "Slightly Increasing"
                elif change > -2:
                    return "Stable"
                elif change > -5:
                    return "Slightly Decreasing"
                else:
                    return "Strongly Decreasing"
            return "Unknown"

        except Exception:
            return "Unknown"

    def _get_category_summary(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Get summary statistics by category"""
        try:
            if 'category' not in df.columns or 'index' not in df.columns:
                return []

            summary = []
            for category in df['category'].unique():
                cat_data = df[df['category'] == category]

                summary.append({
                    "category": category,
                    "record_count": len(cat_data),
                    "average_value": float(cat_data['index'].mean()),
                    "min_value": float(cat_data['index'].min()),
                    "max_value": float(cat_data['index'].max()),
                    "volatility": float(cat_data['index'].std()),
                    "trend": self._calculate_trend(cat_data)
                })

            return summary

        except Exception as e:
            logger.error(f"Failed to calculate category summary: {e}")
            return []

    async def _generate_quick_insights(self, df: pd.DataFrame, category: str) -> List[Dict[str, Any]]:
        """Generate quick insights from data"""
        try:
            insights = []

            # Trend insights
            if len(df) > 0 and 'index' in df.columns:
                trend = self._calculate_trend(df)
                insights.append({
                    "type": "trend",
                    "title": f"{category if category and category != 'all' else 'Overall CPI'} Trend",
                    "description": f"Data shows {trend.lower()} trend over the selected period",
                    "confidence": 0.85
                })

            # Volatility insights
            if 'index' in df.columns:
                volatility = df['index'].std()
                if volatility > 5:
                    insights.append({
                        "type": "volatility",
                        "title": "High Volatility Detected",
                        "description": f"CPI shows high volatility with standard deviation of {volatility:.2f}",
                        "confidence": 0.90
                    })

            return insights

        except Exception as e:
            logger.error(f"Failed to generate quick insights: {e}")
            return []

    def _get_fallback_analytics(self, category: str, time_range: str) -> Dict[str, Any]:
        """Return fallback analytics when data is unavailable"""
        return {
            "period": {
                "start_date": (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'),
                "end_date": datetime.now().strftime('%Y-%m-%d'),
                "days": 30
            },
            "summary": {
                "total_records": 0,
                "average_value": 124.5,
                "min_value": 122.0,
                "max_value": 127.0,
                "volatility": 1.5,
                "trend": "Slightly Increasing"
            },
            "categories": [],
            "insights": [
                {
                    "type": "info",
                    "title": "Data Loading",
                    "description": "Real-time data is being loaded. Showing sample values.",
                    "confidence": 0.5
                }
            ],
            "generated_at": datetime.now().isoformat()
        }

    def _get_fallback_cpi_data(self) -> pd.DataFrame:
        """Return fallback CPI data when actual data is unavailable"""
        try:
            # Generate minimal fallback data
            dates = pd.date_range(start=datetime.now() - timedelta(days=30), end=datetime.now(), freq='D')
            data = []

            for date in dates:
                data.append({
                    'date': date,
                    'subclass': 'Food - Restaurants',
                    'index': 124.5 + np.random.uniform(-2, 2),
                    'category': 'Food',
                    'subcategory': 'Restaurants'
                })

            return pd.DataFrame(data)

        except Exception as e:
            logger.error(f"Failed to generate fallback CPI data: {e}")
            return pd.DataFrame()

    async def _load_processed_data(self, filename: str) -> Optional[pd.DataFrame]:
        """Load processed data from file"""
        try:
            file_path = os.path.join(self.base_data_path, "processed", filename)
            if os.path.exists(file_path):
                return pd.read_csv(file_path)
        except Exception as e:
            logger.warning(f"Failed to load processed data from {filename}: {e}")
        return None
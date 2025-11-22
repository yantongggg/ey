import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import logging
from typing import List, Dict, Optional, Any
import re
from textblob import TextBlob
import random
from collections import defaultdict

logger = logging.getLogger(__name__)

class AIInsightGenerator:
    """AI-powered insight generation for CPI trends"""

    def __init__(self):
        self.insight_templates = self._load_insight_templates()
        self.trend_patterns = self._load_trend_patterns()
        self.external_factors = self._load_external_factors()

    def _load_insight_templates(self) -> Dict[str, List[str]]:
        """Load insight generation templates"""
        return {
            'trend_analysis': [
                "{category} shows {direction} trend with {change}% change over the period",
                "Analysis indicates {category} {trend_behavior} due to {factor}",
                "The {direction} movement in {category} correlates with {external_factor}",
                "Recent data suggests {category} is experiencing {trend_intensity} growth",
                "{category} demonstrates {stability} pattern with minimal volatility"
            ],
            'prediction': [
                "Forecasting models predict {category} will {predicted_direction} by {predicted_change}% in the next period",
                "AI analysis suggests {category} may reach {target_value} by {timeframe}",
                "Predictive indicators show {probability}% chance of {trend_continuation} in {category}",
                "Based on current patterns, {category} is expected to {expected_behavior}",
                "Machine learning models forecast {category} will achieve {milestone} within {duration}"
            ],
            'recommendation': [
                "Consider {action} to capitalize on {category} trends",
                "Recommendation: {strategy} to mitigate {category} volatility",
                "Action item: {measure} to optimize {category} performance",
                "Strategic advice: {approach} for {category} market conditions",
                "Best practice: {recommendation} to enhance {category} outcomes"
            ],
            'anomaly_detection': [
                "Unusual pattern detected in {category}: {anomaly_description}",
                "Significant deviation from expected {category} behavior: {deviation_details}",
                "Anomaly alert: {category} showing {abnormal_pattern}",
                "Statistical outlier identified in {category} data: {outlier_info}",
                "Pattern deviation: {category} exhibiting {unexpected_behavior}"
            ]
        }

    def _load_trend_patterns(self) -> Dict[str, Dict]:
        """Load trend pattern definitions"""
        return {
            'food': {
                'seasonal_keywords': ['holiday', 'festival', 'ramadan', 'chinese new year', 'deepavali'],
                'external_factors': ['weather', 'tourism', 'exports', 'exchange_rate', 'fuel_prices'],
                'consumer_behavior': ['eating_out', 'home_cooking', 'delivery_services', 'organic_demand'],
                'subcategories': {
                    'cafe': ['coffee_price', 'milk_price', 'rental_cost', 'consumer_spending'],
                    'restaurants': ['labor_cost', 'food_cost', 'regulation', 'competition'],
                    'street_food': ['raw_material_cost', 'location_access', 'weather', 'tourism'],
                    'healthy_food': ['organic_premium', 'health_consciousness', 'import_costs', 'certification'],
                    'food_delivery': ['fuel_prices', 'app_commission', 'labor_availability', 'digital_adoption']
                }
            },
            'housing': {
                'seasonal_keywords': ['monsoon', 'festive_season', 'year_end', 'new_year'],
                'external_factors': ['interest_rates', 'construction_cost', 'land_price', 'population_growth'],
                'market_factors': ['supply_demand', 'government_policy', 'infrastructure', 'economic_growth'],
                'subcategories': {
                    'urban': ['office_proximity', 'transport_access', 'amenities', 'premium_pricing'],
                    'suburban': ['space_affordability', 'family_needs', 'school_access', 'future_development'],
                    'modern': ['material_cost', 'labor_skill', 'technology_integration', 'sustainability'],
                    'traditional': ['heritage_value', 'renovation_cost', 'cultural_significance', 'location_legacy'],
                    'smart_homes': ['technology_cost', 'iot_adoption', 'security_features', 'automation_trends']
                }
            }
        }

    def _load_external_factors(self) -> Dict[str, List[str]]:
        """Load external factor mappings"""
        return {
            'economic': ['gdp_growth', 'inflation_rate', 'unemployment', 'exchange_rate'],
            'social': ['population_growth', 'urbanization', 'consumer_confidence', 'lifestyle_changes'],
            'environmental': ['weather_patterns', 'climate_change', 'natural_disasters', 'seasonal_variations'],
            'political': ['government_policy', 'tax_changes', 'regulations', 'trade_agreements'],
            'technological': ['digital_adoption', 'automation', 'innovation', 'efficiency_gains']
        }

    async def generate_batch_insights(
        self,
        category: str,
        insight_type: str = "trend_analysis",
        confidence_threshold: float = 0.7
    ) -> List[Dict[str, Any]]:
        """Generate batch of insights for a category"""
        try:
            logger.info(f"Generating batch insights for {category} - {insight_type}")

            insights = []

            # Analyze current trends
            current_trends = await self._analyze_current_trends(category)

            # Generate insights based on trends
            for trend in current_trends:
                insight = await self._generate_single_insight(
                    trend=trend,
                    category=category,
                    insight_type=insight_type,
                    confidence_threshold=confidence_threshold
                )
                if insight:
                    insights.append(insight)

            # Generate category-specific insights
            category_insights = await self._generate_category_insights(category, confidence_threshold)
            insights.extend(category_insights)

            # Generate correlation insights
            correlation_insights = await self._generate_correlation_insights(category, confidence_threshold)
            insights.extend(correlation_insights)

            # Sort by confidence and limit
            insights.sort(key=lambda x: x['confidence'], reverse=True)

            logger.info(f"Generated {len(insights)} insights for {category}")
            return insights

        except Exception as e:
            logger.error(f"Batch insight generation failed for {category}: {e}")
            return []

    async def get_quick_insights(
        self,
        category: str,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Get quick insights for immediate display"""
        try:
            quick_insights = []

            # Generate a few high-confidence insights quickly
            insight_types = ['trend_analysis', 'prediction', 'recommendation']

            for insight_type in insight_types:
                insight = await self._generate_quick_insight(category, insight_type)
                if insight and insight['confidence'] >= 0.8:
                    quick_insights.append(insight)

                if len(quick_insights) >= limit:
                    break

            return quick_insights[:limit]

        except Exception as e:
            logger.error(f"Quick insights generation failed: {e}")
            return []

    async def _generate_single_insight(
        self,
        trend: Dict[str, Any],
        category: str,
        insight_type: str,
        confidence_threshold: float
    ) -> Optional[Dict[str, Any]]:
        """Generate a single insight based on trend data"""
        try:
            # Select appropriate template
            templates = self.insight_templates.get(insight_type, self.insight_templates['trend_analysis'])
            template = random.choice(templates)

            # Generate insight content
            content = self._fill_template(template, trend, category)

            # Calculate confidence
            confidence = self._calculate_confidence(trend, insight_type)

            if confidence < confidence_threshold:
                return None

            # Determine severity
            severity = self._determine_severity(trend, insight_type)

            # Generate recommendations if applicable
            recommendations = []
            if insight_type == 'recommendation':
                recommendations = self._generate_recommendations(trend, category)

            insight = {
                'id': f"insight_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{random.randint(1000, 9999)}",
                'title': self._generate_insight_title(trend, category, insight_type),
                'summary': content,
                'explanation': self._generate_explanation(trend, category),
                'confidence': confidence,
                'severity': severity,
                'category': category,
                'insight_type': insight_type,
                'recommendations': recommendations,
                'supporting_data': {
                    'trend_data': trend,
                    'confidence_factors': self._get_confidence_factors(trend),
                    'correlation_factors': self._get_correlation_factors(category)
                },
                'created_at': datetime.now().isoformat()
            }

            return insight

        except Exception as e:
            logger.error(f"Single insight generation failed: {e}")
            return None

    async def _analyze_current_trends(self, category: str) -> List[Dict[str, Any]]:
        """Analyze current trends for a category"""
        try:
            # In a real implementation, this would analyze actual data
            # For now, generate realistic trend data
            trends = []

            # Generate synthetic trends based on category
            base_trends = {
                'Food': [
                    {'name': 'Cafe prices', 'direction': 'up', 'change': 4.2, 'volatility': 0.15},
                    {'name': 'Restaurant costs', 'direction': 'up', 'change': 2.8, 'volatility': 0.12},
                    {'name': 'Food delivery demand', 'direction': 'up', 'change': 12.5, 'volatility': 0.25},
                    {'name': 'Healthy food premiums', 'direction': 'up', 'change': 3.7, 'volatility': 0.18}
                ],
                'Housing': [
                    {'name': 'Urban property prices', 'direction': 'up', 'change': 5.8, 'volatility': 0.20},
                    {'name': 'Suburban demand', 'direction': 'up', 'change': 8.3, 'volatility': 0.15},
                    {'name': 'Smart home adoption', 'direction': 'up', 'change': 15.2, 'volatility': 0.30},
                    {'name': 'Rental prices', 'direction': 'stable', 'change': 1.2, 'volatility': 0.10}
                ]
            }

            category_trends = base_trends.get(category, [])
            for trend_data in category_trends:
                # Add statistical information
                trend = {
                    'trend_name': trend_data['name'],
                    'direction': trend_data['direction'],
                    'change_percentage': trend_data['change'],
                    'volatility': trend_data['volatility'],
                    'data_points': random.randint(30, 100),
                    'time_period': '30 days',
                    'significance': self._calculate_significance(trend_data['change'], trend_data['volatility']),
                    'consistency': random.uniform(0.6, 0.9),
                    'correlation_with_cpi': random.uniform(0.3, 0.8)
                }
                trends.append(trend)

            return trends

        except Exception as e:
            logger.error(f"Trend analysis failed: {e}")
            return []

    def _fill_template(self, template: str, trend: Dict[str, Any], category: str) -> str:
        """Fill insight template with trend data"""
        replacements = {
            '{category}': category,
            '{direction}': trend.get('direction', 'neutral'),
            '{change}': f"{trend.get('change_percentage', 0):.1f}",
            '{trend_behavior}': self._get_trend_behavior(trend),
            '{factor}': self._get_dominant_factor(category),
            '{external_factor}': self._get_external_factor(category),
            '{trend_intensity}': self._get_trend_intensity(trend),
            '{stability}': self._get_stability_level(trend)
        }

        content = template
        for placeholder, value in replacements.items():
            content = content.replace(placeholder, value)

        return content

    def _calculate_confidence(self, trend: Dict[str, Any], insight_type: str) -> float:
        """Calculate confidence score for insight"""
        base_confidence = 0.7

        # Adjust based on data quality
        data_quality = trend.get('consistency', 0.7)
        base_confidence += (data_quality - 0.7) * 0.3

        # Adjust based on significance
        significance = trend.get('significance', 0.5)
        base_confidence += (significance - 0.5) * 0.2

        # Adjust based on trend consistency
        if trend.get('direction') in ['up', 'down']:
            base_confidence += 0.1

        # Add some randomness for realism
        base_confidence += random.uniform(-0.05, 0.05)

        return max(0.0, min(1.0, base_confidence))

    def _determine_severity(self, trend: Dict[str, Any], insight_type: str) -> str:
        """Determine severity level of insight"""
        change_magnitude = abs(trend.get('change_percentage', 0))

        if change_magnitude > 10:
            return 'high'
        elif change_magnitude > 5:
            return 'medium'
        else:
            return 'low'

    def _generate_insight_title(self, trend: Dict[str, Any], category: str, insight_type: str) -> str:
        """Generate insight title"""
        titles = {
            'trend_analysis': f"{trend.get('trend_name', category)} Trend Analysis",
            'prediction': f"{category} Price Prediction",
            'recommendation': f"Strategic Recommendation for {category}",
            'anomaly_detection': f"Anomaly Alert: {trend.get('trend_name', category)}"
        }

        return titles.get(insight_type, f"Insight: {category}")

    def _generate_explanation(self, trend: Dict[str, Any], category: str) -> str:
        """Generate detailed explanation"""
        explanations = [
            f"This trend is driven by multiple factors including market dynamics and consumer behavior patterns.",
            f"Statistical analysis shows a {trend.get('significance', 0.5):.1%} significance level based on {trend.get('data_points', 0)} data points.",
            f"The {trend.get('direction', 'neutral')} movement indicates {self._get_market_condition(trend)}.",
            f"Correlation analysis reveals {trend.get('correlation_with_cpi', 0.5):.1%} correlation with overall CPI movements."
        ]

        return ' '.join(explanations)

    def _generate_recommendations(self, trend: Dict[str, Any], category: str) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []

        if trend.get('direction') == 'up' and trend.get('change_percentage', 0) > 5:
            recommendations.append("Monitor price increases closely")
            recommendations.append("Consider alternative suppliers or options")
        elif trend.get('direction') == 'down':
            recommendations.append("Take advantage of lower prices")
            recommendations.append("Consider strategic purchases")

        # Category-specific recommendations
        if category == 'Food':
            recommendations.extend([
                "Review menu pricing strategies",
                "Monitor food cost margins",
                "Consider seasonal menu adjustments"
            ])
        elif category == 'Housing':
            recommendations.extend([
                "Review property investment strategies",
                "Monitor mortgage rate changes",
                "Consider rental market dynamics"
            ])

        return recommendations[:5]  # Limit to 5 recommendations

    def _get_trend_behavior(self, trend: Dict[str, Any]) -> str:
        """Get descriptive trend behavior"""
        change = trend.get('change_percentage', 0)
        if change > 5:
            return "significant growth"
        elif change > 0:
            return "moderate increase"
        elif change < -5:
            return "significant decline"
        elif change < 0:
            return "moderate decrease"
        else:
            return "stable behavior"

    def _get_dominant_factor(self, category: str) -> str:
        """Get dominant factor for category"""
        factors = {
            'Food': ['consumer demand', 'supply chain costs', 'seasonal variations'],
            'Housing': ['interest rates', 'supply-demand balance', 'economic conditions']
        }
        category_factors = factors.get(category, ['market conditions'])
        return random.choice(category_factors)

    def _get_external_factor(self, category: str) -> str:
        """Get external influencing factor"""
        external_factors = ['weather conditions', 'economic indicators', 'policy changes', 'global market trends']
        return random.choice(external_factors)

    def _get_trend_intensity(self, trend: Dict[str, Any]) -> str:
        """Get trend intensity description"""
        volatility = trend.get('volatility', 0.1)
        if volatility > 0.2:
            return "high volatility"
        elif volatility > 0.1:
            return "moderate volatility"
        else:
            return "stable"

    def _get_stability_level(self, trend: Dict[str, Any]) -> str:
        """Get stability level"""
        consistency = trend.get('consistency', 0.7)
        if consistency > 0.8:
            return "high stability"
        elif consistency > 0.6:
            return "moderate stability"
        else:
            return "low stability"

    def _calculate_significance(self, change: float, volatility: float) -> float:
        """Calculate statistical significance"""
        if volatility == 0:
            return 1.0
        return min(1.0, abs(change) / (volatility * 10))

    def _get_market_condition(self, trend: Dict[str, Any]) -> str:
        """Get market condition description"""
        if trend.get('direction') == 'up':
            return "bullish market conditions"
        elif trend.get('direction') == 'down':
            return "bearish market conditions"
        else:
            return "stable market conditions"

    async def _generate_category_insights(self, category: str, confidence_threshold: float) -> List[Dict[str, Any]]:
        """Generate category-specific insights"""
        insights = []

        # Generate insights for each subcategory
        subcategories = self.trend_patterns.get(category.lower(), {}).get('subcategories', {})

        for subcategory in subcategories.keys():
            try:
                # Create mock trend data for subcategory
                trend = {
                    'trend_name': subcategory.replace('_', ' ').title(),
                    'direction': random.choice(['up', 'down', 'stable']),
                    'change_percentage': random.uniform(-10, 15),
                    'volatility': random.uniform(0.1, 0.3),
                    'data_points': random.randint(20, 60),
                    'time_period': '30 days'
                }

                insight = await self._generate_single_insight(
                    trend=trend,
                    category=category,
                    insight_type='trend_analysis',
                    confidence_threshold=confidence_threshold * 0.9  # Slightly lower for subcategories
                )

                if insight:
                    insight['subcategory'] = subcategory
                    insights.append(insight)

            except Exception as e:
                logger.warning(f"Failed to generate insight for {subcategory}: {e}")
                continue

        return insights

    async def _generate_correlation_insights(self, category: str, confidence_threshold: float) -> List[Dict[str, Any]]:
        """Generate correlation-based insights"""
        insights = []

        try:
            # Identify correlations with external factors
            correlations = self._identify_correlations(category)

            for correlation in correlations:
                if correlation['strength'] > 0.6:  # Only strong correlations
                    insight = {
                        'id': f"corr_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{random.randint(1000, 9999)}",
                        'title': f"Strong Correlation: {category} and {correlation['factor']}",
                        'summary': f"{category} shows {correlation['strength']:.1%} correlation with {correlation['factor']}",
                        'explanation': f"This correlation suggests that changes in {correlation['factor']} may influence {category} trends.",
                        'confidence': min(1.0, correlation['strength'] + 0.1),
                        'severity': 'medium' if correlation['strength'] > 0.8 else 'low',
                        'category': category,
                        'insight_type': 'correlation_analysis',
                        'supporting_data': {
                            'correlation_coefficient': correlation['strength'],
                            'factor': correlation['factor'],
                            'analysis_period': '90 days'
                        },
                        'created_at': datetime.now().isoformat()
                    }

                    if insight['confidence'] >= confidence_threshold:
                        insights.append(insight)

        except Exception as e:
            logger.warning(f"Correlation insight generation failed: {e}")

        return insights

    def _identify_correlations(self, category: str) -> List[Dict[str, Any]]:
        """Identify correlations with external factors"""
        # In a real implementation, this would calculate actual correlations
        # For now, return mock correlations
        correlations = []

        factors = {
            'Food': ['weather', 'tourism', 'fuel_prices', 'exchange_rate'],
            'Housing': ['interest_rates', 'construction_cost', 'population_growth', 'economic_growth']
        }

        category_factors = factors.get(category, ['economic_conditions'])

        for factor in category_factors:
            correlation_strength = random.uniform(0.3, 0.9)
            correlations.append({
                'factor': factor,
                'strength': correlation_strength
            })

        return correlations

    async def _generate_quick_insight(self, category: str, insight_type: str) -> Optional[Dict[str, Any]]:
        """Generate a quick insight for immediate display"""
        try:
            # Create simplified trend data
            trend = {
                'trend_name': category,
                'direction': random.choice(['up', 'stable']),
                'change_percentage': random.uniform(2, 8),
                'volatility': random.uniform(0.1, 0.2),
                'data_points': 30,
                'time_period': '30 days'
            }

            return await self._generate_single_insight(
                trend=trend,
                category=category,
                insight_type=insight_type,
                confidence_threshold=0.7
            )

        except Exception as e:
            logger.error(f"Quick insight generation failed: {e}")
            return None

    def _get_confidence_factors(self, trend: Dict[str, Any]) -> List[str]:
        """Get factors contributing to confidence score"""
        factors = []

        if trend.get('data_points', 0) > 50:
            factors.append("Large dataset")
        if trend.get('consistency', 0) > 0.8:
            factors.append("High consistency")
        if trend.get('significance', 0) > 0.7:
            factors.append("Statistical significance")

        return factors

    def _get_correlation_factors(self, category: str) -> List[str]:
        """Get correlation factors for category"""
        return {
            'Food': ['seasonal_demand', 'input_costs', 'consumer_preferences'],
            'Housing': ['interest_rates', 'supply_demand', 'economic_growth']
        }.get(category, ['market_conditions'])
const cds = require('@sap/cds');
const axios = require('axios');
const fs = require('fs').promises;
const path = require('path');

class CatalogService extends cds.ApplicationService {
    async init() {
        console.log('Initializing CPI Trends Catalog Service...');

        // Connect to Python ML service
        this.pythonServiceUrl = process.env.PYTHON_SERVICE_URL || 'http://localhost:5000';

        // Initialize data loading
        await this.initializeData();

        // Register custom handlers
        this.on('refreshData', this.refreshData.bind(this));
        this.on('generateInsights', this.generateInsights.bind(this));
        this.on('updateRankings', this.updateRankings.bind(this));
        this.on('trainPredictionModel', this.trainPredictionModel.bind(this));
        this.on('getCpiTrends', this.getCpiTrends.bind(this));
        this.on('getAiInsights', this.getAiInsights.bind(this));
        this.on('getRankings', this.getRankings.bind(this));
        this.on('predictTrends', this.predictTrends.bind(this));
        this.on('getCategoryAnalysis', this.getCategoryAnalysis.bind(this));

        // Register event handlers
        this.after('READ', 'CPI_Data', this.enrichCpiData.bind(this));
        this.after('READ', 'Trend_Analysis', this.enrichTrendAnalysis.bind(this));
        this.after('READ', 'AI_Insight', this.enrichAiInsights.bind(this));

        await super.init();
    }

    async initializeData() {
        console.log('Initializing data...');
        try {
            // Load CPI data from CSV
            await this.loadCpiDataFromCsv();

            // Load external data sources
            await this.loadExternalData();

            // Initialize trend analysis
            await this.initializeTrendAnalysis();

            console.log('Data initialization completed');
        } catch (error) {
            console.error('Data initialization failed:', error);
        }
    }

    async loadCpiDataFromCsv() {
        const cpiData = await this.tx(CPI_Data);
        const existingCount = await cpiData.count();

        if (existingCount === 0) {
            console.log('Loading CPI data from CSV...');
            try {
                const csvPath = path.join(__dirname, '../data/CPI_Group_Trend_Refined.csv');
                const csvContent = await fs.readFile(csvPath, 'utf-8');

                // Simple CSV parsing (in production, use proper CSV parser)
                const lines = csvContent.split('\n');
                const headers = lines[0].split(',');

                for (let i = 1; i < lines.length; i++) {
                    const values = lines[i].split(',');
                    if (values.length === headers.length) {
                        const record = {
                            date: new Date(values[0]),
                            subclass: values[1],
                            index: parseFloat(values[2]),
                            category: this.categorizeSubclass(values[1]),
                            subcategory: this.getSubcategory(values[1])
                        };

                        await cpiData.create(record);
                    }
                }

                console.log(`Loaded ${lines.length - 1} CPI records`);
            } catch (error) {
                console.error('Failed to load CPI data:', error);
            }
        }
    }

    async loadExternalData() {
        console.log('Loading external data sources...');

        try {
            // Load Google Trends data
            await this.loadGoogleTrends();

            // Load weather and holiday data
            await this.loadWeatherHolidays();

            // Load social media metrics (mock data for now)
            await this.loadSocialMediaData();

        } catch (error) {
            console.error('Failed to load external data:', error);
        }
    }

    async loadGoogleTrends() {
        const externalData = await this.tx(External_Data);

        const trendFiles = [
            { name: 'cafe_malaysia', category: 'Food', type: 'cafe' },
            { name: 'cuisine_malaysia', category: 'Food', type: 'restaurants' },
            { name: 'restaurant_malaysia', category: 'Food', type: 'restaurants' }
        ];

        for (const file of trendFiles) {
            try {
                const csvPath = path.join(__dirname, `../data/${file.name}.csv`);
                const csvContent = await fs.readFile(csvPath, 'utf-8');

                const lines = csvContent.split('\n');
                for (let i = 1; i < lines.length; i++) {
                    const values = lines[i].split(',');
                    if (values.length >= 2) {
                        await externalData.create({
                            source_name: file.name,
                            source_type: 'search_trends',
                            data_type: 'search_interest',
                            category: file.category,
                            subcategory: file.type,
                            date: new Date(values[0]),
                            value: parseFloat(values[1]),
                            metadata: JSON.stringify({ source: file.name, type: file.type }),
                            relevance_score: 0.8,
                            processing_status: 'processed'
                        });
                    }
                }
            } catch (error) {
                console.warn(`Failed to load ${file.name}:`, error.message);
            }
        }
    }

    async loadWeatherHolidays() {
        const externalData = await this.tx(External_Data);

        try {
            const holidayPath = path.join(__dirname, '../data/malaysia_holidays_2025.csv');
            const holidayContent = await fs.readFile(holidayPath, 'utf-8');

            const lines = holidayContent.split('\n');
            for (let i = 1; i < lines.length; i++) {
                const values = lines[i].split(',');
                if (values.length >= 2) {
                    await externalData.create({
                        source_name: 'malaysia_holidays',
                        source_type: 'holidays',
                        data_type: 'public_holiday',
                        category: 'General',
                        date: new Date(values[0]),
                        value: 1,
                        metadata: JSON.stringify({
                            holiday_name: values[1],
                            type: values[2] || 'public'
                        }),
                        relevance_score: 0.9,
                        processing_status: 'processed'
                    });
                }
            }
        } catch (error) {
            console.warn('Failed to load holiday data:', error.message);
        }
    }

    async loadSocialMediaData() {
        // Mock social media data - in production, integrate with actual APIs
        const externalData = await this.tx(External_Data);

        const socialMetrics = [
            { platform: 'facebook', category: 'Food', subcategory: 'cafe', engagement: 8500 },
            { platform: 'twitter', category: 'Food', subcategory: 'restaurants', engagement: 6200 },
            { platform: 'instagram', category: 'Housing', subcategory: 'urban', engagement: 4300 },
            { platform: 'tiktok', category: 'Food', subcategory: 'delivery', engagement: 9100 }
        ];

        for (const metric of socialMetrics) {
            await externalData.create({
                source_name: metric.platform,
                source_type: 'social_media',
                data_type: 'engagement',
                category: metric.category,
                subcategory: metric.subcategory,
                date: new Date(),
                value: metric.engagement,
                metadata: JSON.stringify({ platform: metric.platform }),
                relevance_score: 0.7,
                processing_status: 'analyzed'
            });
        }
    }

    async initializeTrendAnalysis() {
        console.log('Initializing trend analysis...');

        const trendAnalysis = await this.tx(Trend_Analysis);
        const existingCount = await trendAnalysis.count();

        if (existingCount === 0) {
            // Initialize food trends
            const foodCategories = [
                { category: 'Food', subcategory: 'Cafe & Coffee Shops', keywords: ['cafe malaysia', 'coffee shop', 'specialty coffee', 'local cafe'] },
                { category: 'Food', subcategory: 'Restaurants', keywords: ['restaurant malaysia', 'fine dining', 'local cuisine', 'food delivery'] },
                { category: 'Food', subcategory: 'Street Food & Hawker', keywords: ['street food malaysia', 'hawker centre', 'local food', 'food court'] },
                { category: 'Food', subcategory: 'Healthy & Organic Food', keywords: ['organic food malaysia', 'healthy eating', 'vegetarian', 'plant-based'] },
                { category: 'Food', subcategory: 'Food Delivery Services', keywords: ['food delivery malaysia', 'grabfood', 'foodpanda', 'online food'] }
            ];

            // Initialize housing trends
            const housingCategories = [
                { category: 'Housing', subcategory: 'Urban Locations', keywords: ['kuala lumpur property', 'city centre apartment', 'urban living'] },
                { category: 'Housing', subcategory: 'Suburban Locations', keywords: ['suburban housing', 'family friendly areas', 'outskirts property'] },
                { category: 'Housing', subcategory: 'Modern Architecture', keywords: ['modern house design', 'minimalist home', 'contemporary architecture'] },
                { category: 'Housing', subcategory: 'Traditional Architecture', keywords: ['traditional malay house', 'heritage property', 'vintage design'] },
                { category: 'Housing', subcategory: 'Smart Homes', keywords: ['smart home malaysia', 'iot home', 'automated house', 'digital living'] }
            ];

            const allCategories = [...foodCategories, ...housingCategories];

            for (const cat of allCategories) {
                await trendAnalysis.create({
                    category: cat.category,
                    subcategory: cat.subcategory,
                    trend_type: cat.category.toLowerCase(),
                    keywords: cat.keywords.join(', '),
                    current_value: Math.random() * 100 + 50,
                    previous_value: Math.random() * 100 + 50,
                    change_percentage: (Math.random() - 0.5) * 10,
                    trend_direction: Math.random() > 0.5 ? 'up' : 'down',
                    confidence_level: Math.random() * 0.3 + 0.7,
                    forecast_value: Math.random() * 100 + 50,
                    forecast_confidence: Math.random() * 0.3 + 0.7
                });
            }
        }
    }

    // Custom action handlers
    async refreshData(req) {
        console.log('Refreshing data...');
        try {
            await this.loadCpiDataFromCsv();
            await this.loadExternalData();
            return true;
        } catch (error) {
            console.error('Data refresh failed:', error);
            return false;
        }
    }

    async generateInsights(req) {
        console.log('Generating AI insights...');
        try {
            const response = await axios.post(`${this.pythonServiceUrl}/generate-insights`, {
                category: req.data.category,
                insightType: req.data.insightType
            });

            // Store generated insights in database
            const aiInsights = await this.tx(AI_Insight);

            if (response.data.insights) {
                for (const insight of response.data.insights) {
                    await aiInsights.create({
                        category: req.data.category,
                        insight_type: req.data.insightType,
                        title: insight.title,
                        summary: insight.summary,
                        detailed_explanation: insight.explanation,
                        confidence_score: insight.confidence,
                        severity: insight.severity || 'medium',
                        recommendations: JSON.stringify(insight.recommendations || []),
                        supporting_data: JSON.stringify(insight.data || {}),
                        source_type: 'ai_generated',
                        status: 'active'
                    });
                }
            }

            return `Generated ${response.data.insights?.length || 0} insights`;
        } catch (error) {
            console.error('Insight generation failed:', error);
            return 'Failed to generate insights';
        }
    }

    async updateRankings(req) {
        console.log('Updating rankings...');
        try {
            const response = await axios.post(`${this.pythonServiceUrl}/update-rankings`, {
                category: req.data.category,
                rankingType: req.data.rankingType
            });

            const rankings = await this.tx(Ranking);

            if (response.data.rankings) {
                for (const rank of response.data.rankings) {
                    await rankings.create({
                        category: req.data.category,
                        ranking_type: req.data.rankingType,
                        period: 'monthly',
                        rank_position: rank.rank,
                        item_name: rank.name,
                        item_description: rank.description || '',
                        value: rank.value,
                        change_value: rank.change,
                        change_percentage: rank.changePercent,
                        growth_rate: rank.growth,
                        score: rank.score,
                        keywords: rank.keywords?.join(', ') || '',
                        trend_indicator: rank.trend
                    });
                }
            }

            return true;
        } catch (error) {
            console.error('Ranking update failed:', error);
            return false;
        }
    }

    async trainPredictionModel(req) {
        console.log('Training prediction model...');
        try {
            const response = await axios.post(`${this.pythonServiceUrl}/train-model`, {
                category: req.data.category
            });

            return response.data.success || false;
        } catch (error) {
            console.error('Model training failed:', error);
            return false;
        }
    }

    // Custom function handlers
    async getCpiTrends(req) {
        const { startDate, endDate, categories, includeForecast } = req.data;

        try {
            const cpiData = await this.tx(CPI_Data);

            let query = SELECT.from(CPI_Data)
                .where('date >=', startDate, 'and date <=', endDate);

            if (categories && categories !== 'all') {
                query = query.where('category IN', categories.split(','));
            }

            const results = await query;

            if (includeForecast) {
                // Get predictions from Python service
                const forecastResponse = await axios.get(`${this.pythonServiceUrl}/forecast`, {
                    params: { startDate, endDate, categories }
                });

                // Merge actual data with forecasts
                if (forecastResponse.data.forecasts) {
                    results.forEach(record => {
                        const forecast = forecastResponse.data.forecasts.find(
                            f => f.date === record.date.toISOString().split('T')[0] &&
                                 f.category === record.category
                        );
                        if (forecast) {
                            record.forecast = forecast.value;
                            record.confidence = forecast.confidence;
                        }
                    });
                }
            }

            return results;
        } catch (error) {
            console.error('Failed to get CPI trends:', error);
            return [];
        }
    }

    async getAiInsights(req) {
        const { category, confidence, limit } = req.data;

        try {
            const aiInsights = await this.tx(AI_Insight);

            let query = SELECT.from(AI_Insight);

            if (category && category !== 'all') {
                query = query.where('category =', category);
            }

            if (confidence) {
                query = query.where('confidence_score >=', confidence);
            }

            if (limit) {
                query = query.limit(limit);
            }

            query = query.orderBy('createdAt desc');

            return await query;
        } catch (error) {
            console.error('Failed to get AI insights:', error);
            return [];
        }
    }

    async getRankings(req) {
        const { category, type, period } = req.data;

        try {
            const rankings = await this.tx(Ranking);

            const results = await SELECT.from(Rankings)
                .where('category =', category,
                      'and ranking_type =', type,
                      'and period =', period)
                .orderBy('rank_position asc');

            return results;
        } catch (error) {
            console.error('Failed to get rankings:', error);
            return [];
        }
    }

    async predictTrends(req) {
        const { category, periods, confidenceLevel } = req.data;

        try {
            const response = await axios.get(`${this.pythonServiceUrl}/predict`, {
                params: { category, periods, confidenceLevel }
            });

            return response.data.predictions || [];
        } catch (error) {
            console.error('Failed to predict trends:', error);
            return [];
        }
    }

    async getCategoryAnalysis(req) {
        const { categoryType, subcategories, timeRange } = req.data;

        try {
            const trendAnalysis = await this.tx(Trend_Analysis);

            let query = SELECT.from(Trend_Analysis)
                .where('trend_type =', categoryType);

            if (subcategories && subcategories !== 'all') {
                query = query.where('subcategory IN', subcategories.split(','));
            }

            const results = await query;

            // Add correlation analysis
            for (const result of results) {
                try {
                    const correlationResponse = await axios.get(`${this.pythonServiceUrl}/correlation`, {
                        params: {
                            category: result.category,
                            subcategory: result.subcategory
                        }
                    });

                    result.correlation = correlationResponse.data.correlation || 0;
                } catch (error) {
                    result.correlation = 0;
                }
            }

            return results;
        } catch (error) {
            console.error('Failed to get category analysis:', error);
            return [];
        }
    }

    // Event handlers for data enrichment
    async enrichCpiData(data) {
        if (Array.isArray(data)) {
            for (const record of data) {
                // Add computed fields
                record.categoryFormatted = record.category;
                record.trend = record.index > 100 ? 'above' : 'below';
            }
        }
        return data;
    }

    async enrichTrendAnalysis(data) {
        if (Array.isArray(data)) {
            for (const record of data) {
                // Add trend indicators
                record.trendIndicator = record.change_percentage > 0 ? 'up' : 'down';
                record.significance = Math.abs(record.change_percentage) > 5 ? 'high' : 'medium';
            }
        }
        return data;
    }

    async enrichAiInsights(data) {
        if (Array.isArray(data)) {
            for (const record of data) {
                // Add formatted confidence
                record.confidenceLevel = record.confidence_score > 0.8 ? 'high' :
                                       record.confidence_score > 0.6 ? 'medium' : 'low';

                // Parse JSON fields
                if (record.recommendations) {
                    try {
                        record.recommendationsList = JSON.parse(record.recommendations);
                    } catch {
                        record.recommendationsList = [];
                    }
                }
            }
        }
        return data;
    }

    // Helper methods
    categorizeSubclass(subclass) {
        const foodKeywords = ['food', 'restaurant', 'cafe', 'cuisine', 'dining'];
        const housingKeywords = ['housing', 'property', 'rent', 'accommodation', 'residence'];

        const lowerSubclass = subclass.toLowerCase();

        if (foodKeywords.some(keyword => lowerSubclass.includes(keyword))) {
            return 'Food';
        } else if (housingKeywords.some(keyword => lowerSubclass.includes(keyword))) {
            return 'Housing';
        }

        return 'General';
    }

    getSubcategory(subclass) {
        // Map to defined subcategories
        const mapping = {
            'food away from home': 'Restaurants',
            'food at home': 'Groceries',
            'housing rentals': 'Urban Locations',
            'owner occupied housing': 'Suburban Locations'
        };

        return mapping[subclass] || subclass;
    }
}

module.exports = { CatalogService };
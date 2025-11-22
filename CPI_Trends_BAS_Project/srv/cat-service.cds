using { cpi.trends as my } from '../db/schema';

service CatalogService {
    // Entity Definitions
    @readonly
    entity CPI_Data as projection on my.CPI_Data;

    @readonly
    entity Trend_Analysis as projection on my.Trend_Analysis;

    @readonly
    entity AI_Insight as projection on my.AI_Insight;

    @readonly
    entity Ranking as projection on my.Ranking;

    @readonly
    entity External_Data as projection on my.External_Data;

    @readonly
    entity Prediction as projection on my.Prediction;

    entity User_Preferences as projection on my.User_Preferences;

    // Action Definitions
    @cds.odata.action
    action refreshData(category: String, startDate: Date, endDate: Date) : Boolean;

    @cds.odata.action
    action generateInsights(category: String, insightType: String) : String;

    @cds.odata.action
    action updateRankings(category: String, rankingType: String) : Boolean;

    @cds.odata.action
    action trainPredictionModel(category: String) : Boolean;

    @cds.odata.action
    function getCpiTrends(
        startDate: Date,
        endDate: Date,
        categories: String,
        includeForecast: Boolean
    ) : Array of {
        date: Date,
        category: String,
        subcategory: String,
        value: Decimal,
        forecast: Decimal,
        confidence: Decimal
    };

    @cds.odata.function
    function getAiInsights(
        category: String,
        confidence: Decimal,
        limit: Integer
    ) : Array of {
        id: UUID,
        title: String,
        summary: String,
        confidence: Decimal,
        category: String,
        severity: String
    };

    @cds.odata.function
    function getRankings(
        category: String,
        type: String,
        period: String
    ) : Array of {
        rank: Integer,
        name: String,
        value: Decimal,
        change: Decimal,
        growth: Decimal,
        trend: String
    };

    @cds.odata.function
    function predictTrends(
        category: String,
        periods: Integer,
        confidenceLevel: Decimal
    ) : Array of {
        date: Date,
        predicted: Decimal,
        confidence: Decimal,
        lowerBound: Decimal,
        upperBound: Decimal
    };

    @cds.odata.function
    function getCategoryAnalysis(
        categoryType: String,
        subcategories: String,
        timeRange: String
    ) : Array of {
        subcategory: String,
        currentValue: Decimal,
        change: Decimal,
        trend: String,
        keywords: String,
        correlation: Decimal
    };
}

// Service Annotations
annotate CatalogService with @((
    openapi: {
        info: {
            title: 'CPI Trends Analysis API',
            version: '1.0.0',
            description: 'API for CPI trends analysis with AI insights and predictions'
        },
        servers: [{
            url: 'https://cpi-trends-app.cfapps.*.hana.ondemand.com',
            description: 'Production Server'
        }]
    }
));

annotate CatalogService.CPI_Data with @(
    UI: {
        HeaderInfo: {
            TypeName: 'CPI Data',
            TypeNamePlural: 'CPI Data Points',
            Title: '{category} - {subcategory}'
        },
        Identification: [{ Value: date }, { Value: category }, { Value: index }]
    }
);

annotate CatalogService.Trend_Analysis with @(
    UI: {
        HeaderInfo: {
            TypeName: 'Trend Analysis',
            TypeNamePlural: 'Trend Analysis',
            Title: '{category} Trends'
        },
        Identification: [{ Value: category }, { Value: subcategory }, { Value: change_percentage }],
        LineItem: [
            { Value: category },
            { Value: subcategory },
            { Value: current_value },
            { Value: change_percentage, Criticality: { Path: 'change_percentage', Values: [{Low: -1}, {High: 1}] } },
            { Value: trend_direction }
        ]
    }
);

annotate CatalogService.AI_Insight with @(
    UI: {
        HeaderInfo: {
            TypeName: 'AI Insight',
            TypeNamePlural: 'AI Insights',
            Title: '{title}'
        },
        Identification: [{ Value: title }, { Value: category }, { Value: confidence_score }],
        LineItem: [
            { Value: title },
            { Value: category },
            { Value: insight_type },
            { Value: confidence_score },
            { Value: severity }
        ],
        FieldGroup: [{
            Label: 'Summary',
            Data: [{ Value: summary }]
        }]
    }
);

annotate CatalogService.Ranking with @(
    UI: {
        HeaderInfo: {
            TypeName: 'Ranking',
            TypeNamePlural: 'Rankings',
            Title: '{item_name}'
        },
        Identification: [{ Value: rank_position }, { Value: item_name }, { Value: category }],
        LineItem: [
            { Value: rank_position },
            { Value: item_name },
            { Value: value },
            { Value: change_percentage },
            { Value: trend_indicator }
        ]
    }
);
namespace cpi.trends;

// -----------------------------------
// Core CPI Data Model
// -----------------------------------

entity CPI_Data : managed {
    key ID            : UUID;
    date            : Date;
    subclass        : String(100);
    index           : Decimal(10, 2);
    category        : String(50);
    subcategory     : String(50);
    region          : String(50);
    source          : String(100);
    createdAt       : Timestamp;
    modifiedAt      : Timestamp;
}

// -----------------------------------
// Trend Analysis Model
// -----------------------------------

entity Trend_Analysis : managed {
    key ID                : UUID;
    category             : String(50);
    subcategory          : String(50);
    trend_type           : String(20);  // 'food', 'housing'
    keywords             : String(500);
    current_value        : Decimal(15, 2);
    previous_value       : Decimal(15, 2);
    change_percentage    : Decimal(10, 4);
    trend_direction      : String(10);  // 'up', 'down', 'stable'
    confidence_level     : Decimal(5, 4);
    forecast_value       : Decimal(15, 2);
    forecast_confidence  : Decimal(5, 4);
    last_updated         : Timestamp;
    createdAt            : Timestamp;
    modifiedAt           : Timestamp;
}

// -----------------------------------
// AI Insights Model
// -----------------------------------

entity AI_Insight : managed {
    key ID                : UUID;
    category             : String(50);
    insight_type         : String(30);  // 'trend_analysis', 'prediction', 'recommendation'
    title                : String(200);
    summary              : String(1000);
    detailed_explanation : LargeString;
    confidence_score     : Decimal(5, 4);
    severity             : String(20);  // 'low', 'medium', 'high'
    recommendations      : LargeString;
    supporting_data      : LargeString;
    source_type          : String(30);
    trend_correlations   : String(500);
    created_by           : String(100);
    status               : String(20);  // 'active', 'archived', 'pending'
    valid_from           : Date;
    valid_to             : Date;
    createdAt            : Timestamp;
    modifiedAt           : Timestamp;
}

// -----------------------------------
// Rankings Model
// -----------------------------------

entity Ranking : managed {
    key ID                : UUID;
    category             : String(50);
    ranking_type         : String(30);  // 'growth', 'popularity', 'value'
    period               : String(20);  // 'monthly', 'quarterly', 'yearly'
    rank_position        : Integer;
    item_name            : String(100);
    item_description     : String(500);
    value                : Decimal(15, 2);
    change_value         : Decimal(15, 2);
    change_percentage    : Decimal(10, 4);
    growth_rate          : Decimal(10, 4);
    score                : Decimal(10, 4);
    keywords             : String(500);
    market_share         : Decimal(5, 4);
    trend_indicator      : String(10);
    last_updated         : Timestamp;
    createdAt            : Timestamp;
    modifiedAt           : Timestamp;
}

// -----------------------------------
// External Data Sources Model
// -----------------------------------

entity External_Data : managed {
    key ID                : UUID;
    source_name          : String(100);
    source_type          : String(30);  // 'social_media', 'search_trends', 'weather', 'holidays'
    data_type            : String(50);
    category             : String(50);
    subcategory          : String(50);
    date                 : Date;
    value                : Decimal(15, 2);
    metadata             : LargeString;
    relevance_score      : Decimal(5, 4);
    processing_status    : String(20);  // 'raw', 'processed', 'analyzed'
    correlation_score    : Decimal(5, 4);
    last_updated         : Timestamp;
    createdAt            : Timestamp;
    modifiedAt           : Timestamp;
}

// -----------------------------------
// Predictions Model
// -----------------------------------

entity Prediction : managed {
    key ID                : UUID;
    category             : String(50);
    subcategory          : String(50);
    prediction_date      : Date;
    predicted_value      : Decimal(15, 2);
    confidence_lower     : Decimal(15, 2);
    confidence_upper     : Decimal(15, 2);
    confidence_level     : Decimal(5, 4);
    model_version        : String(20);
    model_accuracy       : Decimal(5, 4);
    training_data_period : String(50);
    external_factors     : LargeString;
    prediction_type      : String(30);
    status               : String(20);  // 'active', 'deprecated', 'testing'
    createdAt            : Timestamp;
    modifiedAt           : Timestamp;
}

// -----------------------------------
// User Preferences Model
// -----------------------------------

entity User_Preferences : managed {
    key ID                : UUID;
    user_id              : String(100);
    preferred_categories : String(200);
    favorite_subcategories : String(500);
    chart_preferences    : LargeString;
    notification_settings : LargeString;
    language             : String(10);
    timezone             : String(50);
    default_time_range   : String(20);
    theme                : String(20);
    last_login           : Timestamp;
    createdAt            : Timestamp;
    modifiedAt           : Timestamp;
}

// -----------------------------------
// Data Quality Metrics
// -----------------------------------

entity Data_Quality : managed {
    key ID                : UUID;
    source_table         : String(100);
    record_count         : Integer;
    null_count           : Integer;
    duplicate_count      : Integer;
    validity_score       : Decimal(5, 4);
    completeness_score   : Decimal(5, 4);
    accuracy_score       : Decimal(5, 4);
    timeliness_score     : Decimal(5, 4);
    overall_score        : Decimal(5, 4);
    issues_found         : LargeString;
    last_checked         : Timestamp;
    createdAt            : Timestamp;
    modifiedAt           : Timestamp;
}

// -----------------------------------
// Context Model
// -----------------------------------

using {cpi.trends as my} from '../db/schema';

service CatalogService {
    // CPI Data Services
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

    @readonly
    entity User_Preferences as projection on my.User_Preferences;

    @readonly
    entity Data_Quality as projection on my.Data_Quality;

    // Custom Functions
    @cds.odata.skip
    function getCpiTrends(startDate: Date, endDate: Date, categories: String) : Array of {
        date: Date,
        category: String,
        subcategory: String,
        value: Decimal,
        forecast: Decimal
    };

    @cds.odata.skip
    function getAiInsights(category: String, confidence: Decimal) : Array of {
        id: UUID,
        title: String,
        summary: String,
        confidence: Decimal,
        category: String
    };

    @cds.odata.skip
    function getRankings(category: String, type: String) : Array of {
        rank: Integer,
        name: String,
        value: Decimal,
        change: Decimal,
        growth: Decimal
    };

    @cds.odata.skip
    function predictTrends(category: String, periods: Integer) : Array of {
        date: Date,
        predicted: Decimal,
        confidence: Decimal
    };
}
# CPI Trends & Insights Application

A comprehensive full-stack application for Consumer Price Index (CPI) trend analysis with AI-powered insights, predictions, and real-time data visualization built entirely within SAP Business Application Studio (BAS).

## 🚀 Features

### Core Functionality
- **CPI Trend Display**: Interactive charts with historical data and forecasting
- **Category Analysis**: Deep dive into Food and Housing categories with subcategory analysis
- **AI Insights**: Machine learning-powered insights and recommendations
- **Trend Explanations**: Understanding of why trends are changing
- **Top 5 Rankings**: Dynamic rankings with growth indicators

### Technical Features
- **Real-time Data Processing**: Automated data ingestion from multiple sources
- **Predictive Analytics**: Prophet-based time series forecasting
- **Social Media Integration**: Facebook, Twitter, Instagram, TikTok trend analysis
- **External Data Integration**: Weather, holidays, Google Trends
- **Responsive Design**: Mobile-first UI5/Fiori interface
- **Multi-language Support**: Internationalization ready

## 🏗️ Architecture

### Backend (CAP + Python)
- **SAP CAP (Cloud Application Programming Model)**:
  - OData V4 services
  - HANA Cloud database integration
  - Authentication and authorization
  - Business logic and data models

- **Python ML Service**:
  - Prophet time series forecasting
  - AI insight generation
  - External API integrations
  - Data processing pipelines

### Frontend (SAP UI5/Fiori)
- **Modern UI5 Controls**: Charts, tables, cards, and interactive elements
- **Responsive Design**: Adaptive layout for all device sizes
- **Navigation**: Single-page app with flexible routing
- **Real-time Updates**: Live data refresh capabilities

## 📊 Data Sources

### Primary Data
- **CPI Data**: Historical Consumer Price Index data (CSV)
- **Category Trends**: Food and Housing specific trend data
- **External Factors**: Weather, holidays, economic indicators

### Social Media & Search Trends
- **Google Trends**: Search interest patterns
- **Facebook API**: Page metrics and engagement data
- **Twitter API**: Tweet volume and sentiment analysis
- **Instagram Data**: Post engagement and hashtag trends
- **TikTok Metrics**: Video views and trending content

### External Datasets
1. **Facebook Metrics**: Social media engagement patterns
2. **Twitter Engagement**: Tweet sentiment and volume
3. **YouTube/TikTok Trends**: Video performance metrics
4. **Instagram Trends**: Visual content engagement
5. **Google Trends**: Search interest data
6. **Weather Data**: Malaysia weather patterns
7. **Holiday Data**: Malaysian public holidays

## 🛠️ Technology Stack

### Backend
- **Runtime**: SAP CAP (Node.js)
- **Database**: SAP HANA Cloud
- **ML Framework**: Prophet, scikit-learn
- **API**: FastAPI (Python)
- **Authentication**: SAP XSUAA

### Frontend
- **Framework**: SAP UI5
- **Library**: Fiori Elements
- **Charts**: SAP Viz Controls
- **Language**: JavaScript, XML Views

### DevOps
- **Platform**: SAP Business Application Studio
- **Deployment: SAP Cloud Foundry
- **Build Tool**: MTA (Multi-Target Application)
- **CI/CD**: SAP Continuous Delivery and Automation

## 📁 Project Structure

```
CPI_Trends_BAS_Project/
├── app/                           # Frontend UI5 Application
│   └── cpi-trends/
│       ├── controller/            # UI5 Controllers
│       ├── view/                  # UI5 XML Views
│       ├── i18n/                  # Internationalization
│       ├── css/                   # Styling
│       └── manifest.json          # Application Configuration
├── srv/                           # CAP Backend Services
│   ├── cat-service.cds           # Service Definitions
│   └── server.js                 # Server Implementation
├── db/                           # Database Models
│   └── schema.cds                # CDS Data Models
├── python/                       # Python ML Service
│   ├── models/                   # ML Models
│   │   ├── prophet_model.py      # Prophet Forecasting
│   │   ├── ai_insights.py        # AI Insight Generation
│   │   └── rankings.py           # Ranking Analysis
│   ├── services/                 # Business Services
│   │   ├── data_processor.py     # Data Processing
│   │   ├── external_apis.py      # External API Integration
│   │   └── correlation.py        # Correlation Analysis
│   ├── main.py                   # FastAPI Main Application
│   └── requirements.txt          # Python Dependencies
├── data/                         # Data Storage
│   ├── raw/                      # Raw Data Files
│   ├── processed/                # Processed Data
│   └── external/                 # External Data
├── approuter/                    # Application Router
├── mta.yaml                      # MTA Deployment Descriptor
├── package.json                  # Node.js Configuration
├── .cdsrc.json                   # CAP Configuration
└── xs-security.json              # Security Configuration
```

## 🚀 Getting Started

### Prerequisites
- SAP Business Application Studio
- SAP HANA Cloud instance
- API keys for external services (optional)

### Installation & Setup

1. **Clone the Project**
   ```bash
   # In BAS Terminal
   git clone <repository-url>
   cd CPI_Trends_BAS_Project
   ```

2. **Install Dependencies**
   ```bash
   # Install Node.js dependencies
   npm install

   # Install Python dependencies
   cd python
   pip install -r requirements.txt
   cd ..
   ```

3. **Configure Environment**
   ```bash
   # Set up environment variables
   cp .env.example .env
   # Edit .env with your API keys and configurations
   ```

4. **Initialize Database**
   ```bash
   # Deploy CDS to HANA
   cds deploy --to hana:shared
   ```

5. **Start Development Services**
   ```bash
   # Start CAP server (in separate terminal)
   cds watch

   # Start Python ML service (in separate terminal)
   cd python
   python main.py
   ```

6. **Access Application**
   - CAP Service: http://localhost:4004
   - Python ML Service: http://localhost:5000
   - UI5 Application: http://localhost:4004/cpi-trends

## 📱 Usage Guide

### Dashboard Navigation
1. **Home Dashboard**: Overview of CPI trends and insights
2. **CPI Trends**: Detailed trend analysis with forecasting
3. **Category Analysis**: Deep dive into specific categories
4. **AI Insights**: Machine learning-generated insights
5. **Rankings**: Top performing categories and trends

### Key Features

#### Data Filtering
- **Time Range Selection**: Choose from predefined periods or custom ranges
- **Category Filters**: Filter by Food, Housing, or specific subcategories
- **Forecast Toggle**: Enable/disable forecasting visualization

#### Interactions
- **Chart Zoom**: Zoom into specific time periods
- **Data Export**: Export data to Excel or PDF
- **Real-time Updates**: Live data refresh capabilities
- **Insight Details**: Click on insights for detailed explanations

#### Personalization
- **Custom Views**: Save frequently used filter combinations
- **Alert Settings**: Configure notifications for significant trend changes
- **Language Support**: Switch between supported languages

## 🔧 Configuration

### API Keys Setup
Create `config/api_keys.json`:
```json
{
  "google_trends_api_key": "your-google-trends-key",
  "twitter_bearer_token": "your-twitter-token",
  "facebook_access_token": "your-facebook-token",
  "instagram_access_token": "your-instagram-token",
  "tiktok_api_key": "your-tiktok-key",
  "weather_api_key": "your-weather-key",
  "openai_api_key": "your-openai-key"
}
```

### Environment Variables
Create `.env` file:
```bash
# Database Configuration
HANA_SERVICE=cpi-trends-db
HANA_SCHEMA=CPI_TRENDS

# Python Service
PYTHON_SERVICE_URL=http://localhost:5000

# Authentication
XSUAA_APP_NAME=cpi-trends-app

# External Services
EXTERNAL_API_TIMEOUT=30000
DATA_REFRESH_INTERVAL=900000
```

## 🧪 Testing

### Unit Tests
```bash
# Run backend tests
npm test

# Run Python tests
cd python
pytest
```

### Integration Tests
```bash
# Run CAP integration tests
npm run test:integration

# Test API endpoints
npm run test:api
```

### UI Tests
```bash
# Run UI5 tests
npm run test:ui5

# Run end-to-end tests
npm run test:e2e
```

## 📦 Deployment

### Build for Production
```bash
# Build MTA archive
npm run build

# This creates mta_archives/cpi-trends-app_1.0.0.mtar
```

### Deploy to SAP Cloud Foundry
```bash
# Login to CF
cf login

# Deploy MTA
cf deploy mta_archives/cpi-trends-app_1.0.0.mtar
```

### Environment-Specific Configuration
- **Development**: Local BAS with HANA Cloud trial
- **Testing**: SAP Cloud Foundry test space
- **Production**: SAP Cloud Foundry production space

## 📊 Performance Optimization

### Backend Optimization
- **Database Indexing**: Optimized queries with proper indexes
- **Caching Strategy**: Redis caching for frequently accessed data
- **Batch Processing**: Efficient data processing pipelines
- **API Rate Limiting**: Protection against API abuse

### Frontend Optimization
- **Lazy Loading**: Components load data as needed
- **Data Compression**: Gzip compression for API responses
- **Caching**: Browser and CDN caching strategies
- **Code Splitting**: Optimized JavaScript bundles

## 🔍 Monitoring & Logging

### Application Monitoring
- **SAP Cloud Platform Monitoring**: Real-time performance metrics
- **Custom Dashboards**: KPI tracking and alerting
- **Error Tracking**: Comprehensive error logging and analysis

### Logging Strategy
- **Structured Logging**: JSON-based log format
- **Log Levels**: Debug, Info, Warning, Error levels
- **Log Aggregation**: Centralized log management
- **Performance Metrics**: Request timing and resource usage

## 🔒 Security

### Authentication & Authorization
- **SAP XSUAA**: OAuth 2.0-based authentication
- **Role-Based Access**: Viewer, Analyst, Administrator roles
- **API Security**: JWT token-based API access
- **Data Privacy**: GDPR-compliant data handling

### Network Security
- **HTTPS Only**: Encrypted communication
- **CORS Configuration**: Cross-origin resource sharing
- **API Rate Limiting**: Protection against DoS attacks
- **Input Validation**: Sanitization of user inputs

## 📈 Scalability

### Horizontal Scaling
- **Multiple Instances**: Scale backend services
- **Database Scaling**: HANA Cloud scaling options
- **Load Balancing**: Traffic distribution across instances

### Vertical Scaling
- **Resource Allocation**: Dynamic resource management
- **Memory Optimization**: Efficient memory usage
- **CPU Optimization**: Balanced processing distribution

## 🤝 Contributing

### Development Guidelines
1. **Code Style**: Follow ESLint and PEP8 standards
2. **Testing**: Write unit and integration tests
3. **Documentation**: Update README and inline comments
4. **Code Review**: Pull request review process

### Branch Strategy
- **main**: Production-ready code
- **develop**: Integration branch
- **feature/***: Feature development branches
- **hotfix/***: Critical bug fixes

## 📄 License

This project is licensed under the SAP License - see the LICENSE file for details.

## 📞 Support

### Documentation
- **API Documentation**: Available at `/api/docs`
- **User Guide**: Comprehensive usage documentation
- **Technical Documentation**: Architecture and development guides

### Contact
- **Development Team**: cpi-trends-support@sap.com
- **Issues**: Report via SAP Support Portal
- **Community**: SAP Community questions

---

**Note**: This is a demonstration project for SAP Business Application Studio. Some features use mock data for demonstration purposes.
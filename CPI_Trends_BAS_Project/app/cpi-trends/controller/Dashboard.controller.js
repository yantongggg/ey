sap.ui.define([
    "sap/ui/core/mvc/Controller",
    "sap/ui/model/json/JSONModel",
    "sap/m/MessageToast",
    "sap/m/MessageBox",
    "sap/ui/core/Fragment",
    "sap/ui/export/SpreadSheet"
], function(Controller, JSONModel, MessageToast, MessageBox, Fragment, SpreadSheet) {
    "use strict";

    return Controller.extend("cpi.trends.app.controller.Dashboard", {
        onInit: function() {
            this._initializeLocalModels();
            this._loadDashboardData();
        },

        _initializeLocalModels: function() {
            // Local model for chart data
            var oChartDataModel = new JSONModel({
                cpiTrendDataSet: [],
                categoryDataSet: [],
                recentInsights: [],
                foodRankings: [],
                housingRankings: []
            });
            this.getView().setModel(oChartDataModel, "local");

            // Load mock data for demo
            this._loadMockData();
        },

        _loadMockData: function() {
            var oLocalModel = this.getView().getModel("local");

            // Generate CPI trend data
            var aCpiData = this._generateCpiTrendData();
            oLocalModel.setProperty("/cpiTrendDataSet", aCpiData);

            // Generate category distribution data
            var aCategoryData = [
                { category: "Food", value: 35 },
                { category: "Housing", value: 40 },
                { category: "Transport", value: 15 },
                { category: "Utilities", value: 10 }
            ];
            oLocalModel.setProperty("/categoryDataSet", aCategoryData);

            // Generate recent insights
            var aInsights = [
                {
                    title: "Rising Food Delivery Costs Impact Consumer Behavior",
                    summary: "Analysis shows a 12.5% increase in food delivery services affecting overall CPI trends",
                    severity: "medium",
                    confidence: 0.85,
                    id: "insight_001"
                },
                {
                    title: "Urban Housing Prices Accelerate Beyond Predictions",
                    summary: "Urban property values showing 5.8% monthly growth, exceeding forecast models",
                    severity: "high",
                    confidence: 0.92,
                    id: "insight_002"
                },
                {
                    title: "Smart Home Technology Adoption Driving Housing Sector Growth",
                    summary: "IoT home integration showing 15.2% growth in demand and pricing across major cities",
                    severity: "low",
                    confidence: 0.78,
                    id: "insight_003"
                }
            ];
            oLocalModel.setProperty("/recentInsights", aInsights);

            // Generate rankings data
            oLocalModel.setProperty("/foodRankings", [
                {
                    rank_position: 1,
                    item_name: "Food Delivery Services",
                    value: 145.2,
                    change_percentage: 12.5,
                    keywords: "food delivery, grabfood, foodpanda, online ordering"
                },
                {
                    rank_position: 2,
                    item_name: "Cafe & Coffee Shops",
                    value: 138.7,
                    change_percentage: 8.3,
                    keywords: "cafe malaysia, coffee shop, specialty coffee"
                },
                {
                    rank_position: 3,
                    item_name: "Healthy & Organic Food",
                    value: 132.1,
                    change_percentage: 6.2,
                    keywords: "organic food, healthy eating, vegetarian"
                }
            ]);

            oLocalModel.setProperty("/housingRankings", [
                {
                    rank_position: 1,
                    item_name: "Urban Locations",
                    value: 158.6,
                    change_percentage: 5.8,
                    keywords: "kuala lumpur property, city centre apartment"
                },
                {
                    rank_position: 2,
                    item_name: "Smart Homes",
                    value: 146.3,
                    change_percentage: 15.2,
                    keywords: "smart home malaysia, iot home, automation"
                },
                {
                    rank_position: 3,
                    item_name: "Suburban Locations",
                    value: 141.8,
                    change_percentage: 4.1,
                    keywords: "suburban housing, family friendly areas"
                }
            ]);
        },

        _generateCpiTrendData: function() {
            var aData = [];
            var startDate = new Date();
            startDate.setMonth(startDate.getMonth() - 6);

            for (var i = 0; i < 180; i++) {
                var date = new Date(startDate);
                date.setDate(date.getDate() + i);

                // Generate realistic CPI values with trend and seasonality
                var baseValue = 124.5;
                var trend = (i / 180) * 2; // Slight upward trend
                var seasonal = Math.sin((i / 30) * 2 * Math.PI) * 3; // Seasonal variation
                var noise = (Math.random() - 0.5) * 2; // Random noise
                var value = baseValue + trend + seasonal + noise;

                // Add forecast data for last 30 days
                var type = i < 150 ? "Historical" : "Forecast";
                if (type === "Forecast") {
                    value = value + (Math.random() - 0.5) * 4; // More uncertainty in forecast
                }

                aData.push({
                    date: date.toISOString().split('T')[0],
                    value: Math.round(value * 10) / 10,
                    type: type
                });
            }

            return aData;
        },

        _loadDashboardData: function() {
            // In a real implementation, this would call the backend services
            // For demo purposes, we're using mock data
            var oDashboardModel = this.getView().getModel("dashboard");
            oDashboardModel.setProperty("/loading", true);

            setTimeout(function() {
                oDashboardModel.setProperty("/loading", false);
                oDashboardModel.setProperty("/lastUpdated", new Date());
            }, 1000);
        },

        // Navigation methods
        onNavigateToCPITrends: function() {
            this.getRouter().navTo("cpiTrends");
        },

        onNavigateToCategoryAnalysis: function() {
            this.getRouter().navTo("categoryAnalysis");
        },

        onNavigateToAIInsights: function() {
            this.getRouter().navTo("aiInsights");
        },

        onNavigateToRankings: function() {
            this.getRouter().navTo("rankings");
        },

        // Action handlers
        onRefreshData: function() {
            var oDashboardModel = this.getView().getModel("dashboard");
            oDashboardModel.setProperty("/loading", true);

            // Simulate data refresh
            setTimeout(function() {
                oDashboardModel.setProperty("/loading", false);
                oDashboardModel.setProperty("/lastUpdated", new Date());
                MessageToast.show("Data refreshed successfully");
                this._loadMockData(); // Reload with new mock data
            }.bind(this), 2000);
        },

        onGenerateInsights: function() {
            MessageToast.show("Generating AI insights...");

            // In a real implementation, this would call the AI service
            setTimeout(function() {
                MessageToast.show("New insights generated successfully");
                this._loadMockData(); // Reload with new insights
            }.bind(this), 3000);
        },

        onSettings: function() {
            // Open settings dialog
            if (!this._pSettingsDialog) {
                this._pSettingsDialog = Fragment.load({
                    name: "cpi.trends.app.fragment.Settings",
                    controller: this
                }).then(function(oDialog) {
                    this.getView().addDependent(oDialog);
                    return oDialog;
                }.bind(this));
            }

            this._pSettingsDialog.then(function(oDialog) {
                oDialog.open();
            });
        },

        // List item press handlers
        onInsightPress: function(oEvent) {
            var oItem = oEvent.getSource();
            var oContext = oItem.getBindingContext("local");
            var sInsightId = oContext.getProperty("id");

            this.getRouter().navTo("insightDetail", {
                insightId: sInsightId
            });
        },

        onRankingPress: function(oEvent) {
            var oItem = oEvent.getSource();
            var oContext = oItem.getBindingContext("local");
            var sCategory = oContext.getProperty("item_name");

            MessageToast.show("Selected: " + sCategory);
        },

        // Footer actions
        onExportData: function() {
            var oLocalModel = this.getView().getModel("local");
            var aCpiData = oLocalModel.getProperty("/cpiTrendDataSet");
            var aInsights = oLocalModel.getProperty("/recentInsights");

            var aExportData = [];

            // Add CPI data
            aCpiData.forEach(function(oRecord) {
                aExportData.push({
                    Type: "CPI Data",
                    Date: oRecord.date,
                    Value: oRecord.value,
                    Category: oRecord.type
                });
            });

            // Add insights
            aInsights.forEach(function(oRecord) {
                aExportData.push({
                    Type: "Insight",
                    Title: oRecord.title,
                    Summary: oRecord.summary,
                    Confidence: oRecord.confidence,
                    Severity: oRecord.severity
                });
            });

            var oSettings = {
                workbook: {
                    columns: [
                        { label: "Type", property: "Type" },
                        { label: "Date/Title", property: "Date" },
                        { label: "Value/Summary", property: "Value" },
                        { label: "Category", property: "Category" }
                    ]
                },
                dataSource: aExportData,
                fileName: "CPI_Trends_Export_" + new Date().toISOString().split('T')[0]
            };

            var oSheet = new SpreadSheet(oSettings);
            oSheet.build()
                .then(function() {
                    MessageToast.show("Data exported successfully");
                })
                .catch(function() {
                    MessageBox.error("Failed to export data");
                });
        },

        onShare: function() {
            // Implement sharing functionality
            if (navigator.share) {
                navigator.share({
                    title: "CPI Trends Dashboard",
                    text: "Check out the latest CPI trends and insights",
                    url: window.location.href
                }).then(function() {
                    MessageToast.show("Content shared successfully");
                }).catch(function() {
                    // User cancelled sharing
                });
            } else {
                // Fallback - copy to clipboard
                this._copyToClipboard(window.location.href);
            }
        },

        _copyToClipboard: function(sText) {
            var oInput = document.createElement("input");
            oInput.value = sText;
            document.body.appendChild(oInput);
            oInput.select();
            document.execCommand("copy");
            document.body.removeChild(oInput);
            MessageToast.show("Link copied to clipboard");
        },

        // Formatter functions
        formatTrendColor: function(sTrend) {
            return sTrend === "up" ? "Good" : sTrend === "down" ? "Error" : "Neutral";
        },

        formatTrendIcon: function(sTrend) {
            return sTrend === "up" ? "sap-icon://trending-up" :
                   sTrend === "down" ? "sap-icon://trending-down" : "sap-icon://equal";
        },

        formatChangeColor: function(fChange) {
            if (fChange > 0) return "Good";
            if (fChange < 0) return "Error";
            return "Neutral";
        },

        formatSeverityIcon: function(sSeverity) {
            switch (sSeverity) {
                case "high": return "sap-icon://error";
                case "medium": return "sap-icon://warning";
                case "low": return "sap-icon://information";
                default: return "sap-icon://information";
            }
        },

        formatRankingIcon: function(iRank) {
            switch (iRank) {
                case 1: return "sap-icon://medal";
                case 2: return "sap-icon://medal";
                case 3: return "sap-icon://medal";
                default: return "sap-icon://ranking";
            }
        },

        formatChangeState: function(fChange) {
            if (fChange > 0) return "Success";
            if (fChange < 0) return "Error";
            return "None";
        },

        formatKeywords: function(sKeywords) {
            return sKeywords ? sKeywords.split(",").map(function(keyword) {
                return keyword.trim();
            }) : [];
        },

        // Utility methods
        getRouter: function() {
            return this.getOwnerComponent().getRouter();
        },

        getModel: function(sName) {
            return this.getView().getModel(sName);
        }
    });
});
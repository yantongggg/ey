sap.ui.define([
    "sap/ui/core/mvc/Controller",
    "sap/m/MessageToast",
    "sap/ui/core/Fragment"
], function(Controller, MessageToast, Fragment) {
    "use strict";

    return Controller.extend("cpi.trends.app.controller.App", {
        onInit: function() {
            // Initialize application
            this._initializeModels();
            this._setupEventListeners();

            // Load initial data
            this._loadInitialData();
        },

        _initializeModels: function() {
            // Dashboard model for UI state
            var oDashboardModel = new sap.ui.model.json.JSONModel({
                currentCPI: 124.5,
                cpiTrend: "up",
                monthlyChange: 0.8,
                insightsCount: 12,
                topGrowthCategory: "Smart Homes",
                topGrowthValue: 15.2,
                lastUpdated: new Date(),
                loading: false
            });
            this.getView().setModel(oDashboardModel, "dashboard");
        },

        _setupEventListeners: function() {
            // Listen for online/offline events
            document.addEventListener('online', this._onNetworkOnline.bind(this));
            document.addEventListener('offline', this._onNetworkOffline.bind(this));
        },

        _loadInitialData: function() {
            var oDashboardModel = this.getView().getModel("dashboard");
            oDashboardModel.setProperty("/loading", true);

            // Load dashboard data
            this._loadDashboardData()
                .then(function() {
                    oDashboardModel.setProperty("/loading", false);
                })
                .catch(function() {
                    oDashboardModel.setProperty("/loading", false);
                    MessageToast.show("Failed to load initial data");
                });
        },

        _loadDashboardData: function() {
            var oModel = this.getView().getModel();
            var oDashboardModel = this.getView().getModel("dashboard");

            // Load CPI trend data
            return Promise.all([
                this._loadCpiTrends(),
                this._loadRecentInsights(),
                this._loadTopRankings()
            ]).then(function(aResults) {
                // Update dashboard model with results
                var oCpiData = aResults[0];
                var oInsights = aResults[1];
                var oRankings = aResults[2];

                if (oCpiData && oCpiData.length > 0) {
                    var latestCPI = oCpiData[oCpiData.length - 1];
                    oDashboardModel.setProperty("/currentCPI", latestCPI.value);

                    if (oCpiData.length > 1) {
                        var previousCPI = oCpiData[oCpiData.length - 2];
                        var change = ((latestCPI.value - previousCPI.value) / previousCPI.value) * 100;
                        oDashboardModel.setProperty("/monthlyChange", change);
                        oDashboardModel.setProperty("/cpiTrend", change > 0 ? "up" : "down");
                    }
                }

                oDashboardModel.setProperty("/insightsCount", oInsights ? oInsights.length : 0);

                // Update last updated time
                oDashboardModel.setProperty("/lastUpdated", new Date());
            });
        },

        _loadCpiTrends: function() {
            return new Promise(function(resolve) {
                // In a real implementation, this would call the OData service
                // For demo purposes, return mock data
                var mockData = this._generateMockCpiData();
                resolve(mockData);
            }.bind(this));
        },

        _loadRecentInsights: function() {
            return new Promise(function(resolve) {
                // In a real implementation, this would call the AI insights service
                var mockInsights = this._generateMockInsights();
                resolve(mockInsights);
            }.bind(this));
        },

        _loadTopRankings: function() {
            return new Promise(function(resolve) {
                // In a real implementation, this would call the rankings service
                var mockRankings = this._generateMockRankings();
                resolve(mockRankings);
            }.bind(this));
        },

        _generateMockCpiData: function() {
            var aData = [];
            var startDate = new Date();
            startDate.setMonth(startDate.getMonth() - 12);

            for (var i = 0; i < 365; i++) {
                var date = new Date(startDate);
                date.setDate(date.getDate() + i);

                aData.push({
                    date: date.toISOString().split('T')[0],
                    value: 120 + Math.sin(i / 30) * 5 + Math.random() * 2,
                    type: "Historical"
                });
            }

            return aData;
        },

        _generateMockInsights: function() {
            return [
                {
                    id: "insight_001",
                    title: "Rising Food Delivery Costs Impact Consumer Behavior",
                    summary: "Analysis shows a 12.5% increase in food delivery services affecting overall CPI.",
                    severity: "medium",
                    confidence: 0.85
                },
                {
                    id: "insight_002",
                    title: "Urban Housing Prices Accelerate Beyond Predictions",
                    summary: "Urban property values showing 5.8% monthly growth, exceeding forecast models.",
                    severity: "high",
                    confidence: 0.92
                },
                {
                    id: "insight_003",
                    title: "Smart Home Technology Adoption Driving Housing Sector Growth",
                    summary: "IoT home integration showing 15.2% growth in demand and pricing.",
                    severity: "low",
                    confidence: 0.78
                }
            ];
        },

        _generateMockRankings: function() {
            return {
                food: [
                    {
                        rank_position: 1,
                        item_name: "Food Delivery Services",
                        value: 145.2,
                        change_percentage: 12.5,
                        keywords: "food delivery, grabfood, foodpanda"
                    },
                    {
                        rank_position: 2,
                        item_name: "Smart Home Technology",
                        value: 132.8,
                        change_percentage: 15.2,
                        keywords: "smart home, iot, automation"
                    }
                ],
                housing: [
                    {
                        rank_position: 1,
                        item_name: "Urban Property",
                        value: 158.6,
                        change_percentage: 5.8,
                        keywords: "kuala lumpur property, city centre"
                    }
                ]
            };
        },

        _onNetworkOnline: function() {
            MessageToast.show("Network connection restored");
            this._loadInitialData();
        },

        _onNetworkOffline: function() {
            MessageToast.show("Network connection lost - showing cached data");
        }
    });
});
#!/bin/bash

# CPI Trends Application Deployment Script
# This script builds and deploys the application to SAP Cloud Foundry

set -e

# Configuration
APP_NAME="cpi-trends-app"
MTA_FILE="mta_archives/${APP_NAME}_1.0.0.mtar"
CF_ORG="${CF_ORG:-your-org}"
CF_SPACE="${CF_SPACE:-development}"
CF_API_ENDPOINT="${CF_API_ENDPOINT:-https://api.cf.eu10.hana.ondemand.com}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if required tools are installed
check_prerequisites() {
    log_info "Checking prerequisites..."

    # Check Node.js
    if ! command -v node &> /dev/null; then
        log_error "Node.js is not installed"
        exit 1
    fi

    # Check npm
    if ! command -v npm &> /dev/null; then
        log_error "npm is not installed"
        exit 1
    fi

    # Check MBT (Multi-Target Application Tool)
    if ! command -v mbt &> /dev/null; then
        log_error "MBT tool is not installed. Installing..."
        npm install -g mbt
    fi

    # Check CF CLI
    if ! command -v cf &> /dev/null; then
        log_error "Cloud Foundry CLI is not installed"
        exit 1
    fi

    log_success "All prerequisites are installed"
}

# Install dependencies
install_dependencies() {
    log_info "Installing dependencies..."

    # Install Node.js dependencies
    npm install

    log_success "Dependencies installed"
}

# Run tests
run_tests() {
    log_info "Running tests..."

    # Run backend tests
    if [ -f "package.json" ] && grep -q '"test"' package.json; then
        npm test
        log_success "Backend tests passed"
    else
        log_warning "No backend tests found, skipping"
    fi

    # Run Python tests
    if [ -d "python" ] && [ -f "python/requirements.txt" ]; then
        cd python
        if command -v pytest &> /dev/null; then
            pytest
            log_success "Python tests passed"
        else
            log_warning "pytest not found, skipping Python tests"
        fi
        cd ..
    fi
}

# Build application
build_application() {
    log_info "Building application..."

    # Build UI5 application
    npm run build

    # Build MTA archive
    mbt build

    if [ ! -f "$MTA_FILE" ]; then
        log_error "MTA archive not found at $MTA_FILE"
        exit 1
    fi

    log_success "Application built successfully"
}

# Login to Cloud Foundry
login_to_cf() {
    log_info "Logging into Cloud Foundry..."

    if [ -z "$CF_USERNAME" ] || [ -z "$CF_PASSWORD" ]; then
        log_warning "CF_USERNAME and CF_PASSWORD not set, using interactive login"
        cf login -a "$CF_API_ENDPOINT"
    else
        cf login -a "$CF_API_ENDPOINT" -u "$CF_USERNAME" -p "$CF_PASSWORD" -o "$CF_ORG" -s "$CF_SPACE"
    fi

    log_success "Logged into Cloud Foundry"
}

# Deploy application
deploy_application() {
    log_info "Deploying application..."

    # Check if application already exists
    if cf app "$APP_NAME" &> /dev/null; then
        log_warning "Application $APP_NAME already exists, updating..."
        cf deploy "$MTA_FILE" --f
    else
        log_info "Deploying new application..."
        cf deploy "$MTA_FILE"
    fi

    log_success "Application deployed successfully"
}

# Verify deployment
verify_deployment() {
    log_info "Verifying deployment..."

    # Wait for application to start
    log_info "Waiting for application to start..."
    sleep 30

    # Check application status
    if cf app "$APP_NAME" | grep -q "started"; then
        log_success "Application is running"
    else
        log_error "Application failed to start"
        cf logs "$APP_NAME" --recent
        exit 1
    fi

    # Check service instances
    log_info "Checking service instances..."
    cf services

    # Get application URL
    APP_URL=$(cf app "$APP_NAME" | grep -E "urls:|routes:" | awk '{print $2}')
    log_success "Application is available at: https://$APP_URL"
}

# Cleanup
cleanup() {
    log_info "Cleaning up..."

    # Remove temporary files
    rm -rf dist/
    rm -rf node_modules/.cache/

    log_success "Cleanup completed"
}

# Main deployment function
main() {
    log_info "Starting deployment of $APP_NAME"

    # Check if we're in the right directory
    if [ ! -f "package.json" ]; then
        log_error "package.json not found. Please run this script from the project root."
        exit 1
    fi

    # Run deployment steps
    check_prerequisites
    install_dependencies

    # Run tests if not skipped
    if [ "$SKIP_TESTS" != "true" ]; then
        run_tests
    fi

    build_application
    login_to_cf
    deploy_application
    verify_deployment
    cleanup

    log_success "Deployment completed successfully!"
    log_info "Application URL: https://$(cf app $APP_NAME | grep -E "urls:|routes:" | awk '{print $2}')"
}

# Handle script arguments
case "${1:-}" in
    "--skip-tests")
        SKIP_TESTS=true
        main
        ;;
    "--cleanup-only")
        cleanup
        ;;
    "--help"|"-h")
        echo "Usage: $0 [OPTIONS]"
        echo ""
        echo "Options:"
        echo "  --skip-tests    Skip running tests before deployment"
        echo "  --cleanup-only  Only run cleanup step"
        echo "  --help, -h      Show this help message"
        echo ""
        echo "Environment Variables:"
        echo "  CF_ORG          Cloud Foundry organization (default: your-org)"
        echo "  CF_SPACE        Cloud Foundry space (default: development)"
        echo "  CF_API_ENDPOINT Cloud Foundry API endpoint (default: https://api.cf.eu10.hana.ondemand.com)"
        echo "  CF_USERNAME     Cloud Foundry username"
        echo "  CF_PASSWORD     Cloud Foundry password"
        exit 0
        ;;
    "")
        main
        ;;
    *)
        log_error "Unknown option: $1"
        log_info "Use --help for usage information"
        exit 1
        ;;
esac
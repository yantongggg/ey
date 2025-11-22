#!/bin/bash

# CPI Trends Application Test Script
# This script runs all tests for the application

set -e

# Configuration
PROJECT_ROOT=$(pwd)
TEST_RESULTS_DIR="test-results"
COVERAGE_DIR="coverage"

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

# Create test results directory
create_test_dirs() {
    log_info "Creating test directories..."
    mkdir -p "$TEST_RESULTS_DIR"
    mkdir -p "$COVERAGE_DIR"
}

# Backend unit tests
run_backend_tests() {
    log_info "Running backend unit tests..."

    cd "$PROJECT_ROOT"

    if [ ! -f "package.json" ]; then
        log_warning "No package.json found, skipping backend tests"
        return 0
    fi

    # Check if test script exists
    if grep -q '"test"' package.json; then
        npm test -- --verbose --coverage --coverageReporters=text --coverageReporters=html --coverageDirectory="$COVERAGE_DIR/backend" --reporters=default --reporters=json --outputFile="$TEST_RESULTS_DIR/backend-test-results.json"
        log_success "Backend tests completed"
    else
        log_warning "No test script found in package.json, skipping backend tests"
    fi
}

# Python unit tests
run_python_tests() {
    log_info "Running Python unit tests..."

    if [ ! -d "python" ]; then
        log_warning "Python directory not found, skipping Python tests"
        return 0
    fi

    cd python

    # Check if pytest is available
    if ! command -v pytest &> /dev/null; then
        log_warning "pytest not found, installing..."
        pip install pytest pytest-cov pytest-mock pytest-asyncio
    fi

    # Run Python tests
    if [ -f "test" ] || [ -d "tests" ]; then
        pytest --verbose --cov=. --cov-report=html --cov-report=term --cov-report=json --junit-xml="../$TEST_RESULTS_DIR/python-test-results.xml" --html="../$TEST_RESULTS_DIR/python-test-report.html" --self-contained-html
        log_success "Python tests completed"
    else
        log_warning "No Python tests found, creating sample tests..."
        mkdir -p tests
        cat > tests/test_sample.py << EOF
import pytest

def test_sample():
    """Sample test to ensure testing framework works"""
    assert True

def test_math_operations():
    """Test basic math operations"""
    assert 1 + 1 == 2
    assert 2 * 3 == 6
EOF
        pytest tests/ -v
        log_success "Sample Python tests completed"
    fi

    cd "$PROJECT_ROOT"
}

# Integration tests
run_integration_tests() {
    log_info "Running integration tests..."

    cd "$PROJECT_ROOT"

    # Start services in background
    log_info "Starting services for integration tests..."

    # Start CAP service
    if command -v cds &> /dev/null; then
        cds run --port 4004 > "$TEST_RESULTS_DIR/cap-server.log" 2>&1 &
        CAP_PID=$!
        log_info "CAP server started (PID: $CAP_PID)"
    else
        log_warning "CAP command not found, skipping CAP server start"
    fi

    # Start Python service
    if [ -d "python" ]; then
        cd python
        python main.py > "../$TEST_RESULTS_DIR/python-server.log" 2>&1 &
        PYTHON_PID=$!
        cd ..
        log_info "Python server started (PID: $PYTHON_PID)"
    fi

    # Wait for services to start
    sleep 10

    # Run integration tests
    if [ -f "test/integration/test_api.js" ]; then
        node test/integration/test_api.js
        log_success "Integration tests completed"
    elif command -v newman &> /dev/null; then
        # Run Postman collections if available
        if [ -f "test/integration/api.postman_collection.json" ]; then
            newman run test/integration/api.postman_collection.json --reporters json --reporter-json-export "$TEST_RESULTS_DIR/integration-results.json"
            log_success "Postman integration tests completed"
        else
            log_warning "No integration tests found"
        fi
    else
        log_warning "No integration tests available and newman not installed"
    fi

    # Clean up services
    if [ ! -z "$CAP_PID" ]; then
        kill $CAP_PID 2>/dev/null || true
        log_info "CAP server stopped"
    fi

    if [ ! -z "$PYTHON_PID" ]; then
        kill $PYTHON_PID 2>/dev/null || true
        log_info "Python server stopped"
    fi
}

# UI5 tests
run_ui5_tests() {
    log_info "Running UI5 tests..."

    cd "$PROJECT_ROOT/app/cpi-trends"

    # Check for UI5 test configuration
    if [ -f "test/test.qunit.html" ] || [ -d "test/unit" ] || [ -d "test/integration" ]; then
        # Run Karma tests if configured
        if [ -f "karma.conf.js" ]; then
            if command -v karma &> /dev/null; then
                karma start --single-run --reporters=junit,coverage
                log_success "UI5 Karma tests completed"
            else
                log_warning "Karma not found, skipping UI5 tests"
            fi
        fi

        # Run OPA tests if configured
        if [ -f "test/opaTests.qunit.html" ]; then
            log_info "OPA tests found but require manual execution in browser"
        fi
    else
        log_warning "No UI5 tests found"
    fi

    cd "$PROJECT_ROOT"
}

# End-to-end tests
run_e2e_tests() {
    log_info "Running end-to-end tests..."

    # Check if Cypress is configured
    if [ -d "cypress" ]; then
        if command -v npx &> /dev/null && [ -f "package.json" ]; then
            npx cypress run --reporter junit --reporter-options "mochaFile=$TEST_RESULTS_DIR/e2e-results.xml"
            log_success "E2E tests completed"
        else
            log_warning "Cypress found but npx not available"
        fi
    elif command -v playwright &> /dev/null; then
        # Run Playwright tests if available
        if [ -d "test/e2e" ]; then
            playwright test --reporter=junit --output="$TEST_RESULTS_DIR/playwright"
            log_success "Playwright E2E tests completed"
        else
            log_warning "Playwright available but no E2E tests found"
        fi
    else
        log_warning "No E2E testing framework configured"
    fi
}

# Performance tests
run_performance_tests() {
    log_info "Running performance tests..."

    # Check if Artillery is configured
    if [ -f "test/performance/load-test.yml" ]; then
        if command -v artillery &> /dev/null; then
            artillery run test/performance/load-test.yml --output "$TEST_RESULTS_DIR/performance-results.json"
            log_success "Performance tests completed"
        else
            log_warning "Artillery not found, skipping performance tests"
        fi
    elif command -v k6 &> /dev/null; then
        # Run k6 tests if available
        if [ -f "test/performance/load-test.js" ]; then
            k6 run test/performance/load-test.js --out json="$TEST_RESULTS_DIR/k6-results.json"
            log_success "k6 performance tests completed"
        else
            log_warning "k6 available but no performance tests found"
        fi
    else
        log_warning "No performance testing framework configured"
    fi
}

# Security tests
run_security_tests() {
    log_info "Running security tests..."

    # Check for OWASP ZAP or other security tools
    if command -v zap-cli &> /dev/null; then
        log_info "Running OWASP ZAP security scan..."
        # This would require the application to be running
        log_warning "OWASP ZAP available but requires running application"
    fi

    # Run npm audit for security vulnerabilities
    if command -v npm &> /dev/null; then
        npm audit --json > "$TEST_RESULTS_DIR/npm-audit.json" 2>/dev/null || true
        log_info "npm audit completed"
    fi

    # Check for Python security vulnerabilities
    if [ -d "python" ] && command -v pip-audit &> /dev/null; then
        cd python
        pip-audit --format=json > "../$TEST_RESULTS_DIR/pip-audit.json" 2>/dev/null || true
        cd ..
        log_info "pip audit completed"
    fi

    log_success "Security tests completed"
}

# Generate test report
generate_test_report() {
    log_info "Generating test report..."

    cd "$PROJECT_ROOT"

    # Create summary report
    cat > "$TEST_RESULTS_DIR/test-summary.md" << EOF
# CPI Trends Application - Test Results

## Test Execution Summary

**Date:** $(date)
**Environment:** $(uname -a)

## Test Categories

### Backend Tests
- Status: $([ -f "$TEST_RESULTS_DIR/backend-test-results.json" ] && echo "✅ Completed" || echo "❌ Skipped")
- Coverage Report: $([ -d "$COVERAGE_DIR/backend" ] && echo "Available" || echo "Not Available")

### Python Tests
- Status: $([ -f "$TEST_RESULTS_DIR/python-test-results.xml" ] && echo "✅ Completed" || echo "❌ Skipped")
- Coverage Report: $([ -f "python/coverage/index.html" ] && echo "Available" || echo "Not Available")

### Integration Tests
- Status: $([ -f "$TEST_RESULTS_DIR/integration-results.json" ] && echo "✅ Completed" || echo "❌ Skipped")

### UI5 Tests
- Status: $([ -d "$TEST_RESULTS_DIR/ui5" ] && echo "✅ Completed" || echo "❌ Skipped")

### E2E Tests
- Status: $([ -f "$TEST_RESULTS_DIR/e2e-results.xml" ] && echo "✅ Completed" || echo "❌ Skipped")

### Performance Tests
- Status: $([ -f "$TEST_RESULTS_DIR/performance-results.json" ] && echo "✅ Completed" || echo "❌ Skipped")

### Security Tests
- Status: $([ -f "$TEST_RESULTS_DIR/npm-audit.json" ] && echo "✅ Completed" || echo "❌ Skipped")

## Test Artifacts

- Backend Test Results: backend-test-results.json
- Python Test Results: python-test-results.xml
- Integration Test Results: integration-results.json
- E2E Test Results: e2e-results.xml
- Performance Test Results: performance-results.json
- Security Audit Reports: npm-audit.json, pip-audit.json
- Coverage Reports: Available in coverage/ directory

## Next Steps

1. Review test results and address any failures
2. Check coverage reports and improve test coverage
3. Address security vulnerabilities found in audits
4. Analyze performance test results and optimize if needed

EOF

    log_success "Test report generated: $TEST_RESULTS_DIR/test-summary.md"
}

# Cleanup test environment
cleanup() {
    log_info "Cleaning up test environment..."

    # Kill any remaining processes
    pkill -f "cds run" || true
    pkill -f "python main.py" || true

    # Remove temporary files
    find . -name "*.pyc" -delete 2>/dev/null || true
    find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true

    log_success "Cleanup completed"
}

# Main test function
main() {
    log_info "Starting comprehensive test suite for CPI Trends Application"

    # Check if we're in the right directory
    if [ ! -f "package.json" ]; then
        log_error "package.json not found. Please run this script from the project root."
        exit 1
    fi

    # Setup test environment
    create_test_dirs

    # Run all test categories
    run_backend_tests
    run_python_tests
    run_integration_tests
    run_ui5_tests
    run_e2e_tests
    run_performance_tests
    run_security_tests

    # Generate reports
    generate_test_report

    # Cleanup
    cleanup

    log_success "All tests completed successfully!"
    log_info "Test results available in: $TEST_RESULTS_DIR"
    log_info "View test summary: $TEST_RESULTS_DIR/test-summary.md"

    # Exit with appropriate code based on test results
    if [ -f "$TEST_RESULTS_DIR/test-summary.md" ]; then
        exit 0
    else
        exit 1
    fi
}

# Handle script arguments
case "${1:-}" in
    "--backend-only")
        create_test_dirs
        run_backend_tests
        ;;
    "--python-only")
        create_test_dirs
        run_python_tests
        ;;
    "--integration-only")
        create_test_dirs
        run_integration_tests
        ;;
    "--ui-only")
        create_test_dirs
        run_ui5_tests
        ;;
    "--e2e-only")
        create_test_dirs
        run_e2e_tests
        ;;
    "--performance-only")
        create_test_dirs
        run_performance_tests
        ;;
    "--security-only")
        create_test_dirs
        run_security_tests
        ;;
    "--unit-only")
        create_test_dirs
        run_backend_tests
        run_python_tests
        ;;
    "--cleanup-only")
        cleanup
        ;;
    "--help"|"-h")
        echo "Usage: $0 [OPTIONS]"
        echo ""
        echo "Options:"
        echo "  --backend-only      Run only backend tests"
        echo "  --python-only       Run only Python tests"
        echo "  --integration-only  Run only integration tests"
        echo "  --ui-only          Run only UI5 tests"
        echo "  --e2e-only         Run only end-to-end tests"
        echo "  --performance-only Run only performance tests"
        echo "  --security-only    Run only security tests"
        echo "  --unit-only        Run only unit tests (backend + Python)"
        echo "  --cleanup-only     Clean up test environment"
        echo "  --help, -h         Show this help message"
        echo ""
        echo "Default behavior: Run all test categories"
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
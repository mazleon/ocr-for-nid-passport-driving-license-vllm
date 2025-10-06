## Load Testing Suite for NID OCR API

Comprehensive load testing using Locust to measure performance, scalability, and reliability.

## 📋 Prerequisites

```bash
# Install test dependencies
uv sync --extra test

# Or with pip
pip install locust requests pandas matplotlib
```

## 🚀 Quick Start

### 1. Start the API Server

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 2. Run a Quick Load Test

```bash
# Basic load test with 50 users for 5 minutes
locust -f tests/locustfile.py --host=http://localhost:8000 --users 50 --spawn-rate 5 --run-time 5m --headless
```

## 📊 Test Scenarios

### Load Test
**Purpose**: Gradual ramp-up to target load  
**Pattern**: 0 → 20 → 50 users over 10 minutes  
**Use Case**: Simulate normal production traffic

```bash
python tests/run_tests.py --scenario load --users 50 --spawn-rate 5 --run-time 10m
```

### Soak Test
**Purpose**: Sustained load over extended period  
**Pattern**: 30 users for 30 minutes  
**Use Case**: Test stability and memory leaks

```bash
python tests/run_tests.py --scenario soak --users 30 --spawn-rate 3 --run-time 30m
```

### Stress Test
**Purpose**: Push beyond normal capacity  
**Pattern**: 50 → 100 → 150 users over 15 minutes  
**Use Case**: Find breaking points

```bash
python tests/run_tests.py --scenario stress --users 100 --spawn-rate 10 --run-time 15m
```

### Spike Test
**Purpose**: Sudden traffic bursts  
**Pattern**: 10 → 100 users (instant spike)  
**Use Case**: Test recovery from sudden load

```bash
python tests/run_tests.py --scenario spike --users 100 --spawn-rate 50 --run-time 10m
```

### Run All Scenarios

```bash
python tests/run_tests.py --scenario all
```

## 📈 Performance Metrics

The tests measure:

- **TPS (Transactions Per Second)**: Number of successful OCR requests per second
- **RPS (Requests Per Second)**: Total requests per second
- **Response Times**:
  - Average
  - Minimum
  - Maximum
  - Median (50th percentile)
  - 95th percentile
  - 99th percentile
- **Success/Failure Rates**
- **Error Distribution**

## 🎯 Using Locust Web UI

For interactive testing with real-time charts:

```bash
# Start Locust web UI
locust -f tests/locustfile.py --host=http://localhost:8000

# Open browser to http://localhost:8089
# Configure users and spawn rate in the UI
```

## 📊 Analyzing Results

### Automatic Analysis

Results are automatically saved to `reports/` directory:
- HTML report: `reports/{test_name}_{timestamp}.html`
- CSV data: `reports/{test_name}_{timestamp}_stats.csv`

### Manual Analysis

```bash
# Analyze specific test results
python tests/analyze_results.py reports/load_test_20250106_120000

# This generates:
# - Console summary with all metrics
# - Performance charts (PNG)
# - JSON report for further processing
```

### Sample Output

```
📊 Request Statistics:
  Total Requests:        12,450
  Total Failures:        23
  Success Rate:          99.82%
  Failure Rate:          0.18%

⚡ Throughput:
  Requests/sec (RPS):    20.75
  Transactions/sec (TPS): 20.75
  Failures/sec:          0.04

⏱️  Response Times (ms):
  Average:               4,523.45 ms
  Minimum:               1,234.56 ms
  Maximum:               12,345.67 ms
  Median (50th %ile):    3,987.23 ms
  95th Percentile:       8,765.43 ms
  99th Percentile:       10,234.56 ms
```

## 🔧 Advanced Usage

### Custom Test Configuration

```bash
# Custom user count and duration
locust -f tests/locustfile.py \
  --host=http://localhost:8000 \
  --users 100 \
  --spawn-rate 10 \
  --run-time 15m \
  --headless \
  --html=reports/custom_test.html
```

### Distributed Testing

For very high load, run Locust in distributed mode:

```bash
# Start master
locust -f tests/locustfile.py --master --host=http://localhost:8000

# Start workers (on same or different machines)
locust -f tests/locustfile.py --worker --master-host=localhost
locust -f tests/locustfile.py --worker --master-host=localhost
```

### Specific User Class

```bash
# Test with specific user behavior
locust -f tests/locustfile.py \
  --host=http://localhost:8000 \
  --class-name StressTestUser \
  --users 100 \
  --spawn-rate 10
```

## 📁 Test Files

- `locustfile.py`: Main test definitions with different user classes
- `test_scenarios.py`: Predefined load shapes for different patterns
- `run_tests.py`: Automated test runner
- `analyze_results.py`: Results analysis and visualization

## 🎨 Generated Reports

### HTML Report
Interactive report with:
- Request statistics
- Response time charts
- Failure distribution
- Percentile graphs

### CSV Files
- `*_stats.csv`: Request statistics over time
- `*_failures.csv`: Failure details
- `*_exceptions.csv`: Exception details

### Charts
- Response time distribution
- Throughput over time
- Request count
- Failure rate

## 💡 Tips for Effective Testing

1. **Start Small**: Begin with low user counts to establish baseline
2. **Monitor Resources**: Watch CPU, memory, and GPU usage during tests
3. **Clear Cache**: Use `/api/v1/cache/clear` between tests for consistent results
4. **Warm-up Period**: Allow 1-2 minutes for model to warm up
5. **Network**: Run tests from same network as API for accurate results
6. **Realistic Data**: Use actual NID images from `sample_images/`

## 🐛 Troubleshooting

### High Failure Rate
- Check API logs: `logs/ocr_api.log`
- Verify GPU memory isn't exhausted
- Reduce concurrent users

### Slow Response Times
- Check if GPU is being used: `/api/v1/health`
- Monitor system resources
- Consider reducing `max_new_tokens` in config

### Connection Errors
- Ensure API is running: `curl http://localhost:8000/api/v1/health`
- Check firewall settings
- Verify host URL in test command

## 📚 Example Workflow

```bash
# 1. Start API
uvicorn app.main:app --host 0.0.0.0 --port 8000

# 2. Run quick load test
python tests/run_tests.py --scenario load --run-time 5m

# 3. Check results
ls reports/

# 4. Analyze specific test
python tests/analyze_results.py reports/load_test_20250106_120000

# 5. View HTML report
# Open reports/load_test_20250106_120000.html in browser
```

## 🎯 Performance Targets

Based on typical OCR workloads:

| Metric | Target | Excellent |
|--------|--------|-----------|
| **TPS** | > 5 | > 10 |
| **Avg Response Time** | < 5s | < 3s |
| **95th Percentile** | < 10s | < 5s |
| **Success Rate** | > 99% | > 99.9% |
| **Concurrent Users** | 20-30 | 50+ |

## 📞 Support

For issues or questions:
- Check API logs: `logs/ocr_api.log`
- Review Locust documentation: https://docs.locust.io/
- Check test results in `reports/` directory

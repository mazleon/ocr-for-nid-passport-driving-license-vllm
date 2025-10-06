# 🚀 Load Testing Quick Reference

## Installation

```bash
# Install test dependencies
uv sync --extra test
```

## Quick Commands

### 1. Quick Test (3 minutes, 20 users)

**Windows:**
```cmd
tests\quick_test.bat
```

**Linux/Mac:**
```bash
chmod +x tests/quick_test.sh
./tests/quick_test.sh
```

### 2. Load Test (10 minutes, 50 users)

```bash
python tests/run_tests.py --scenario load --users 50 --run-time 10m
```

### 3. Stress Test (15 minutes, 100 users)

```bash
python tests/run_tests.py --scenario stress --users 100 --run-time 15m
```

### 4. Soak Test (30 minutes, 30 users)

```bash
python tests/run_tests.py --scenario soak --users 30 --run-time 30m
```

### 5. Spike Test (10 minutes, sudden bursts)

```bash
python tests/run_tests.py --scenario spike --users 100 --run-time 10m
```

### 6. Run All Scenarios

```bash
python tests/run_tests.py --scenario all
```

## Analyze Results

```bash
# Analyze latest test
python tests/analyze_results.py reports/load_test_YYYYMMDD_HHMMSS

# Example
python tests/analyze_results.py reports/load_test_20250106_150000
```

## Key Metrics to Watch

| Metric | Description | Good | Warning | Critical |
|--------|-------------|------|---------|----------|
| **TPS** | Transactions/sec | > 10 | 5-10 | < 5 |
| **Avg Response** | Average time | < 3s | 3-5s | > 5s |
| **95th %ile** | 95% under this | < 5s | 5-10s | > 10s |
| **Success Rate** | % successful | > 99.5% | 99-99.5% | < 99% |
| **Failures/sec** | Errors per sec | 0 | < 0.1 | > 0.1 |

## Web UI Mode

```bash
# Start interactive web UI
locust -f tests/locustfile.py --host=http://localhost:8000

# Open http://localhost:8089 in browser
```

## Common Issues

### API Not Running
```bash
# Start API first
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### No Images Found
```bash
# Ensure sample_images directory exists with images
ls sample_images/
```

### High Failure Rate
```bash
# Check API logs
cat logs/ocr_api.log

# Clear cache between tests
curl -X POST http://localhost:8000/api/v1/cache/clear
```

## Reports Location

All reports are saved to `reports/` directory:
- `*.html` - Interactive HTML reports
- `*_stats.csv` - Request statistics
- `*_failures.csv` - Failure details
- `charts/*.png` - Performance charts

## Performance Targets

Based on your current setup (~10s per request):

- **Expected TPS**: 5-10 (with caching: 100+)
- **Expected RPS**: 5-10 (with caching: 100+)
- **Avg Response**: 3-10 seconds
- **Concurrent Users**: 20-30 sustained
- **Cache Hit Rate**: Should be high for repeated images

## Tips

1. **Warm-up**: First request takes longer (model loading)
2. **Caching**: Repeated images are ~10,000x faster
3. **GPU**: Verify GPU is used via `/api/v1/health`
4. **Monitoring**: Watch `logs/ocr_api.log` during tests
5. **Resources**: Monitor CPU, RAM, and GPU memory

## Example Workflow

```bash
# 1. Start API
uvicorn app.main:app

# 2. Run quick test
tests\quick_test.bat

# 3. Check results
dir reports\

# 4. Analyze
python tests/analyze_results.py reports/quick_test_20250106_150000

# 5. View HTML report
start reports/quick_test_20250106_150000.html
```

## Advanced: Custom Test

```bash
locust -f tests/locustfile.py \
  --host=http://localhost:8000 \
  --users 75 \
  --spawn-rate 10 \
  --run-time 20m \
  --headless \
  --html=reports/custom_test.html \
  --csv=reports/custom_test
```

## Need Help?

- Check `tests/README.md` for detailed documentation
- View Locust docs: https://docs.locust.io/
- Check API health: `curl http://localhost:8000/api/v1/health`

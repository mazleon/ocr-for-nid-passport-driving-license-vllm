# 📊 Performance Metrics Explained

## Core Metrics

### TPS (Transactions Per Second)
**What it is**: Number of successful OCR transactions completed per second

**Formula**: `Successful Requests / Total Time (seconds)`

**Why it matters**: Primary measure of system throughput

**Typical Values**:
- Without caching: 5-10 TPS (limited by OCR processing time)
- With caching: 100+ TPS (limited by network/CPU)

**Interpretation**:
- Higher is better
- Depends on hardware (GPU vs CPU)
- Affected by image complexity

---

### RPS (Requests Per Second)
**What it is**: Total number of requests (successful + failed) per second

**Formula**: `Total Requests / Total Time (seconds)`

**Why it matters**: Shows overall system load handling

**Relationship**: `RPS = TPS + Failed Requests/sec`

**Typical Values**: Same as TPS if failure rate is low

---

### Average Response Time
**What it is**: Mean time to process a request

**Formula**: `Sum of all response times / Number of requests`

**Why it matters**: Indicates typical user experience

**Typical Values**:
- First request (cold): 10-15s (model loading)
- Warm requests: 3-10s (OCR processing)
- Cached requests: <10ms

**Factors affecting it**:
- GPU vs CPU processing
- Image size and complexity
- Number of tokens to generate
- Concurrent load

---

### Minimum Response Time
**What it is**: Fastest request processed

**Why it matters**: Shows best-case performance (usually cached)

**Typical Values**:
- Cached: 1-10ms
- Uncached: 2-5s (simple images)

---

### Maximum Response Time
**What it is**: Slowest request processed

**Why it matters**: Shows worst-case user experience

**Typical Values**:
- Under load: 15-30s
- Overloaded: 60s+ (timeout risk)

**Watch for**: Spikes indicate resource contention

---

### Median Response Time (50th Percentile)
**What it is**: Middle value when all response times are sorted

**Why it matters**: More representative than average (not skewed by outliers)

**Typical Values**: Usually close to average for stable systems

**Interpretation**: 50% of requests are faster than this

---

### 95th Percentile (P95)
**What it is**: 95% of requests complete faster than this time

**Why it matters**: Represents "typical worst case" for most users

**Typical Values**: 1.5-2x median

**SLA Target**: Often used for service level agreements

**Interpretation**: Only 5% of users experience worse performance

---

### 99th Percentile (P99)
**What it is**: 99% of requests complete faster than this time

**Why it matters**: Captures edge cases and system stress

**Typical Values**: 2-3x median

**Watch for**: Large gap between P95 and P99 indicates instability

---

### Success Rate
**What it is**: Percentage of requests that completed successfully

**Formula**: `(Successful Requests / Total Requests) × 100`

**Why it matters**: Core reliability metric

**Targets**:
- Production: > 99.9% (three nines)
- Acceptable: > 99.5%
- Warning: < 99%

**Typical Failures**:
- Timeout (request too slow)
- Invalid image format
- Out of memory
- Model errors

---

### Failure Rate
**What it is**: Percentage of requests that failed

**Formula**: `100 - Success Rate`

**Why it matters**: Indicates system stability issues

**Acceptable**: < 0.5%

**Investigate if**: > 1%

---

### Failures Per Second
**What it is**: Number of failed requests per second

**Why it matters**: Rate of errors occurring

**Typical Values**: Should be near 0

**Alert threshold**: > 0.1 failures/sec

---

## Performance Benchmarks

### Excellent Performance
```
TPS:                    > 15
Avg Response Time:      < 3s
95th Percentile:        < 5s
99th Percentile:        < 8s
Success Rate:           > 99.9%
Max Concurrent Users:   50+
```

### Good Performance
```
TPS:                    10-15
Avg Response Time:      3-5s
95th Percentile:        5-8s
99th Percentile:        8-12s
Success Rate:           99.5-99.9%
Max Concurrent Users:   30-50
```

### Acceptable Performance
```
TPS:                    5-10
Avg Response Time:      5-8s
95th Percentile:        8-12s
99th Percentile:        12-20s
Success Rate:           99-99.5%
Max Concurrent Users:   20-30
```

### Poor Performance (Needs Optimization)
```
TPS:                    < 5
Avg Response Time:      > 8s
95th Percentile:        > 12s
99th Percentile:        > 20s
Success Rate:           < 99%
Max Concurrent Users:   < 20
```

---

## Understanding Test Results

### Load Test Results
**Purpose**: Baseline performance under normal load

**Key Metrics**:
- Average TPS over test duration
- Response time stability
- Success rate consistency

**What to look for**:
- Steady TPS throughout test
- Consistent response times
- No degradation over time

---

### Soak Test Results
**Purpose**: Long-term stability

**Key Metrics**:
- Memory usage over time
- Response time drift
- Error rate trends

**What to look for**:
- No memory leaks (increasing response times)
- Stable TPS over 30+ minutes
- No gradual degradation

---

### Stress Test Results
**Purpose**: Find breaking point

**Key Metrics**:
- Maximum sustainable TPS
- Point where errors increase
- Recovery behavior

**What to look for**:
- TPS plateau (maximum capacity)
- Failure rate threshold
- Graceful degradation

---

### Spike Test Results
**Purpose**: Recovery from sudden load

**Key Metrics**:
- Response time during spike
- Recovery time after spike
- Error rate during transition

**What to look for**:
- System handles spike without crashes
- Quick recovery to baseline
- No lingering performance issues

---

## Optimization Guide

### If TPS is Low (< 5)
1. Verify GPU is being used
2. Check `max_new_tokens` setting (reduce if too high)
3. Enable result caching
4. Consider model quantization
5. Optimize image preprocessing

### If Response Time is High (> 10s)
1. Check GPU utilization
2. Reduce `max_new_tokens` from 15000 to 8000
3. Optimize image size before upload
4. Check for resource contention
5. Monitor system memory

### If Failure Rate is High (> 1%)
1. Check API logs for errors
2. Verify image format compatibility
3. Increase timeout settings
4. Check GPU memory availability
5. Review error distribution

### If P95/P99 are Much Higher than Median
1. Indicates inconsistent performance
2. Check for resource contention
3. Look for garbage collection pauses
4. Review concurrent request handling
5. Check for network issues

---

## Real-World Example

```
Test: Load Test with 50 users, 10 minutes

Results:
  Total Requests:        3,245
  Total Failures:        12
  Success Rate:          99.63%
  
  TPS:                   5.41
  RPS:                   5.41
  
  Avg Response Time:     9,234 ms (9.2s)
  Min Response Time:     2,145 ms (2.1s)
  Max Response Time:     18,567 ms (18.6s)
  Median (P50):          8,456 ms (8.5s)
  95th Percentile:       14,234 ms (14.2s)
  99th Percentile:       16,789 ms (16.8s)

Interpretation:
✅ Success rate is excellent (99.63%)
⚠️  TPS is moderate (5.41) - expected for OCR without caching
⚠️  Average response time is acceptable but could be improved
✅ P95 is reasonable (14.2s) - most users get results in <15s
⚠️  Gap between median and P99 suggests some variability
💡 Recommendation: Enable caching for repeated images
```

---

## Glossary

- **Latency**: Time from request start to response completion
- **Throughput**: Number of requests processed per time unit
- **Percentile**: Value below which a percentage of data falls
- **Concurrent Users**: Number of users making requests simultaneously
- **Spawn Rate**: How quickly new users are added during ramp-up
- **Think Time**: Delay between user requests (simulates human behavior)
- **Cache Hit**: Request served from cache (very fast)
- **Cache Miss**: Request requires full processing (slow)

---

## Further Reading

- Locust Documentation: https://docs.locust.io/
- Performance Testing Best Practices
- Understanding Percentiles in Performance Testing
- Load Testing vs Stress Testing vs Soak Testing

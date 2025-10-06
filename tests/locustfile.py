"""
Locust load testing for NID OCR API.

This file contains comprehensive load testing scenarios:
- Load Test: Gradual increase to target load
- Soak Test: Sustained load over extended period
- Stress Test: Push beyond normal capacity
- Spike Test: Sudden traffic bursts

Usage:
    # Basic load test
    locust -f tests/locustfile.py --host=http://localhost:8000
    
    # Headless mode with specific parameters
    locust -f tests/locustfile.py --host=http://localhost:8000 --users 50 --spawn-rate 5 --run-time 5m --headless
    
    # With HTML report
    locust -f tests/locustfile.py --host=http://localhost:8000 --users 50 --spawn-rate 5 --run-time 5m --headless --html=reports/load_test_report.html
"""

import os
import random
import time
from pathlib import Path
from locust import HttpUser, task, between, events
from locust.runners import MasterRunner, WorkerRunner
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OCRUser(HttpUser):
    """
    Simulates a user performing OCR requests.
    
    This user will randomly select images from the sample_images directory
    and send them to the OCR API endpoint.
    """
    
    # Wait time between requests (simulates user think time)
    wait_time = between(1, 3)  # 1-3 seconds between requests
    
    def on_start(self):
        """Called when a simulated user starts."""
        # Get list of sample images
        self.sample_images_dir = Path("sample_images")
        if not self.sample_images_dir.exists():
            logger.error(f"Sample images directory not found: {self.sample_images_dir}")
            self.image_files = []
        else:
            self.image_files = list(self.sample_images_dir.glob("*.png")) + \
                              list(self.sample_images_dir.glob("*.jpg")) + \
                              list(self.sample_images_dir.glob("*.jpeg"))
            logger.info(f"Found {len(self.image_files)} images for testing")
        
        # Check API health
        self.check_health()
    
    def check_health(self):
        """Check if API is healthy before starting tests."""
        try:
            response = self.client.get("/api/v1/health", name="Health Check")
            if response.status_code == 200:
                data = response.json()
                logger.info(f"API Status: {data.get('status')}")
                logger.info(f"Device: {data.get('device')}")
                logger.info(f"Cache Enabled: {data.get('cache_enabled')}")
            else:
                logger.warning(f"Health check failed: {response.status_code}")
        except Exception as e:
            logger.error(f"Health check error: {str(e)}")
    
    @task(10)
    def ocr_request(self):
        """
        Perform OCR request with a random image.
        
        Weight: 10 (most common task)
        """
        if not self.image_files:
            logger.error("No image files available for testing")
            return
        
        # Select random image
        image_path = random.choice(self.image_files)
        
        try:
            with open(image_path, 'rb') as image_file:
                files = {'file': (image_path.name, image_file, 'image/jpeg')}
                
                # Send OCR request
                with self.client.post(
                    "/api/v1/ocr",
                    files=files,
                    catch_response=True,
                    name="OCR Request"
                ) as response:
                    if response.status_code == 200:
                        data = response.json()
                        processing_time = data.get('processing_time_ms', 0)
                        success = data.get('success', False)
                        
                        if success:
                            response.success()
                            # Log processing time for analysis
                            logger.debug(f"OCR Success: {processing_time:.2f}ms for {image_path.name}")
                        else:
                            response.failure(f"OCR failed: {data.get('message')}")
                    else:
                        response.failure(f"HTTP {response.status_code}")
        
        except Exception as e:
            logger.error(f"OCR request failed: {str(e)}")
    
    @task(1)
    def health_check(self):
        """
        Periodic health check.
        
        Weight: 1 (less frequent)
        """
        self.client.get("/api/v1/health", name="Health Check")


class LoadTestUser(OCRUser):
    """
    Load Test: Gradual ramp-up to target load.
    
    Simulates normal production load with gradual increase.
    Target: 10-50 concurrent users
    Duration: 5-10 minutes
    """
    wait_time = between(2, 5)


class SoakTestUser(OCRUser):
    """
    Soak Test: Sustained load over extended period.
    
    Tests system stability under continuous load.
    Target: 20-30 concurrent users
    Duration: 30-60 minutes
    """
    wait_time = between(3, 6)


class StressTestUser(OCRUser):
    """
    Stress Test: Push system beyond normal capacity.
    
    Identifies breaking points and maximum capacity.
    Target: 50-100+ concurrent users
    Duration: 10-15 minutes
    """
    wait_time = between(0.5, 2)


class SpikeTestUser(OCRUser):
    """
    Spike Test: Sudden traffic bursts.
    
    Tests system recovery from sudden load spikes.
    Target: Rapid increase from 10 to 100 users
    Duration: 5-10 minutes with spikes
    """
    wait_time = between(0.1, 1)


# Event listeners for custom metrics
@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    """Called when test starts."""
    logger.info("=" * 80)
    logger.info("LOAD TEST STARTED")
    logger.info("=" * 80)
    logger.info(f"Host: {environment.host}")
    if isinstance(environment.runner, MasterRunner):
        logger.info(f"Running in MASTER mode")
    elif isinstance(environment.runner, WorkerRunner):
        logger.info(f"Running in WORKER mode")
    else:
        logger.info(f"Running in STANDALONE mode")


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """Called when test stops."""
    logger.info("=" * 80)
    logger.info("LOAD TEST COMPLETED")
    logger.info("=" * 80)
    
    # Print summary statistics
    stats = environment.stats
    logger.info(f"Total Requests: {stats.total.num_requests}")
    logger.info(f"Total Failures: {stats.total.num_failures}")
    logger.info(f"Average Response Time: {stats.total.avg_response_time:.2f}ms")
    logger.info(f"Min Response Time: {stats.total.min_response_time:.2f}ms")
    logger.info(f"Max Response Time: {stats.total.max_response_time:.2f}ms")
    logger.info(f"Requests/sec: {stats.total.total_rps:.2f}")
    logger.info(f"Failures/sec: {stats.total.total_fail_per_sec:.2f}")


@events.request.add_listener
def on_request(request_type, name, response_time, response_length, exception, **kwargs):
    """Called for each request."""
    if exception:
        logger.error(f"Request failed: {name} - {exception}")

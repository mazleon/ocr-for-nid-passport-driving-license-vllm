"""
Predefined test scenarios for different load testing patterns.

Run these scenarios using the shape classes in locustfile.py
"""

from locust import LoadTestShape


class LoadTestShape(LoadTestShape):
    """
    Load Test: Gradual ramp-up to target load.
    
    Pattern:
    - 0-2 min: Ramp from 0 to 20 users
    - 2-5 min: Hold at 20 users
    - 5-7 min: Ramp to 50 users
    - 7-10 min: Hold at 50 users
    - 10-12 min: Ramp down to 0
    """
    
    stages = [
        {"duration": 120, "users": 20, "spawn_rate": 2},   # Ramp up to 20
        {"duration": 180, "users": 20, "spawn_rate": 2},   # Hold at 20
        {"duration": 120, "users": 50, "spawn_rate": 3},   # Ramp to 50
        {"duration": 180, "users": 50, "spawn_rate": 3},   # Hold at 50
        {"duration": 120, "users": 0, "spawn_rate": 5},    # Ramp down
    ]
    
    def tick(self):
        run_time = self.get_run_time()
        
        for stage in self.stages:
            if run_time < stage["duration"]:
                return (stage["users"], stage["spawn_rate"])
            run_time -= stage["duration"]
        
        return None


class SoakTestShape(LoadTestShape):
    """
    Soak Test: Sustained load over extended period.
    
    Pattern:
    - 0-3 min: Ramp from 0 to 30 users
    - 3-33 min: Hold at 30 users (30 minutes sustained)
    - 33-36 min: Ramp down to 0
    """
    
    stages = [
        {"duration": 180, "users": 30, "spawn_rate": 2},    # Ramp up
        {"duration": 1800, "users": 30, "spawn_rate": 2},   # Hold for 30 min
        {"duration": 180, "users": 0, "spawn_rate": 5},     # Ramp down
    ]
    
    def tick(self):
        run_time = self.get_run_time()
        
        for stage in self.stages:
            if run_time < stage["duration"]:
                return (stage["users"], stage["spawn_rate"])
            run_time -= stage["duration"]
        
        return None


class StressTestShape(LoadTestShape):
    """
    Stress Test: Push beyond normal capacity.
    
    Pattern:
    - 0-2 min: Ramp from 0 to 50 users
    - 2-5 min: Hold at 50 users
    - 5-7 min: Ramp to 100 users
    - 7-10 min: Hold at 100 users
    - 10-12 min: Ramp to 150 users
    - 12-15 min: Hold at 150 users
    - 15-17 min: Ramp down to 0
    """
    
    stages = [
        {"duration": 120, "users": 50, "spawn_rate": 5},    # Ramp to 50
        {"duration": 180, "users": 50, "spawn_rate": 5},    # Hold at 50
        {"duration": 120, "users": 100, "spawn_rate": 10},  # Ramp to 100
        {"duration": 180, "users": 100, "spawn_rate": 10},  # Hold at 100
        {"duration": 120, "users": 150, "spawn_rate": 10},  # Ramp to 150
        {"duration": 180, "users": 150, "spawn_rate": 10},  # Hold at 150
        {"duration": 120, "users": 0, "spawn_rate": 10},    # Ramp down
    ]
    
    def tick(self):
        run_time = self.get_run_time()
        
        for stage in self.stages:
            if run_time < stage["duration"]:
                return (stage["users"], stage["spawn_rate"])
            run_time -= stage["duration"]
        
        return None


class SpikeTestShape(LoadTestShape):
    """
    Spike Test: Sudden traffic bursts.
    
    Pattern:
    - 0-2 min: Hold at 10 users (baseline)
    - 2-3 min: Spike to 100 users (sudden burst)
    - 3-5 min: Hold at 100 users
    - 5-6 min: Drop to 10 users
    - 6-8 min: Hold at 10 users
    - 8-9 min: Spike to 100 users (second burst)
    - 9-11 min: Hold at 100 users
    - 11-12 min: Ramp down to 0
    """
    
    stages = [
        {"duration": 120, "users": 10, "spawn_rate": 2},    # Baseline
        {"duration": 60, "users": 100, "spawn_rate": 50},   # Spike!
        {"duration": 120, "users": 100, "spawn_rate": 50},  # Hold spike
        {"duration": 60, "users": 10, "spawn_rate": 50},    # Drop
        {"duration": 120, "users": 10, "spawn_rate": 2},    # Baseline
        {"duration": 60, "users": 100, "spawn_rate": 50},   # Spike again!
        {"duration": 120, "users": 100, "spawn_rate": 50},  # Hold spike
        {"duration": 60, "users": 0, "spawn_rate": 10},     # Ramp down
    ]
    
    def tick(self):
        run_time = self.get_run_time()
        
        for stage in self.stages:
            if run_time < stage["duration"]:
                return (stage["users"], stage["spawn_rate"])
            run_time -= stage["duration"]
        
        return None

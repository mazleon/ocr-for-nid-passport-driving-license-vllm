"""
Automated test runner for different load testing scenarios.

This script runs predefined test scenarios and generates reports.
"""

import subprocess
import sys
import time
from pathlib import Path
from datetime import datetime
import argparse


class LoadTestRunner:
    """Automated load test runner."""
    
    def __init__(self, host="http://localhost:8000", reports_dir="reports"):
        self.host = host
        self.reports_dir = Path(reports_dir)
        self.reports_dir.mkdir(parents=True, exist_ok=True)
    
    def run_test(self, test_name, users, spawn_rate, run_time, user_class=None):
        """
        Run a load test with specified parameters.
        
        Args:
            test_name: Name of the test (for reporting)
            users: Number of concurrent users
            spawn_rate: Users spawned per second
            run_time: Test duration (e.g., "5m", "30s")
            user_class: Specific user class to use (optional)
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = self.reports_dir / f"{test_name}_{timestamp}.html"
        csv_prefix = self.reports_dir / f"{test_name}_{timestamp}"
        
        print("=" * 80)
        print(f"Running {test_name}")
        print("=" * 80)
        print(f"Host: {self.host}")
        print(f"Users: {users}")
        print(f"Spawn Rate: {spawn_rate}/sec")
        print(f"Duration: {run_time}")
        print(f"Report: {report_file}")
        print("=" * 80)
        
        # Build locust command
        cmd = [
            "locust",
            "-f", "tests/locustfile.py",
            "--host", self.host,
            "--users", str(users),
            "--spawn-rate", str(spawn_rate),
            "--run-time", run_time,
            "--headless",
            "--html", str(report_file),
            "--csv", str(csv_prefix),
            "--loglevel", "INFO",
        ]
        
        if user_class:
            cmd.extend(["--class-name", user_class])
        
        try:
            # Run the test
            result = subprocess.run(cmd, check=True, capture_output=False)
            print(f"\n✅ Test completed successfully!")
            print(f"📊 Report saved to: {report_file}")
            return True
        
        except subprocess.CalledProcessError as e:
            print(f"\n❌ Test failed with error code {e.returncode}")
            return False
        
        except KeyboardInterrupt:
            print(f"\n⚠️  Test interrupted by user")
            return False
    
    def run_all_scenarios(self):
        """Run all predefined test scenarios."""
        scenarios = [
            {
                "name": "load_test",
                "description": "Load Test - Gradual ramp-up",
                "users": 50,
                "spawn_rate": 5,
                "run_time": "10m",
                "user_class": "LoadTestUser"
            },
            {
                "name": "soak_test",
                "description": "Soak Test - Sustained load",
                "users": 30,
                "spawn_rate": 3,
                "run_time": "30m",
                "user_class": "SoakTestUser"
            },
            {
                "name": "stress_test",
                "description": "Stress Test - Beyond capacity",
                "users": 100,
                "spawn_rate": 10,
                "run_time": "15m",
                "user_class": "StressTestUser"
            },
            {
                "name": "spike_test",
                "description": "Spike Test - Sudden bursts",
                "users": 100,
                "spawn_rate": 50,
                "run_time": "10m",
                "user_class": "SpikeTestUser"
            },
        ]
        
        results = []
        for scenario in scenarios:
            print(f"\n\n{'='*80}")
            print(f"SCENARIO: {scenario['description']}")
            print(f"{'='*80}\n")
            
            success = self.run_test(
                test_name=scenario['name'],
                users=scenario['users'],
                spawn_rate=scenario['spawn_rate'],
                run_time=scenario['run_time'],
                user_class=scenario.get('user_class')
            )
            
            results.append({
                "scenario": scenario['name'],
                "success": success
            })
            
            # Wait between tests
            if success:
                print("\nWaiting 30 seconds before next test...")
                time.sleep(30)
        
        # Print summary
        print("\n\n" + "=" * 80)
        print("TEST SUMMARY")
        print("=" * 80)
        for result in results:
            status = "✅ PASSED" if result['success'] else "❌ FAILED"
            print(f"{result['scenario']}: {status}")
        print("=" * 80)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Run OCR API load tests")
    parser.add_argument(
        "--host",
        default="http://localhost:8000",
        help="API host URL (default: http://localhost:8000)"
    )
    parser.add_argument(
        "--scenario",
        choices=["load", "soak", "stress", "spike", "all"],
        default="load",
        help="Test scenario to run (default: load)"
    )
    parser.add_argument(
        "--users",
        type=int,
        default=50,
        help="Number of concurrent users (default: 50)"
    )
    parser.add_argument(
        "--spawn-rate",
        type=int,
        default=5,
        help="Users spawned per second (default: 5)"
    )
    parser.add_argument(
        "--run-time",
        default="5m",
        help="Test duration, e.g., 5m, 30s (default: 5m)"
    )
    
    args = parser.parse_args()
    
    runner = LoadTestRunner(host=args.host)
    
    if args.scenario == "all":
        runner.run_all_scenarios()
    else:
        # Map scenario names to user classes
        user_classes = {
            "load": "LoadTestUser",
            "soak": "SoakTestUser",
            "stress": "StressTestUser",
            "spike": "SpikeTestUser",
        }
        
        runner.run_test(
            test_name=f"{args.scenario}_test",
            users=args.users,
            spawn_rate=args.spawn_rate,
            run_time=args.run_time,
            user_class=user_classes.get(args.scenario)
        )


if __name__ == "__main__":
    main()

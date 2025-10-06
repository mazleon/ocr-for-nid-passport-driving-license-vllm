"""
Analyze and visualize load test results.

This script processes Locust CSV output and generates performance reports.
"""

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import argparse
import json
from datetime import datetime


class PerformanceAnalyzer:
    """Analyze load test results and generate reports."""
    
    def __init__(self, csv_prefix):
        """
        Initialize analyzer with CSV file prefix.
        
        Args:
            csv_prefix: Path prefix for Locust CSV files (without _stats.csv suffix)
        """
        self.csv_prefix = Path(csv_prefix)
        self.stats_file = Path(f"{csv_prefix}_stats.csv")
        self.failures_file = Path(f"{csv_prefix}_failures.csv")
        self.exceptions_file = Path(f"{csv_prefix}_exceptions.csv")
        
        self.stats_df = None
        self.failures_df = None
        self.exceptions_df = None
    
    def load_data(self):
        """Load CSV data files."""
        if self.stats_file.exists():
            self.stats_df = pd.read_csv(self.stats_file)
            print(f"✅ Loaded stats: {len(self.stats_df)} rows")
        else:
            print(f"⚠️  Stats file not found: {self.stats_file}")
        
        if self.failures_file.exists():
            self.failures_df = pd.read_csv(self.failures_file)
            print(f"✅ Loaded failures: {len(self.failures_df)} rows")
        
        if self.exceptions_file.exists():
            self.exceptions_df = pd.read_csv(self.exceptions_file)
            print(f"✅ Loaded exceptions: {len(self.exceptions_df)} rows")
    
    def calculate_metrics(self):
        """Calculate key performance metrics."""
        if self.stats_df is None or self.stats_df.empty:
            print("⚠️  No stats data available")
            return None
        
        # Filter for aggregated row (Type == "Aggregated")
        agg_row = self.stats_df[self.stats_df['Type'] == 'Aggregated']
        
        if agg_row.empty:
            # Use last row if no aggregated row
            agg_row = self.stats_df.iloc[-1:]
        
        metrics = {
            "total_requests": int(agg_row['Request Count'].values[0]),
            "total_failures": int(agg_row['Failure Count'].values[0]),
            "failure_rate": float(agg_row['Failure Count'].values[0]) / max(float(agg_row['Request Count'].values[0]), 1) * 100,
            "avg_response_time_ms": float(agg_row['Average Response Time'].values[0]),
            "min_response_time_ms": float(agg_row['Min Response Time'].values[0]),
            "max_response_time_ms": float(agg_row['Max Response Time'].values[0]),
            "median_response_time_ms": float(agg_row['Median Response Time'].values[0]),
            "p95_response_time_ms": float(agg_row['95%'].values[0]) if '95%' in agg_row.columns else None,
            "p99_response_time_ms": float(agg_row['99%'].values[0]) if '99%' in agg_row.columns else None,
            "requests_per_sec": float(agg_row['Requests/s'].values[0]),
            "failures_per_sec": float(agg_row['Failures/s'].values[0]) if 'Failures/s' in agg_row.columns else 0,
        }
        
        # Calculate TPS (Transactions Per Second) - same as RPS for our case
        metrics["tps"] = metrics["requests_per_sec"]
        
        # Calculate success rate
        metrics["success_rate"] = 100 - metrics["failure_rate"]
        
        return metrics
    
    def print_summary(self, metrics):
        """Print performance metrics summary."""
        if not metrics:
            return
        
        print("\n" + "=" * 80)
        print("PERFORMANCE METRICS SUMMARY")
        print("=" * 80)
        
        print(f"\n📊 Request Statistics:")
        print(f"  Total Requests:        {metrics['total_requests']:,}")
        print(f"  Total Failures:        {metrics['total_failures']:,}")
        print(f"  Success Rate:          {metrics['success_rate']:.2f}%")
        print(f"  Failure Rate:          {metrics['failure_rate']:.2f}%")
        
        print(f"\n⚡ Throughput:")
        print(f"  Requests/sec (RPS):    {metrics['requests_per_sec']:.2f}")
        print(f"  Transactions/sec (TPS): {metrics['tps']:.2f}")
        print(f"  Failures/sec:          {metrics['failures_per_sec']:.2f}")
        
        print(f"\n⏱️  Response Times (ms):")
        print(f"  Average:               {metrics['avg_response_time_ms']:.2f} ms")
        print(f"  Minimum:               {metrics['min_response_time_ms']:.2f} ms")
        print(f"  Maximum:               {metrics['max_response_time_ms']:.2f} ms")
        print(f"  Median (50th %ile):    {metrics['median_response_time_ms']:.2f} ms")
        if metrics['p95_response_time_ms']:
            print(f"  95th Percentile:       {metrics['p95_response_time_ms']:.2f} ms")
        if metrics['p99_response_time_ms']:
            print(f"  99th Percentile:       {metrics['p99_response_time_ms']:.2f} ms")
        
        print("\n" + "=" * 80)
    
    def generate_charts(self, output_dir="reports/charts"):
        """Generate performance visualization charts."""
        if self.stats_df is None or self.stats_df.empty:
            print("⚠️  No data available for charts")
            return
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Filter out aggregated rows for time-series charts
        df = self.stats_df[self.stats_df['Type'] != 'Aggregated'].copy()
        
        if df.empty:
            print("⚠️  No time-series data available")
            return
        
        # Create figure with subplots
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Load Test Performance Analysis', fontsize=16, fontweight='bold')
        
        # Chart 1: Response Time Distribution
        ax1 = axes[0, 0]
        if 'Average Response Time' in df.columns:
            ax1.plot(df.index, df['Average Response Time'], label='Average', linewidth=2)
            ax1.plot(df.index, df['Median Response Time'], label='Median', linewidth=2)
            if '95%' in df.columns:
                ax1.plot(df.index, df['95%'], label='95th %ile', linewidth=2)
            ax1.set_xlabel('Sample')
            ax1.set_ylabel('Response Time (ms)')
            ax1.set_title('Response Time Over Test Duration')
            ax1.legend()
            ax1.grid(True, alpha=0.3)
        
        # Chart 2: Requests per Second
        ax2 = axes[0, 1]
        if 'Requests/s' in df.columns:
            ax2.plot(df.index, df['Requests/s'], color='green', linewidth=2)
            ax2.set_xlabel('Sample')
            ax2.set_ylabel('Requests/sec')
            ax2.set_title('Throughput (RPS/TPS)')
            ax2.grid(True, alpha=0.3)
        
        # Chart 3: Request Count
        ax3 = axes[1, 0]
        if 'Request Count' in df.columns:
            ax3.bar(df.index, df['Request Count'], color='blue', alpha=0.7)
            ax3.set_xlabel('Sample')
            ax3.set_ylabel('Request Count')
            ax3.set_title('Request Count per Sample')
            ax3.grid(True, alpha=0.3)
        
        # Chart 4: Failure Rate
        ax4 = axes[1, 1]
        if 'Failure Count' in df.columns and 'Request Count' in df.columns:
            failure_rate = (df['Failure Count'] / df['Request Count'].replace(0, 1)) * 100
            ax4.plot(df.index, failure_rate, color='red', linewidth=2)
            ax4.set_xlabel('Sample')
            ax4.set_ylabel('Failure Rate (%)')
            ax4.set_title('Failure Rate Over Time')
            ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        # Save chart
        chart_file = output_path / f"performance_charts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        plt.savefig(chart_file, dpi=300, bbox_inches='tight')
        print(f"📈 Charts saved to: {chart_file}")
        
        plt.close()
    
    def save_json_report(self, metrics, output_file="reports/metrics.json"):
        """Save metrics as JSON for further processing."""
        if not metrics:
            return
        
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "metrics": metrics,
        }
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"💾 JSON report saved to: {output_path}")
    
    def analyze(self, generate_charts=True, save_json=True):
        """Run complete analysis."""
        print("\n🔍 Analyzing load test results...")
        
        self.load_data()
        metrics = self.calculate_metrics()
        
        if metrics:
            self.print_summary(metrics)
            
            if save_json:
                self.save_json_report(metrics)
            
            if generate_charts:
                self.generate_charts()
        
        return metrics


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Analyze load test results")
    parser.add_argument(
        "csv_prefix",
        help="Path prefix for CSV files (e.g., reports/load_test_20250106_120000)"
    )
    parser.add_argument(
        "--no-charts",
        action="store_true",
        help="Skip chart generation"
    )
    parser.add_argument(
        "--no-json",
        action="store_true",
        help="Skip JSON report generation"
    )
    
    args = parser.parse_args()
    
    analyzer = PerformanceAnalyzer(args.csv_prefix)
    analyzer.analyze(
        generate_charts=not args.no_charts,
        save_json=not args.no_json
    )


if __name__ == "__main__":
    main()

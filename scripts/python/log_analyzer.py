#!/usr/bin/env python3
"""
Log Analyzer Utility
====================
Parses system logs (Syslog/Apache format) and generates statistical reports.
Demonstrates regex pattern matching and log analysis skills.

Author: Kyle Nye
Purpose: Portfolio demonstration of log parsing capabilities
"""

import argparse
import re
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from datetime import datetime


class LogAnalyzer:
    """Analyzes log files and extracts error statistics."""

    # Regex patterns for common log formats
    SYSLOG_PATTERN = r'(\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}).*?\[(INFO|WARN|WARNING|ERROR|CRITICAL|DEBUG)\]'
    APACHE_PATTERN = r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}).*?\[.*?\]\s+".*?"\s+(\d{3})'
    GENERIC_LEVEL_PATTERN = r'\b(INFO|WARN|WARNING|ERROR|CRITICAL|DEBUG)\b'

    def __init__(self, log_file_path):
        """Initialize the analyzer with a log file path."""
        self.log_file = Path(log_file_path)
        self.level_counts = Counter()
        self.ip_addresses = Counter()
        self.http_codes = Counter()
        self.total_lines = 0
        self.parsed_lines = 0

    def validate_file(self):
        """Validate that the log file exists and is readable."""
        if not self.log_file.exists():
            raise FileNotFoundError(f"Log file not found: {self.log_file}")

        if not self.log_file.is_file():
            raise ValueError(f"Path is not a file: {self.log_file}")

        # Test read permissions
        try:
            with open(self.log_file, 'r') as f:
                f.read(1)
        except PermissionError:
            raise PermissionError(f"Permission denied reading: {self.log_file}")
        except Exception as e:
            raise IOError(f"Error reading file: {e}")

    def parse_log(self):
        """Parse the log file and extract statistics."""
        try:
            with open(self.log_file, 'r', encoding='utf-8', errors='ignore') as f:
                for line_num, line in enumerate(f, 1):
                    self.total_lines += 1
                    line = line.strip()

                    if not line:
                        continue

                    # Extract log levels (INFO, WARN, ERROR, etc.)
                    level_match = re.search(self.GENERIC_LEVEL_PATTERN, line, re.IGNORECASE)
                    if level_match:
                        level = level_match.group(1).upper()
                        # Normalize WARNING to WARN
                        if level == 'WARNING':
                            level = 'WARN'
                        self.level_counts[level] += 1
                        self.parsed_lines += 1

                    # Extract IP addresses (for Apache logs or any log with IPs)
                    ip_pattern = r'\b(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})\b'
                    ip_matches = re.findall(ip_pattern, line)
                    for ip in ip_matches:
                        # Validate IP format (basic check)
                        octets = ip.split('.')
                        if all(0 <= int(octet) <= 255 for octet in octets):
                            self.ip_addresses[ip] += 1

                    # Extract HTTP status codes (for Apache/web server logs)
                    http_code_pattern = r'\s(\d{3})\s'
                    http_match = re.search(http_code_pattern, line)
                    if http_match:
                        self.http_codes[http_match.group(1)] += 1

        except Exception as e:
            raise IOError(f"Error parsing log file: {e}")

    def print_summary(self):
        """Print a formatted summary to console."""
        print("\n" + "="*60)
        print("LOG ANALYSIS REPORT")
        print("="*60)
        print(f"File: {self.log_file.name}")
        print(f"Total Lines: {self.total_lines}")
        print(f"Parsed Lines: {self.parsed_lines}")
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)

        # Log level summary
        if self.level_counts:
            print("\nLOG LEVEL DISTRIBUTION:")
            print("-" * 60)
            print(f"{'Level':<15} {'Count':<10} {'Percentage':<15}")
            print("-" * 60)

            for level in ['CRITICAL', 'ERROR', 'WARN', 'INFO', 'DEBUG']:
                count = self.level_counts.get(level, 0)
                percentage = (count / self.parsed_lines * 100) if self.parsed_lines > 0 else 0
                if count > 0:
                    print(f"{level:<15} {count:<10} {percentage:>6.2f}%")
            print("-" * 60)
            print(f"{'TOTAL':<15} {self.parsed_lines:<10} {'100.00%':>10}")
        else:
            print("\nNo log levels found in file.")

        # Top IP addresses
        if self.ip_addresses:
            print("\n\nTOP 10 IP ADDRESSES:")
            print("-" * 60)
            print(f"{'IP Address':<20} {'Occurrences':<15}")
            print("-" * 60)
            for ip, count in self.ip_addresses.most_common(10):
                print(f"{ip:<20} {count:<15}")

        # HTTP status codes summary
        if self.http_codes:
            print("\n\nHTTP STATUS CODE DISTRIBUTION:")
            print("-" * 60)
            print(f"{'Status Code':<15} {'Count':<15} {'Category':<20}")
            print("-" * 60)

            code_categories = {
                '2': 'Success',
                '3': 'Redirection',
                '4': 'Client Error',
                '5': 'Server Error'
            }

            for code in sorted(self.http_codes.keys()):
                count = self.http_codes[code]
                category = code_categories.get(code[0], 'Unknown')
                print(f"{code:<15} {count:<15} {category:<20}")

        print("\n" + "="*60 + "\n")

    def export_json(self, output_file=None):
        """Export analysis results to JSON format."""
        if output_file is None:
            output_file = self.log_file.stem + "_analysis.json"

        report = {
            "metadata": {
                "source_file": str(self.log_file),
                "analyzed_at": datetime.now().isoformat(),
                "total_lines": self.total_lines,
                "parsed_lines": self.parsed_lines
            },
            "log_levels": dict(self.level_counts),
            "top_ip_addresses": dict(self.ip_addresses.most_common(20)),
            "http_status_codes": dict(self.http_codes),
            "summary": {
                "critical_count": self.level_counts.get('CRITICAL', 0),
                "error_count": self.level_counts.get('ERROR', 0),
                "warn_count": self.level_counts.get('WARN', 0),
                "info_count": self.level_counts.get('INFO', 0)
            }
        }

        output_path = Path(output_file)
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2)
            print(f"JSON report exported to: {output_path.absolute()}")
        except Exception as e:
            print(f"Error exporting JSON: {e}", file=sys.stderr)


def main():
    """Main entry point for the log analyzer."""
    parser = argparse.ArgumentParser(
        description='Analyze system logs and generate statistical reports.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python log_analyzer.py --file /var/log/syslog
  python log_analyzer.py -f server.log --output analysis.json
  python log_analyzer.py -f apache.log -o report.json
        """
    )

    parser.add_argument(
        '-f', '--file',
        required=True,
        help='Path to the log file to analyze'
    )

    parser.add_argument(
        '-o', '--output',
        help='Output JSON file path (default: <logfile>_analysis.json)'
    )

    args = parser.parse_args()

    try:
        # Initialize analyzer
        analyzer = LogAnalyzer(args.file)

        # Validate file access
        print(f"Validating log file: {args.file}")
        analyzer.validate_file()

        # Parse the log file
        print(f"Parsing log file...")
        analyzer.parse_log()

        # Display summary
        analyzer.print_summary()

        # Export to JSON
        analyzer.export_json(args.output)

        return 0

    except FileNotFoundError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    except PermissionError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"UNEXPECTED ERROR: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

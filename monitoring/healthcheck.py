#!/usr/bin/env python3
"""
Monitoring script — polls /health, /ready, and /metrics
and prints a live dashboard in the terminal.

Usage:
    python monitoring/healthcheck.py
    python monitoring/healthcheck.py --url http://localhost:5000 --interval 10
"""
import urllib.request
import urllib.error
import json
import time
import sys
import argparse
from datetime import datetime

GREEN  = '\033[92m'
RED    = '\033[91m'
YELLOW = '\033[93m'
BLUE   = '\033[94m'
BOLD   = '\033[1m'
RESET  = '\033[0m'


def fetch(url, timeout=5):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            body = resp.read().decode()
            return resp.status, body
    except urllib.error.HTTPError as e:
        return e.code, ''
    except Exception as e:
        return None, str(e)


def check_health(base_url):
    status, body = fetch(f'{base_url}/health')
    if status == 200:
        data = json.loads(body)
        return True, data
    return False, {}


def check_ready(base_url):
    status, body = fetch(f'{base_url}/ready')
    if status == 200:
        data = json.loads(body)
        return True, data
    elif status == 503:
        data = json.loads(body) if body else {}
        return False, data
    return False, {}


def parse_metrics(text):
    metrics = {}
    for line in text.splitlines():
        if line.startswith('#') or not line.strip():
            continue
        parts = line.rsplit(' ', 1)
        if len(parts) == 2:
            metrics[parts[0].strip()] = parts[1].strip()
    return metrics


def print_dashboard(base_url, run_count):
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    alive, health = check_health(base_url)
    ready, readiness = check_ready(base_url)
    _, metrics_text = fetch(f'{base_url}/metrics')
    metrics = parse_metrics(metrics_text) if metrics_text else {}

    print('\033[2J\033[H', end='')   # clear screen
    print(f'{BOLD}{"─"*55}{RESET}')
    print(f'{BOLD}  Expense Tracker — Live Monitor{RESET}')
    print(f'  {base_url}  |  Poll #{run_count}  |  {now}')
    print(f'{BOLD}{"─"*55}{RESET}')

    # Liveness
    icon = f'{GREEN}●{RESET}' if alive else f'{RED}●{RESET}'
    label = f'{GREEN}ALIVE{RESET}' if alive else f'{RED}DOWN{RESET}'
    print(f'\n  {BOLD}Liveness{RESET}   {icon}  {label}')
    if alive:
        print(f'            Version : {health.get("version", "?")}')
        print(f'            Uptime  : {health.get("uptime", "?")}')

    # Readiness
    icon2 = f'{GREEN}●{RESET}' if ready else f'{YELLOW}●{RESET}'
    label2 = f'{GREEN}READY{RESET}' if ready else f'{YELLOW}NOT READY{RESET}'
    print(f'\n  {BOLD}Readiness{RESET}  {icon2}  {label2}')
    print(f'            Database: {readiness.get("database", "unknown")}')

    # Metrics
    print(f'\n  {BOLD}Metrics{RESET}')
    req   = metrics.get('expense_tracker_requests_total', 'N/A')
    errs  = metrics.get('expense_tracker_errors_total', 'N/A')
    up    = metrics.get('expense_tracker_uptime_seconds', 'N/A')
    print(f'            Requests : {BLUE}{req}{RESET}')
    print(f'            Errors   : {RED}{errs}{RESET}')
    print(f'            Uptime   : {up}s')

    print(f'\n{BOLD}{"─"*55}{RESET}')
    print(f'  Press Ctrl+C to stop monitoring')


def main():
    parser = argparse.ArgumentParser(description='Monitor Expense Tracker')
    parser.add_argument('--url',      default='http://localhost:5000')
    parser.add_argument('--interval', type=int, default=5,
                        help='Poll interval in seconds (default: 5)')
    args = parser.parse_args()

    print(f'Starting monitor for {args.url} (interval: {args.interval}s)...')
    run = 0
    try:
        while True:
            run += 1
            print_dashboard(args.url, run)
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print('\n\nMonitor stopped.')
        sys.exit(0)


if __name__ == '__main__':
    main()

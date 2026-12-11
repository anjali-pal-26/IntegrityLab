import argparse
import sys

from config import DEFAULT_MONITOR_PATH
from fim.baseline import create_baseline
from fim.database import init_db, save_scan
from fim.monitor import run_monitor
from fim.scanner import run_scan


def main():
    parser = argparse.ArgumentParser(description="IntegrityLab - File Integrity Checker")
    sub = parser.add_subparsers(dest="command", required=True)
    b = sub.add_parser("baseline", help="create a trusted baseline of a folder")
    b.add_argument("path", nargs="?", default=DEFAULT_MONITOR_PATH)
    sub.add_parser("scan", help="compare the folder with the baseline")
    sub.add_parser("monitor", help="watch the folder in real time")
    args = parser.parse_args()

    init_db()
    if args.command == "baseline":
        base = create_baseline(args.path)
        print(f"Baseline saved: {len(base['files'])} files in {base['root']}")
    elif args.command == "scan":
        result = run_scan()
        scan_id = save_scan(result, source="cli")
        print(f"Scan #{scan_id}: {result['total_files']} files, {len(result['changes'])} changes")
        for c in result["changes"]:
            print(f"  [{c['severity']:<6}] {c['change']:<8} {c['path']}")
        sys.exit(1 if result["changes"] else 0)
    elif args.command == "monitor":
        run_monitor()


if __name__ == "__main__":
    main()

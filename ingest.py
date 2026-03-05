"""
WoW TBC Adamantite Shuffle - CSV Ingest Script
Watches imports/ folder for Auctionator CSV exports and loads them into SQLite.
"""

import csv
import sys
import time
import shutil
import argparse
from pathlib import Path
from datetime import datetime

import db

# Directories
BASE_DIR = Path(__file__).parent
IMPORTS_DIR = BASE_DIR / "imports"
PROCESSED_DIR = BASE_DIR / "processed"


def ensure_directories():
    """Create import and processed directories if they don't exist."""
    IMPORTS_DIR.mkdir(exist_ok=True)
    PROCESSED_DIR.mkdir(exist_ok=True)


def is_file_already_processed(filename: str) -> bool:
    """Check if a file has already been processed by checking the database."""
    with db.get_connection() as conn:
        cursor = conn.execute(
            "SELECT 1 FROM snapshots WHERE source_filename = ?",
            (filename,)
        )
        return cursor.fetchone() is not None


def parse_auctionator_csv(filepath: Path) -> list:
    """
    Parse an Auctionator CSV export file.

    Expected format: "Price","Name","Owned?","Top?","Available"

    Returns:
        List of dicts with 'item_name', 'price_copper', 'available'
    """
    items = []

    with open(filepath, 'r', encoding='utf-8-sig') as f:
        # Try to detect the CSV format
        sample = f.read(1024)
        f.seek(0)

        # Check if it has headers
        has_header = 'Price' in sample or 'Name' in sample

        reader = csv.reader(f)

        if has_header:
            # Skip header row
            next(reader, None)

        for row in reader:
            if len(row) < 2:
                continue

            try:
                # Auctionator format: Price, Name, Owned?, Top?, Available
                price_str = row[0].strip().strip('"')
                item_name = row[1].strip().strip('"')

                # Parse available quantity (last column or 5th column)
                available = 1
                if len(row) >= 5:
                    try:
                        available = int(row[4].strip().strip('"'))
                    except (ValueError, IndexError):
                        available = 1

                # Parse price
                price_copper = db.parse_auctionator_price(price_str)

                if item_name and price_copper is not None:
                    items.append({
                        'item_name': item_name,
                        'price_copper': price_copper,
                        'available': available,
                    })

            except Exception as e:
                print(f"  Warning: Could not parse row {row}: {e}")
                continue

    return items


def ingest_file(filepath: Path) -> bool:
    """
    Ingest a single CSV file into the database.

    Returns:
        True if successful, False otherwise
    """
    filename = filepath.name

    # Check if already processed
    if is_file_already_processed(filename):
        print(f"  Skipping {filename} (already processed)")
        return False

    print(f"  Processing {filename}...")

    # Parse CSV
    items = parse_auctionator_csv(filepath)

    if not items:
        print(f"  Warning: No valid items found in {filename}")
        return False

    # Insert into database
    with db.get_connection() as conn:
        # Create snapshot
        cursor = conn.execute(
            "INSERT INTO snapshots (source_filename, timestamp) VALUES (?, ?)",
            (filename, datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        )
        snapshot_id = cursor.lastrowid

        # Insert prices
        for item in items:
            conn.execute(
                "INSERT INTO prices (snapshot_id, item_name, price_copper, available) VALUES (?, ?, ?, ?)",
                (snapshot_id, item['item_name'], item['price_copper'], item['available'])
            )

        conn.commit()

    print(f"  Loaded {len(items)} items from {filename}")

    # Move to processed folder
    dest = PROCESSED_DIR / filename
    if dest.exists():
        # Add timestamp to avoid overwriting
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest = PROCESSED_DIR / f"{filepath.stem}_{timestamp}{filepath.suffix}"

    shutil.move(str(filepath), str(dest))
    print(f"  Moved to {dest}")

    return True


def process_imports() -> int:
    """
    Process all CSV files in the imports folder.

    Returns:
        Number of files processed
    """
    ensure_directories()

    csv_files = list(IMPORTS_DIR.glob("*.csv"))

    if not csv_files:
        print("No CSV files found in imports/")
        return 0

    processed = 0
    for filepath in csv_files:
        if ingest_file(filepath):
            processed += 1

    return processed


def watch_imports(interval: float = 5.0):
    """
    Continuously watch the imports folder for new CSV files.

    Args:
        interval: Seconds between checks
    """
    print(f"Watching {IMPORTS_DIR} for new CSV files...")
    print("Press Ctrl+C to stop\n")

    try:
        # Use watchdog for efficient file system monitoring
        from watchdog.observers import Observer
        from watchdog.events import FileSystemEventHandler

        class CSVHandler(FileSystemEventHandler):
            def on_created(self, event):
                if event.is_directory:
                    return
                if event.src_path.endswith('.csv'):
                    # Wait a moment for file to be fully written
                    time.sleep(1)
                    filepath = Path(event.src_path)
                    if filepath.exists():
                        ingest_file(filepath)

            def on_moved(self, event):
                if event.is_directory:
                    return
                if event.dest_path.endswith('.csv'):
                    time.sleep(1)
                    filepath = Path(event.dest_path)
                    if filepath.exists():
                        ingest_file(filepath)

        observer = Observer()
        observer.schedule(CSVHandler(), str(IMPORTS_DIR), recursive=False)
        observer.start()

        # Process any existing files first
        process_imports()

        # Keep running until interrupted
        while True:
            time.sleep(1)

    except ImportError:
        # Fallback to polling if watchdog not available
        print("(watchdog not installed, using polling mode)")
        while True:
            process_imports()
            time.sleep(interval)

    except KeyboardInterrupt:
        print("\nStopping file watcher...")
        if 'observer' in dir():
            observer.stop()
            observer.join()


def main():
    parser = argparse.ArgumentParser(
        description="Ingest Auctionator CSV exports into the price database"
    )
    parser.add_argument(
        '--watch', '-w',
        action='store_true',
        help='Continuously watch for new files instead of processing once'
    )
    parser.add_argument(
        '--interval', '-i',
        type=float,
        default=5.0,
        help='Polling interval in seconds for watch mode (default: 5)'
    )

    args = parser.parse_args()

    # Initialize database
    db.init_db()

    if args.watch:
        watch_imports(args.interval)
    else:
        processed = process_imports()
        print(f"\nProcessed {processed} file(s)")


if __name__ == "__main__":
    main()

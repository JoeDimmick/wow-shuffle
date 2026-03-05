"""
WoW TBC Adamantite Shuffle - Database utilities
SQLite schema, connection handling, and price formatting.
"""

import sqlite3
from pathlib import Path
from typing import Optional
from contextlib import contextmanager

# Database file path (same directory as this file)
DB_PATH = Path(__file__).parent / "ah_prices.db"

# SQL Schema
SCHEMA = """
CREATE TABLE IF NOT EXISTS snapshots (
    snapshot_id INTEGER PRIMARY KEY,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    source_filename TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS prices (
    id INTEGER PRIMARY KEY,
    snapshot_id INTEGER REFERENCES snapshots(snapshot_id),
    item_name TEXT,
    price_copper INTEGER,
    available INTEGER
);

CREATE TABLE IF NOT EXISTS thresholds (
    id INTEGER PRIMARY KEY,
    item_name TEXT UNIQUE,
    buy_below_copper INTEGER,
    sell_above_copper INTEGER
);

CREATE INDEX IF NOT EXISTS idx_prices_snapshot ON prices(snapshot_id);
CREATE INDEX IF NOT EXISTS idx_prices_item ON prices(item_name);
CREATE INDEX IF NOT EXISTS idx_prices_snapshot_item ON prices(snapshot_id, item_name);
"""


def init_db() -> None:
    """Create database tables if they don't exist."""
    with get_connection() as conn:
        conn.executescript(SCHEMA)
        conn.commit()


@contextmanager
def get_connection():
    """Return a database connection as a context manager."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def copper_to_gold_str(copper: int, short: bool = False) -> str:
    """
    Convert copper amount to WoW gold string format.

    Args:
        copper: Amount in copper
        short: If True, return decimal format (24.94g), else full format (2g 49s 41c)

    Returns:
        Formatted gold string
    """
    if copper is None:
        return "N/A"

    copper = int(copper)
    negative = copper < 0
    copper = abs(copper)

    gold = copper // 10000
    silver = (copper % 10000) // 100
    copper_remainder = copper % 100

    sign = "-" if negative else ""

    if short:
        # Decimal format: 24.94g
        total_gold = copper / 10000
        return f"{sign}{total_gold:.2f}g"
    else:
        # Full format: 2g 49s 41c
        parts = []
        if gold > 0:
            parts.append(f"{gold}g")
        if silver > 0 or gold > 0:  # Show silver if there's gold or silver
            parts.append(f"{silver}s")
        parts.append(f"{copper_remainder}c")

        if not parts:
            return "0c"

        return sign + " ".join(parts)


def gold_to_copper(gold: float) -> int:
    """
    Convert gold float to copper integer.

    Args:
        gold: Amount in gold (e.g., 24.94)

    Returns:
        Amount in copper
    """
    return int(gold * 10000)


def parse_auctionator_price(price_str: str) -> Optional[int]:
    """
    Parse Auctionator price string to copper.

    Auctionator exports prices in copper as integers or in g/s/c format.
    Examples: "24941" (copper), "2g 49s 41c", "50s", "10g"

    Args:
        price_str: Price string from Auctionator CSV

    Returns:
        Price in copper, or None if unparseable
    """
    if not price_str:
        return None

    price_str = str(price_str).strip().strip('"')

    # Try direct integer parse (copper)
    try:
        return int(price_str)
    except ValueError:
        pass

    # Try parsing g/s/c format
    copper = 0
    price_str = price_str.lower()

    # Extract gold
    if 'g' in price_str:
        parts = price_str.split('g')
        try:
            gold_part = parts[0].strip().split()[-1] if ' ' in parts[0] else parts[0].strip()
            copper += int(gold_part) * 10000
        except (ValueError, IndexError):
            pass
        price_str = parts[1] if len(parts) > 1 else ""

    # Extract silver
    if 's' in price_str:
        parts = price_str.split('s')
        try:
            silver_part = parts[0].strip().split()[-1] if ' ' in parts[0] else parts[0].strip()
            copper += int(silver_part) * 100
        except (ValueError, IndexError):
            pass
        price_str = parts[1] if len(parts) > 1 else ""

    # Extract copper
    if 'c' in price_str:
        parts = price_str.split('c')
        try:
            copper_part = parts[0].strip().split()[-1] if ' ' in parts[0] else parts[0].strip()
            copper += int(copper_part)
        except (ValueError, IndexError):
            pass

    return copper if copper > 0 else None


# Snapshot operations
def get_all_snapshots() -> list:
    """Get all snapshots ordered by timestamp descending."""
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT snapshot_id, timestamp, source_filename FROM snapshots ORDER BY timestamp DESC"
        )
        return [dict(row) for row in cursor.fetchall()]


def get_snapshot_prices(snapshot_id: int) -> list:
    """Get all prices for a specific snapshot."""
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT item_name, price_copper, available FROM prices WHERE snapshot_id = ?",
            (snapshot_id,)
        )
        return [dict(row) for row in cursor.fetchall()]


def get_latest_prices() -> dict:
    """Get the latest price for each item from the most recent snapshot."""
    with get_connection() as conn:
        cursor = conn.execute("""
            SELECT p.item_name, p.price_copper, p.available
            FROM prices p
            INNER JOIN (SELECT MAX(snapshot_id) as max_id FROM snapshots) latest
            ON p.snapshot_id = latest.max_id
        """)
        return {row['item_name']: dict(row) for row in cursor.fetchall()}


def get_price_history(item_names: list) -> list:
    """Get price history for specified items across all snapshots."""
    if not item_names:
        return []

    placeholders = ','.join('?' * len(item_names))
    with get_connection() as conn:
        cursor = conn.execute(f"""
            SELECT s.timestamp, p.item_name, p.price_copper, p.available
            FROM prices p
            JOIN snapshots s ON p.snapshot_id = s.snapshot_id
            WHERE p.item_name IN ({placeholders})
            ORDER BY s.timestamp ASC
        """, item_names)
        return [dict(row) for row in cursor.fetchall()]


def get_rolling_averages(days: int = 7) -> dict:
    """Calculate rolling average prices over the last N days."""
    with get_connection() as conn:
        cursor = conn.execute(f"""
            SELECT p.item_name, AVG(p.price_copper) as avg_price, COUNT(*) as sample_count
            FROM prices p
            JOIN snapshots s ON p.snapshot_id = s.snapshot_id
            WHERE s.timestamp >= datetime('now', '-{days} days')
            GROUP BY p.item_name
        """)
        return {row['item_name']: dict(row) for row in cursor.fetchall()}


def get_day_of_week_averages() -> list:
    """Get average prices grouped by day of week."""
    with get_connection() as conn:
        cursor = conn.execute("""
            SELECT
                p.item_name,
                CAST(strftime('%w', s.timestamp) AS INTEGER) as day_of_week,
                AVG(p.price_copper) as avg_price,
                COUNT(*) as sample_count
            FROM prices p
            JOIN snapshots s ON p.snapshot_id = s.snapshot_id
            GROUP BY p.item_name, day_of_week
            ORDER BY p.item_name, day_of_week
        """)
        return [dict(row) for row in cursor.fetchall()]


# Threshold operations
def get_all_thresholds() -> list:
    """Get all price thresholds."""
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT id, item_name, buy_below_copper, sell_above_copper FROM thresholds"
        )
        return [dict(row) for row in cursor.fetchall()]


def set_threshold(item_name: str, buy_below_copper: Optional[int], sell_above_copper: Optional[int]) -> None:
    """Set or update a price threshold for an item."""
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO thresholds (item_name, buy_below_copper, sell_above_copper)
            VALUES (?, ?, ?)
            ON CONFLICT(item_name) DO UPDATE SET
                buy_below_copper = excluded.buy_below_copper,
                sell_above_copper = excluded.sell_above_copper
        """, (item_name, buy_below_copper, sell_above_copper))
        conn.commit()


def delete_threshold(item_name: str) -> None:
    """Delete a price threshold for an item."""
    with get_connection() as conn:
        conn.execute("DELETE FROM thresholds WHERE item_name = ?", (item_name,))
        conn.commit()


def get_threshold_alerts() -> list:
    """Get items that are currently breaching their thresholds."""
    latest_prices = get_latest_prices()
    thresholds = get_all_thresholds()

    alerts = []
    for threshold in thresholds:
        item_name = threshold['item_name']
        if item_name not in latest_prices:
            continue

        current_price = latest_prices[item_name]['price_copper']

        if threshold['buy_below_copper'] and current_price <= threshold['buy_below_copper']:
            alerts.append({
                'item_name': item_name,
                'alert_type': 'BUY',
                'current_price': current_price,
                'threshold': threshold['buy_below_copper'],
            })

        if threshold['sell_above_copper'] and current_price >= threshold['sell_above_copper']:
            alerts.append({
                'item_name': item_name,
                'alert_type': 'SELL',
                'current_price': current_price,
                'threshold': threshold['sell_above_copper'],
            })

    return alerts


# Initialize database on module import
init_db()

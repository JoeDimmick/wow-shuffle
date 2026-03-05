# WoW TBC Adamantite Shuffle Tracker

## Project Overview
A Streamlit dashboard for tracking WoW TBC auction house prices and calculating profitability for the Adamantite Shuffle gold-making strategy. Also includes cooking recipe profit analysis.

## Tech Stack
- **Python** with SQLite (via `sqlite3`)
- **Streamlit** for the dashboard UI
- **Pandas** for data manipulation
- **Plotly** for interactive charts
- **Watchdog** for file system monitoring (optional, falls back to polling)

## Running the App

```bash
# Install dependencies
pip install -r requirements.txt

# Launch the dashboard
python -m streamlit run dashboard.py
# Opens at http://localhost:8501

# Ingest CSV files once
python ingest.py

# Watch imports/ folder continuously
python ingest.py --watch
```

## File Structure

| File | Purpose |
|------|---------|
| `dashboard.py` | Main Streamlit app — 8 tabs |
| `db.py` | SQLite schema, queries, price formatting utilities |
| `config.py` | Item groups, prospect yields, DE rates, ring/cooking recipes |
| `ingest.py` | CSV parser and file watcher for Auctionator exports |
| `ah_prices.db` | SQLite database (auto-created) |
| `imports/` | Drop Auctionator CSV exports here (auto-created) |
| `processed/` | Processed CSVs moved here (auto-created) |

## Database Schema

```sql
snapshots (snapshot_id, timestamp, source_filename UNIQUE)
prices    (id, snapshot_id, item_name, price_copper INTEGER, available)
thresholds(id, item_name UNIQUE, buy_below_copper, sell_above_copper)
```

- All prices are stored in **copper** (integer)
- `db.copper_to_gold_str(copper)` converts to WoW display format: `2g 49s 41c`
- `db.gold_to_copper(gold)` converts float gold to copper int
- `db.parse_auctionator_price(str)` parses both raw copper strings and g/s/c format

## Dashboard Tabs

1. **Snapshot Browser** — browse historical price snapshots with group/search filters
2. **Price History** — interactive Plotly line chart for selected items over time
3. **Shuffle Calculator** — input ore cost, see expected gem yields and profit/loss from prospecting
4. **DE Ring Calculator** — craft cost vs expected disenchant value for 4 ring recipes
5. **Cooking Calculator** — raw material cost vs cooked food sell price for all TBC cooking recipes
6. **7-Day Averages** — current price vs 7-day rolling average with buy/sell signals
7. **Day of Week Analysis** — heatmaps and bar charts of prices by day of week
8. **Trend Alerts** — set per-item buy/sell thresholds; active alerts shown at dashboard top

## Config Constants (config.py)

- `ITEM_GROUPS` — dict mapping group names to item name lists (all tracked items)
- `CUT_TO_UNCUT` — maps cut gem names back to their uncut base gem
- `PROSPECT_YIELDS` — expected gem yields per 5 Adamantite Ore
- `DE_RATES` — disenchant outcome probabilities and quantities for green rings
- `RING_RECIPES` — material lists for 4 craftable rings (Adamantite Bar, green gems)
- `COOKING_RECIPES` — material costs and buffs for TBC cooking recipes
- `GROUP_COLORS` — hex colors per group for consistent display
- `get_item_group(item_name)` — returns the group name for an item
- `get_all_items()` — returns flat list of all tracked items

## Data Ingestion

Auctionator CSV format expected:
```csv
"Price","Name","Owned?","Top?","Available"
"24941","Adamantite Ore","","","156"
```

- Price can be raw copper integer or `2g 49s 41c` format
- Files in `imports/` are processed and moved to `processed/` after ingestion
- Duplicate detection via `source_filename UNIQUE` constraint in `snapshots` table
- Dashboard sidebar also supports direct paste import (no file needed)

## Key Patterns

- `db.get_connection()` is a context manager — always use `with db.get_connection() as conn:`
- `db.init_db()` is called on module import in `db.py` and again at dashboard startup (idempotent)
- Price history queries join `prices` → `snapshots` on `snapshot_id`
- Rolling averages use SQLite `datetime('now', '-N days')` for date filtering

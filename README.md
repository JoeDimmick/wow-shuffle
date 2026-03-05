# WoW TBC Adamantite Shuffle Price Tracker

Track auction house prices and calculate profitability for the World of Warcraft: The Burning Crusade "Adamantite Shuffle" gold-making strategy.

## Overview

The Adamantite Shuffle involves:
1. Buying Adamantite Ore
2. Prospecting it for gems
3. Selling blue gems (cut or uncut)
4. Using green gems to craft rings
5. Disenchanting rings for enchanting materials

This tool helps you track prices and determine when the shuffle is profitable.

## Features

- **CSV Ingestion**: Import Auctionator scan exports
- **7-Tab Dashboard**:
  - Snapshot Browser: View historical price data
  - Price History: Track prices over time with charts
  - Shuffle Calculator: Calculate prospecting profitability
  - DE Ring Calculator: Calculate ring crafting/DE profits
  - 7-Day Averages: Compare current prices to rolling averages
  - Day of Week Analysis: Find the best days to buy/sell
  - Trend Alerts: Set price thresholds for buy/sell notifications

## Installation

1. Clone or download this project

2. Install Python dependencies:
   ```bash
   cd D:/code/projects/wow_shuffle
   pip install -r requirements.txt
   ```

3. The database (`ah_prices.db`) will be created automatically on first run

## Usage

### Exporting from Auctionator

1. Open WoW and visit the Auction House
2. Open Auctionator addon
3. Run a **Full Scan** or search for specific items
4. Click **Export** in Auctionator
5. Choose CSV format and save the file
6. Copy/move the CSV file to the `imports/` folder

### Importing Price Data

**Process files once:**
```bash
python ingest.py
```

**Continuous file watcher:**
```bash
python ingest.py --watch
```

The ingest script will:
- Read CSV files from `imports/`
- Parse Auctionator format
- Store prices in SQLite database
- Move processed files to `processed/`

### Running the Dashboard

```bash
streamlit run dashboard.py
```

The dashboard opens at `http://localhost:8501`

## Folder Structure

```
wow_shuffle/
├── imports/           # Drop Auctionator CSV exports here
├── processed/         # Processed files moved here
├── config.py          # Item groupings & shuffle constants
├── db.py              # Database schema & utilities
├── ingest.py          # CSV file watcher/parser
├── dashboard.py       # Streamlit dashboard (7 tabs)
├── ah_prices.db       # SQLite database (auto-created)
├── requirements.txt   # Python dependencies
└── README.md          # This file
```

## CSV Format

Expected Auctionator export format:
```csv
"Price","Name","Owned?","Top?","Available"
"24941","Adamantite Ore","","","156"
"150000","Living Ruby","","","12"
```

Price can be in copper (integer) or gold format (e.g., "2g 49s 41c").

## Configuration

Edit `config.py` to customize:

- **ITEM_GROUPS**: Categories of tracked items
- **PROSPECT_YIELDS**: Expected gem yields per 5 ore
- **DE_RATES**: Disenchant outcomes for green rings
- **RING_RECIPES**: Craftable ring materials

Default prospect yields (per 5 ore):
- Green gems: ~0.9
- Blue gems: ~0.15
- Adamantite Powder: ~0.05

Default DE rates (TBC green rings):
- 75% chance: Arcane Dust (1-3)
- 20% chance: Lesser Planar Essence (1-2)
- 5% chance: Small Prismatic Shard

## Dashboard Tabs

### 1. Snapshot Browser
Browse historical snapshots with filtering by item group.

### 2. Price History
Multi-select items to view price trends over time with interactive Plotly charts.

### 3. Shuffle Calculator
Input ore costs and see expected profits from prospecting. Shows best gem cuts based on current prices.

### 4. DE Ring Calculator
Compare profitability of crafting Azure Moonstone Ring, Golden Draenite Ring, and Heavy Adamantite Ring for disenchanting.

### 5. 7-Day Averages
Compare current prices to 7-day rolling averages. Highlights items that are cheap (buy) or expensive (sell).

### 6. Day of Week Analysis
Heatmaps and bar charts showing average prices by day of week. Find the best days to buy ore and sell gems.

### 7. Trend Alerts
Set buy/sell thresholds per item. Active alerts shown at dashboard top when thresholds are breached.

## Price Display

Prices are shown in WoW format: `2g 49s 41c` (gold, silver, copper).

Negative profit is displayed with a minus sign: `-1g 50s 0c`

## Tips

1. **Import regularly**: Run scans at different times/days for better analysis
2. **Watch ore prices**: Buy ore when below 7-day average
3. **Check gem cuts**: Some cuts sell for significantly more than uncut gems
4. **Consider AH fees**: Actual profit will be ~5% less due to AH cut
5. **Factor in time**: The shuffle is time-intensive; set minimum profit thresholds

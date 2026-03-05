"""
WoW TBC Adamantite Shuffle - Streamlit Dashboard
7-tab price tracking and profitability analysis dashboard.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

import db
import config

# Page config
st.set_page_config(
    page_title="WoW TBC Adamantite Shuffle Tracker",
    page_icon="💎",
    layout="wide",
)

# Initialize database
db.init_db()

# Day names for display
DAY_NAMES = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']


def show_empty_state():
    """Display friendly message when no data exists."""
    st.info("📊 No price data found. Import your first Auctionator export to get started!")

    with st.expander("How to export from Auctionator"):
        st.markdown("""
        1. Open WoW and go to the Auction House
        2. Open Auctionator and run a **Full Scan** or search for items
        3. Click **Export** in Auctionator
        4. Save the CSV file to the `imports/` folder
        5. Run `python ingest.py` to load the data

        **Expected CSV format:**
        ```
        "Price","Name","Owned?","Top?","Available"
        "24941","Adamantite Ore","","","156"
        ```
        """)


def format_price_cell(copper: int) -> str:
    """Format copper value for table display."""
    return db.copper_to_gold_str(copper)


def get_group_color(item_name: str) -> str:
    """Get the color for an item based on its group."""
    group = config.get_item_group(item_name)
    return config.GROUP_COLORS.get(group, config.GROUP_COLORS["Unknown"])


# =============================================================================
# Sidebar: Import Data
# =============================================================================
with st.sidebar:
    st.header("Import Data")

    st.markdown("Paste Auctionator export data below:")

    paste_data = st.text_area(
        "CSV Data",
        height=200,
        placeholder='"Price","Name","Owned?","Top?","Available"\n"24941","Adamantite Ore","","","156"\n"150000","Living Ruby","","","12"',
        help="Paste your Auctionator CSV export here"
    )

    snapshot_name = st.text_input(
        "Snapshot Name",
        value=f"paste_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        help="Name for this import"
    )

    if st.button("Import Data", type="primary"):
        if paste_data.strip():
            import csv
            import io

            try:
                # Parse the pasted CSV
                reader = csv.reader(io.StringIO(paste_data.strip()))
                rows = list(reader)

                # Check for header
                if rows and ('Price' in rows[0] or 'Name' in rows[0]):
                    rows = rows[1:]  # Skip header

                items = []
                for row in rows:
                    if len(row) >= 2:
                        price_str = row[0].strip().strip('"')
                        item_name = row[1].strip().strip('"')
                        available = 1
                        if len(row) >= 5:
                            try:
                                available = int(row[4].strip().strip('"'))
                            except (ValueError, IndexError):
                                available = 1

                        price_copper = db.parse_auctionator_price(price_str)
                        if item_name and price_copper:
                            items.append({
                                'item_name': item_name,
                                'price_copper': price_copper,
                                'available': available,
                            })

                if items:
                    # Check if snapshot name already exists
                    with db.get_connection() as conn:
                        cursor = conn.execute(
                            "SELECT 1 FROM snapshots WHERE source_filename = ?",
                            (snapshot_name,)
                        )
                        if cursor.fetchone():
                            st.error(f"Snapshot '{snapshot_name}' already exists. Use a different name.")
                        else:
                            # Insert snapshot
                            cursor = conn.execute(
                                "INSERT INTO snapshots (source_filename, timestamp) VALUES (?, ?)",
                                (snapshot_name, datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
                            )
                            snapshot_id = cursor.lastrowid

                            # Insert prices
                            for item in items:
                                conn.execute(
                                    "INSERT INTO prices (snapshot_id, item_name, price_copper, available) VALUES (?, ?, ?, ?)",
                                    (snapshot_id, item['item_name'], item['price_copper'], item['available'])
                                )
                            conn.commit()

                            st.success(f"Imported {len(items)} items!")
                            st.rerun()
                else:
                    st.error("No valid items found in pasted data")

            except Exception as e:
                st.error(f"Error parsing data: {e}")
        else:
            st.warning("Please paste some data first")

    st.divider()
    st.caption("Or drop CSV files in `imports/` and run `python ingest.py`")

# Check for threshold alerts at the top
alerts = db.get_threshold_alerts()
if alerts:
    alert_container = st.container()
    with alert_container:
        for alert in alerts:
            if alert['alert_type'] == 'BUY':
                st.success(
                    f"🟢 **BUY ALERT:** {alert['item_name']} is at "
                    f"{db.copper_to_gold_str(alert['current_price'])} "
                    f"(below threshold of {db.copper_to_gold_str(alert['threshold'])})"
                )
            else:
                st.warning(
                    f"🔴 **SELL ALERT:** {alert['item_name']} is at "
                    f"{db.copper_to_gold_str(alert['current_price'])} "
                    f"(above threshold of {db.copper_to_gold_str(alert['threshold'])})"
                )

st.title("💎 WoW TBC Adamantite Shuffle Tracker")

# Create tabs
tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
    "📋 Snapshot Browser",
    "📈 Price History",
    "⛏️ Shuffle Calculator",
    "💍 DE Ring Calculator",
    "🍖 Cooking Calculator",
    "📊 7-Day Averages",
    "📅 Day of Week Analysis",
    "🔔 Trend Alerts",
])

# =============================================================================
# Tab 1: Snapshot Browser
# =============================================================================
with tab1:
    st.header("Snapshot Browser")

    snapshots = db.get_all_snapshots()

    if not snapshots:
        show_empty_state()
    else:
        # Snapshot selector
        snapshot_options = {
            f"{s['timestamp']} ({s['source_filename']})": s['snapshot_id']
            for s in snapshots
        }

        selected_snapshot_label = st.selectbox(
            "Select Snapshot",
            options=list(snapshot_options.keys()),
        )

        if selected_snapshot_label:
            snapshot_id = snapshot_options[selected_snapshot_label]
            prices = db.get_snapshot_prices(snapshot_id)

            if prices:
                # Convert to DataFrame
                df = pd.DataFrame(prices)
                df['group'] = df['item_name'].apply(config.get_item_group)
                df['price_formatted'] = df['price_copper'].apply(format_price_cell)

                # Filters
                col1, col2 = st.columns([1, 2])

                with col1:
                    groups = ['All'] + list(config.ITEM_GROUPS.keys())
                    selected_group = st.selectbox("Filter by Group", groups)

                with col2:
                    search_term = st.text_input(
                        "Search Items",
                        placeholder="e.g. blood garnet, living ruby...",
                        help="Filter items by name (case-insensitive)"
                    )

                # Apply filters
                if selected_group != 'All':
                    df = df[df['group'] == selected_group]

                if search_term:
                    df = df[df['item_name'].str.lower().str.contains(search_term.lower())]

                # Display table
                st.dataframe(
                    df[['item_name', 'price_formatted', 'available', 'group']].rename(columns={
                        'item_name': 'Item',
                        'price_formatted': 'Price',
                        'available': 'Available',
                        'group': 'Group',
                    }),
                    use_container_width=True,
                    hide_index=True,
                )

                st.caption(f"Showing {len(df)} items")

# =============================================================================
# Tab 2: Price History
# =============================================================================
with tab2:
    st.header("Price History")

    snapshots = db.get_all_snapshots()

    if len(snapshots) < 1:
        show_empty_state()
    else:
        # Item multi-select
        all_items = config.get_all_items()

        # Get items that actually have price data
        latest_prices = db.get_latest_prices()
        available_items = [item for item in all_items if item in latest_prices]

        # Default selection: Adamantite Ore if available
        default_items = ['Adamantite Ore'] if 'Adamantite Ore' in available_items else available_items[:1]

        selected_items = st.multiselect(
            "Select Items to Track",
            options=available_items,
            default=default_items,
        )

        if selected_items:
            history = db.get_price_history(selected_items)

            if history:
                df = pd.DataFrame(history)
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                df['price_gold'] = df['price_copper'] / 10000  # Convert to gold for chart

                # Create line chart
                fig = px.line(
                    df,
                    x='timestamp',
                    y='price_gold',
                    color='item_name',
                    markers=True,
                    title='Price History',
                    labels={
                        'timestamp': 'Date',
                        'price_gold': 'Price (gold)',
                        'item_name': 'Item',
                    },
                )

                fig.update_layout(
                    hovermode='x unified',
                    legend=dict(orientation='h', yanchor='bottom', y=1.02),
                )

                st.plotly_chart(fig, use_container_width=True)

                # Show data table
                with st.expander("View Raw Data"):
                    df['price_formatted'] = df['price_copper'].apply(format_price_cell)
                    st.dataframe(
                        df[['timestamp', 'item_name', 'price_formatted', 'available']].rename(columns={
                            'timestamp': 'Timestamp',
                            'item_name': 'Item',
                            'price_formatted': 'Price',
                            'available': 'Available',
                        }),
                        use_container_width=True,
                        hide_index=True,
                    )
            else:
                st.warning("No price history found for selected items")
        else:
            st.info("Select one or more items to view price history")

# =============================================================================
# Tab 3: Shuffle Profitability Calculator
# =============================================================================
with tab3:
    st.header("Adamantite Shuffle Profitability Calculator")

    latest_prices = db.get_latest_prices()

    if not latest_prices:
        show_empty_state()
    else:
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Input: Ore Cost")

            # Get current ore price if available
            ore_price = latest_prices.get('Adamantite Ore', {}).get('price_copper', 0)
            default_ore_cost = ore_price * 20 if ore_price else 0

            ore_cost_input = st.number_input(
                "Cost per 20 Adamantite Ore (in gold)",
                min_value=0.0,
                value=default_ore_cost / 10000,
                step=0.5,
                help="Enter the total cost for 20 ore (4 prospects)"
            )
            ore_cost_copper = db.gold_to_copper(ore_cost_input)

            if ore_price:
                st.caption(f"Current AH price: {db.copper_to_gold_str(ore_price)} per ore")

        with col2:
            st.subheader("Prospect Yield Rates (per 5 ore)")

            green_yield = st.number_input(
                "Green Gems",
                min_value=0.0,
                max_value=5.0,
                value=config.PROSPECT_YIELDS['green_gems_per_5_ore'],
                step=0.05,
            )
            blue_yield = st.number_input(
                "Blue Gems",
                min_value=0.0,
                max_value=1.0,
                value=config.PROSPECT_YIELDS['blue_gems_per_5_ore'],
                step=0.01,
            )
            powder_yield = st.number_input(
                "Adamantite Powder",
                min_value=0.0,
                max_value=1.0,
                value=config.PROSPECT_YIELDS['powder_per_5_ore'],
                step=0.01,
            )

        st.divider()

        # Calculate expected yields from 20 ore (4 prospects)
        prospects = 4  # 20 ore / 5 ore per prospect

        st.subheader("Expected Yields from 20 Ore")

        # Blue gems breakdown
        blue_gems = config.ITEM_GROUPS['Blue Gems (Uncut)']
        expected_blue_per_type = (blue_yield * prospects) / len(blue_gems)

        st.markdown("**Blue Gems:**")
        blue_gem_data = []
        total_blue_revenue = 0

        for gem in blue_gems:
            gem_price = latest_prices.get(gem, {}).get('price_copper', 0)
            expected_qty = expected_blue_per_type
            expected_revenue = gem_price * expected_qty
            total_blue_revenue += expected_revenue

            # Find best cut for this gem
            cut_group = f"{gem.split()[0]} {gem.split()[1] if len(gem.split()) > 1 else ''} Cuts".strip()
            if gem == "Living Ruby":
                cut_group = "Living Ruby Cuts"
            elif gem == "Star of Elune":
                cut_group = "Star of Elune Cuts"
            elif gem == "Noble Topaz":
                cut_group = "Noble Topaz Cuts"
            elif gem == "Nightseye":
                cut_group = "Nightseye Cuts"
            elif gem == "Dawnstone":
                cut_group = "Dawnstone Cuts"
            elif gem == "Talasite":
                cut_group = "Talasite Cuts"

            best_cut = None
            best_cut_price = 0
            cuts = config.ITEM_GROUPS.get(cut_group, [])
            for cut in cuts:
                cut_price = latest_prices.get(cut, {}).get('price_copper', 0)
                if cut_price > best_cut_price:
                    best_cut_price = cut_price
                    best_cut = cut

            blue_gem_data.append({
                'Gem': gem,
                'Expected Qty': f"{expected_qty:.3f}",
                'Unit Price': db.copper_to_gold_str(gem_price) if gem_price else 'N/A',
                'Expected Revenue': db.copper_to_gold_str(int(expected_revenue)) if gem_price else 'N/A',
                'Best Cut': best_cut or 'N/A',
                'Best Cut Price': db.copper_to_gold_str(best_cut_price) if best_cut_price else 'N/A',
            })

        st.dataframe(pd.DataFrame(blue_gem_data), use_container_width=True, hide_index=True)

        # Green gems breakdown
        green_gems = config.ITEM_GROUPS['Green Gems']
        expected_green_per_type = (green_yield * prospects) / len(green_gems)

        st.markdown("**Green Gems:**")
        green_gem_data = []
        total_green_revenue = 0

        for gem in green_gems:
            gem_price = latest_prices.get(gem, {}).get('price_copper', 0)
            expected_qty = expected_green_per_type
            expected_revenue = gem_price * expected_qty
            total_green_revenue += expected_revenue

            green_gem_data.append({
                'Gem': gem,
                'Expected Qty': f"{expected_qty:.3f}",
                'Unit Price': db.copper_to_gold_str(gem_price) if gem_price else 'N/A',
                'Expected Revenue': db.copper_to_gold_str(int(expected_revenue)) if gem_price else 'N/A',
            })

        st.dataframe(pd.DataFrame(green_gem_data), use_container_width=True, hide_index=True)

        # Adamantite Powder
        powder_price = latest_prices.get('Adamantite Powder', {}).get('price_copper', 0)
        expected_powder = powder_yield * prospects
        powder_revenue = powder_price * expected_powder

        st.markdown(f"**Adamantite Powder:** {expected_powder:.3f} expected → "
                    f"{db.copper_to_gold_str(int(powder_revenue)) if powder_price else 'N/A'}")

        # Summary
        st.divider()
        st.subheader("Profit/Loss Summary")

        total_revenue = total_blue_revenue + total_green_revenue + powder_revenue
        profit = total_revenue - ore_cost_copper

        col1, col2, col3 = st.columns(3)
        col1.metric("Ore Cost (20)", db.copper_to_gold_str(ore_cost_copper))
        col2.metric("Expected Revenue", db.copper_to_gold_str(int(total_revenue)))

        profit_color = "normal" if profit >= 0 else "inverse"
        col3.metric(
            "Profit/Loss",
            db.copper_to_gold_str(int(profit)),
            delta=f"{profit/10000:.2f}g" if profit != 0 else None,
            delta_color=profit_color
        )

        # Recommended Buy Price
        st.divider()
        st.subheader("Recommended Ore Buy Price")

        if total_revenue > 0:
            breakeven_per_ore = total_revenue / 20
            # Add a small profit margin suggestion (10% profit target)
            recommended_price = breakeven_per_ore * 0.9  # 10% below breakeven for profit

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Breakeven Price",
                db.copper_to_gold_str(int(breakeven_per_ore)),
                help="Max price per ore to not lose money"
            )

            col2.metric(
                "Recommended Buy",
                db.copper_to_gold_str(int(recommended_price)),
                help="Buy at this price for ~10% profit margin"
            )

            # Compare to current AH price
            if ore_price:
                price_diff = breakeven_per_ore - ore_price
                if ore_price <= recommended_price:
                    col3.metric(
                        "Current AH Price",
                        db.copper_to_gold_str(ore_price),
                        delta=f"BUY! {db.copper_to_gold_str(int(price_diff))} under breakeven",
                        delta_color="normal"
                    )
                    st.success(f"**BUY NOW** - Ore at {db.copper_to_gold_str(ore_price)} is below the recommended {db.copper_to_gold_str(int(recommended_price))}")
                elif ore_price <= breakeven_per_ore:
                    col3.metric(
                        "Current AH Price",
                        db.copper_to_gold_str(ore_price),
                        delta=f"{db.copper_to_gold_str(int(price_diff))} under breakeven",
                        delta_color="normal"
                    )
                    st.info(f"**Marginal** - Ore at {db.copper_to_gold_str(ore_price)} is profitable but below target margin")
                else:
                    col3.metric(
                        "Current AH Price",
                        db.copper_to_gold_str(ore_price),
                        delta=f"{db.copper_to_gold_str(int(-price_diff))} over breakeven",
                        delta_color="inverse"
                    )
                    st.warning(f"**DO NOT BUY** - Ore at {db.copper_to_gold_str(ore_price)} is above breakeven of {db.copper_to_gold_str(int(breakeven_per_ore))}")
            else:
                col3.metric("Current AH Price", "N/A")
        else:
            st.warning("Cannot calculate breakeven - no gem price data available")

# =============================================================================
# Tab 4: DE Ring Calculator
# =============================================================================
with tab4:
    st.header("Disenchant Ring Calculator")

    latest_prices = db.get_latest_prices()

    if not latest_prices:
        show_empty_state()
    else:
        st.markdown("Calculate profit from crafting and disenchanting TBC green rings.")

        # Show DE rates
        with st.expander("Disenchant Rates (TBC Green Rings)"):
            de_df = pd.DataFrame([
                {
                    'Material': mat,
                    'Chance': f"{rates['chance']*100:.0f}%",
                    'Quantity': f"{rates['min_qty']}-{rates['max_qty']}",
                    'Avg Qty': f"{rates['avg_qty']:.1f}",
                }
                for mat, rates in config.DE_RATES.items()
            ])
            st.dataframe(de_df, use_container_width=True, hide_index=True)

        st.divider()

        ring_results = []

        for ring_name, recipe in config.RING_RECIPES.items():
            st.subheader(f"{ring_name}")
            st.caption(f"Skill required: {recipe['skill_required']}")

            # Calculate material cost
            mat_cost = 0
            mat_breakdown = []

            for mat_name, qty in recipe['materials'].items():
                mat_price = latest_prices.get(mat_name, {}).get('price_copper', 0)
                mat_total = mat_price * qty
                mat_cost += mat_total
                mat_breakdown.append({
                    'Material': mat_name,
                    'Qty': qty,
                    'Unit Price': db.copper_to_gold_str(mat_price) if mat_price else 'N/A',
                    'Total': db.copper_to_gold_str(mat_total) if mat_price else 'N/A',
                })

            st.dataframe(pd.DataFrame(mat_breakdown), use_container_width=True, hide_index=True)

            # Calculate expected DE return
            expected_de_value = 0

            for mat, rates in config.DE_RATES.items():
                mat_price = latest_prices.get(mat, {}).get('price_copper', 0)
                expected_qty = rates['chance'] * rates['avg_qty']
                expected_de_value += mat_price * expected_qty

            profit = expected_de_value - mat_cost

            col1, col2, col3 = st.columns(3)
            col1.metric("Craft Cost", db.copper_to_gold_str(mat_cost))
            col2.metric("Expected DE Value", db.copper_to_gold_str(int(expected_de_value)))
            col3.metric(
                "Profit/Loss",
                db.copper_to_gold_str(int(profit)),
                delta_color="normal" if profit >= 0 else "inverse"
            )

            ring_results.append({
                'ring': ring_name,
                'cost': mat_cost,
                'de_value': expected_de_value,
                'profit': profit,
            })

            st.divider()

        # Summary: Best ring to craft
        if ring_results:
            best_ring = max(ring_results, key=lambda x: x['profit'])
            if best_ring['profit'] > 0:
                st.success(f"🏆 **Best ring to craft & DE:** {best_ring['ring']} "
                           f"({db.copper_to_gold_str(int(best_ring['profit']))} profit per ring)")
            else:
                st.warning("⚠️ No rings are currently profitable to craft and DE")

# =============================================================================
# Tab 5: Cooking Calculator
# =============================================================================
with tab5:
    st.header("Cooking Calculator")

    latest_prices = db.get_latest_prices()

    if not latest_prices:
        show_empty_state()
    else:
        st.markdown("Compare raw material costs vs cooked food prices to find profitable recipes.")

        cooking_data = []

        for food_name, recipe in config.COOKING_RECIPES.items():
            # Calculate material cost
            mat_cost = 0
            mat_list = []
            missing_mats = False

            for mat_name, qty in recipe['materials'].items():
                mat_price = latest_prices.get(mat_name, {}).get('price_copper', 0)
                if mat_price == 0:
                    missing_mats = True
                mat_cost += mat_price * qty
                mat_list.append(f"{qty}x {mat_name}")

            # Get cooked food price
            food_price = latest_prices.get(food_name, {}).get('price_copper', 0)

            # Calculate profit
            profit = food_price - mat_cost

            cooking_data.append({
                'Food': food_name,
                'Materials': ', '.join(mat_list),
                'Mat Cost': db.copper_to_gold_str(mat_cost) if mat_cost > 0 else 'N/A',
                'Food Price': db.copper_to_gold_str(food_price) if food_price > 0 else 'N/A',
                'Profit': db.copper_to_gold_str(profit) if (mat_cost > 0 and food_price > 0) else 'N/A',
                'Buff': recipe.get('buff', ''),
                'profit_copper': profit if (mat_cost > 0 and food_price > 0) else 0,
                'mat_cost_copper': mat_cost,
                'food_price_copper': food_price,
            })

        # Convert to DataFrame
        df = pd.DataFrame(cooking_data)

        # Summary: Best recipes to cook
        profitable = df[df['profit_copper'] > 0].sort_values('profit_copper', ascending=False)

        if not profitable.empty:
            st.success(f"**{len(profitable)} profitable recipes found!**")

            st.subheader("Most Profitable Recipes")
            top_5 = profitable.head(5)
            for _, row in top_5.iterrows():
                st.markdown(
                    f"**{row['Food']}** - {row['Profit']} profit "
                    f"(Mat: {row['Mat Cost']} → Sells: {row['Food Price']}) - *{row['Buff']}*"
                )
        else:
            st.warning("No profitable cooking recipes at current prices")

        st.divider()

        # Full table
        st.subheader("All Recipes")

        # Filter options
        show_profitable_only = st.checkbox("Show only profitable recipes", value=False)

        display_df = df.copy()
        if show_profitable_only:
            display_df = display_df[display_df['profit_copper'] > 0]

        # Sort by profit
        display_df = display_df.sort_values('profit_copper', ascending=False)

        st.dataframe(
            display_df[['Food', 'Materials', 'Mat Cost', 'Food Price', 'Profit', 'Buff']],
            use_container_width=True,
            hide_index=True,
        )

        st.caption(f"Showing {len(display_df)} recipes")

# =============================================================================
# Tab 6: 7-Day Rolling Averages
# =============================================================================
with tab6:
    st.header("7-Day Rolling Averages")

    latest_prices = db.get_latest_prices()
    rolling_avgs = db.get_rolling_averages(7)

    if not latest_prices or not rolling_avgs:
        show_empty_state()
    else:
        # Check if ore is cheap or expensive
        ore_current = latest_prices.get('Adamantite Ore', {}).get('price_copper')
        ore_avg = rolling_avgs.get('Adamantite Ore', {}).get('avg_price')

        if ore_current and ore_avg:
            diff_pct = ((ore_current - ore_avg) / ore_avg) * 100
            if diff_pct < -5:
                st.success(f"📉 **Adamantite Ore is CHEAP!** Current: {db.copper_to_gold_str(ore_current)} "
                           f"vs 7-day avg: {db.copper_to_gold_str(int(ore_avg))} ({diff_pct:+.1f}%)")
            elif diff_pct > 5:
                st.warning(f"📈 **Adamantite Ore is EXPENSIVE!** Current: {db.copper_to_gold_str(ore_current)} "
                           f"vs 7-day avg: {db.copper_to_gold_str(int(ore_avg))} ({diff_pct:+.1f}%)")
            else:
                st.info(f"📊 **Adamantite Ore is near average.** Current: {db.copper_to_gold_str(ore_current)} "
                        f"vs 7-day avg: {db.copper_to_gold_str(int(ore_avg))} ({diff_pct:+.1f}%)")

        st.divider()

        # Build comparison table
        comparison_data = []

        for item_name, price_data in latest_prices.items():
            current = price_data['price_copper']
            avg_data = rolling_avgs.get(item_name, {})
            avg_price = avg_data.get('avg_price')
            samples = avg_data.get('sample_count', 0)

            if avg_price and samples > 0:
                diff_pct = ((current - avg_price) / avg_price) * 100
                status = '🟢 Buy' if diff_pct < -5 else ('🔴 Sell' if diff_pct > 5 else '⚪ Hold')

                comparison_data.append({
                    'Item': item_name,
                    'Current': db.copper_to_gold_str(current),
                    '7-Day Avg': db.copper_to_gold_str(int(avg_price)),
                    'Diff %': f"{diff_pct:+.1f}%",
                    'Samples': samples,
                    'Signal': status,
                    'Group': config.get_item_group(item_name),
                })

        if comparison_data:
            df = pd.DataFrame(comparison_data)

            # Group filter
            groups = ['All'] + list(df['Group'].unique())
            selected_group = st.selectbox("Filter by Group", groups, key='avg_group_filter')

            if selected_group != 'All':
                df = df[df['Group'] == selected_group]

            # Sort by diff percentage
            st.dataframe(
                df.sort_values('Diff %'),
                use_container_width=True,
                hide_index=True,
            )

# =============================================================================
# Tab 7: Day of Week Analysis
# =============================================================================
with tab7:
    st.header("Day of Week Analysis")

    dow_data = db.get_day_of_week_averages()

    if not dow_data:
        show_empty_state()
    else:
        df = pd.DataFrame(dow_data)
        df['day_name'] = df['day_of_week'].apply(lambda x: DAY_NAMES[x])
        df['price_gold'] = df['avg_price'] / 10000

        # Ore price by day
        st.subheader("Adamantite Ore Price by Day")
        ore_df = df[df['item_name'] == 'Adamantite Ore']

        if not ore_df.empty:
            fig = px.bar(
                ore_df,
                x='day_name',
                y='price_gold',
                title='Average Adamantite Ore Price by Day of Week',
                labels={'day_name': 'Day', 'price_gold': 'Avg Price (gold)'},
                category_orders={'day_name': DAY_NAMES},
            )

            # Highlight min/max
            min_day = ore_df.loc[ore_df['price_gold'].idxmin(), 'day_name']
            max_day = ore_df.loc[ore_df['price_gold'].idxmax(), 'day_name']

            st.plotly_chart(fig, use_container_width=True)

            col1, col2 = st.columns(2)
            col1.success(f"💰 **Best day to BUY ore:** {min_day}")
            col2.warning(f"📈 **Most expensive day:** {max_day}")

        st.divider()

        # Blue gems by day
        st.subheader("Blue Gem Prices by Day")
        blue_gems = config.ITEM_GROUPS['Blue Gems (Uncut)']
        blue_df = df[df['item_name'].isin(blue_gems)]

        if not blue_df.empty:
            fig = px.bar(
                blue_df,
                x='day_name',
                y='price_gold',
                color='item_name',
                barmode='group',
                title='Average Blue Gem Prices by Day of Week',
                labels={'day_name': 'Day', 'price_gold': 'Avg Price (gold)', 'item_name': 'Gem'},
                category_orders={'day_name': DAY_NAMES},
            )

            st.plotly_chart(fig, use_container_width=True)

        # Heatmap of all items
        st.subheader("Price Heatmap (All Items)")

        pivot_df = df.pivot(index='item_name', columns='day_name', values='price_gold')
        # Reorder columns to match day order
        pivot_df = pivot_df.reindex(columns=DAY_NAMES)

        if not pivot_df.empty:
            fig = px.imshow(
                pivot_df,
                labels=dict(x="Day", y="Item", color="Price (gold)"),
                aspect='auto',
            )
            st.plotly_chart(fig, use_container_width=True)

# =============================================================================
# Tab 8: Trend Alerts
# =============================================================================
with tab8:
    st.header("Trend Alerts & Thresholds")

    st.markdown("Set price thresholds to get alerts when items are good to buy or sell.")

    # Current alerts
    alerts = db.get_threshold_alerts()
    if alerts:
        st.subheader("Active Alerts")
        for alert in alerts:
            if alert['alert_type'] == 'BUY':
                st.success(
                    f"🟢 **{alert['item_name']}** - Price dropped to "
                    f"{db.copper_to_gold_str(alert['current_price'])} "
                    f"(threshold: {db.copper_to_gold_str(alert['threshold'])})"
                )
            else:
                st.warning(
                    f"🔴 **{alert['item_name']}** - Price rose to "
                    f"{db.copper_to_gold_str(alert['current_price'])} "
                    f"(threshold: {db.copper_to_gold_str(alert['threshold'])})"
                )
        st.divider()

    # Add new threshold
    st.subheader("Add/Edit Threshold")

    all_items = config.get_all_items()
    latest_prices = db.get_latest_prices()

    col1, col2, col3 = st.columns(3)

    with col1:
        selected_item = st.selectbox("Select Item", options=all_items)
        if selected_item in latest_prices:
            current = latest_prices[selected_item]['price_copper']
            st.caption(f"Current price: {db.copper_to_gold_str(current)}")

    with col2:
        buy_below = st.number_input(
            "Buy Below (gold)",
            min_value=0.0,
            value=0.0,
            step=0.5,
            help="Alert when price drops below this value"
        )

    with col3:
        sell_above = st.number_input(
            "Sell Above (gold)",
            min_value=0.0,
            value=0.0,
            step=0.5,
            help="Alert when price rises above this value"
        )

    if st.button("Save Threshold"):
        buy_copper = db.gold_to_copper(buy_below) if buy_below > 0 else None
        sell_copper = db.gold_to_copper(sell_above) if sell_above > 0 else None

        if buy_copper or sell_copper:
            db.set_threshold(selected_item, buy_copper, sell_copper)
            st.success(f"Threshold saved for {selected_item}")
            st.rerun()
        else:
            st.error("Please set at least one threshold value")

    st.divider()

    # Existing thresholds
    st.subheader("Existing Thresholds")
    thresholds = db.get_all_thresholds()

    if thresholds:
        threshold_data = []
        for t in thresholds:
            threshold_data.append({
                'Item': t['item_name'],
                'Buy Below': db.copper_to_gold_str(t['buy_below_copper']) if t['buy_below_copper'] else '-',
                'Sell Above': db.copper_to_gold_str(t['sell_above_copper']) if t['sell_above_copper'] else '-',
            })

        st.dataframe(pd.DataFrame(threshold_data), use_container_width=True, hide_index=True)

        # Delete threshold
        delete_item = st.selectbox(
            "Select threshold to delete",
            options=[t['item_name'] for t in thresholds],
            key='delete_threshold'
        )
        if st.button("Delete Threshold", type="secondary"):
            db.delete_threshold(delete_item)
            st.success(f"Threshold deleted for {delete_item}")
            st.rerun()
    else:
        st.info("No thresholds configured yet. Add one above to get started.")


# Footer
st.divider()
st.caption("WoW TBC Adamantite Shuffle Tracker | Data from Auctionator exports")

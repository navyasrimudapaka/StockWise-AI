import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date

from forecasting import run_forecasting
from inventory import run_inventory
from optimizer import optimize_budget


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="StockWise AI",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# 2. COLOUR PALETTE AND CUSTOM CSS
# --------------------------------------------------

PALETTE_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: linear-gradient(135deg, #E5F0EC 0%, #DCEAE5 55%, #EAF1E8 100%);
        color: #173D38;
    }

    section.main .block-container {
        max-width: 1450px;
        padding: 2rem 2.5rem 3rem 2.5rem;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #103B3B 0%, #164C49 100%);
    }

    section[data-testid="stSidebar"] * {
        color: #F0FAF6 !important;
    }

    section[data-testid="stSidebar"] hr {
        border-color: #39635D;
    }

    .brand {
        font-size: 25px;
        font-weight: 800;
        color: #FFFFFF;
        margin-bottom: 3px;
    }

    .brand-sub {
        font-size: 12px;
        color: #B4D5CA;
    }

    .sidebar-tag {
        display: inline-block;
        margin-top: 18px;
        padding: 6px 12px;
        background: #285C52;
        color: #A8E8CF;
        border-radius: 20px;
        font-size: 11px;
        font-weight: 600;
    }

    .page-heading {
        font-size: 30px;
        font-weight: 800;
        color: #153D36;
        margin-bottom: 3px;
    }

    .page-subheading {
        font-size: 14px;
        color: #607E74;
        margin-bottom: 22px;
    }

    .section-heading {
        color: #173D38;
        font-size: 19px;
        font-weight: 700;
        margin-top: 12px;
        margin-bottom: 2px;
    }

    .section-description {
        color: #718C80;
        font-size: 12px;
        margin-bottom: 13px;
    }

    .sample-banner {
        background: #D1E9DF;
        border: 1px solid #A8D3C1;
        color: #185B48;
        padding: 11px 16px;
        border-radius: 10px;
        font-size: 12px;
        margin-bottom: 20px;
    }

    .kpi-card {
        background: linear-gradient(145deg, #FFFFFF 0%, #F0F8F3 100%);
        border: 1px solid #CFE3D8;
        border-radius: 16px;
        padding: 19px 20px;
        min-height: 132px;
        box-shadow: 0 5px 16px rgba(24, 76, 59, 0.07);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }

    .kpi-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 9px 22px rgba(24, 76, 59, 0.12);
    }

    .kpi-label {
        color: #638276;
        font-size: 12px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    .kpi-value {
        color: #164B40;
        font-size: 29px;
        font-weight: 800;
        margin-top: 12px;
    }

    .kpi-note {
        color: #81968B;
        font-size: 11px;
        margin-top: 5px;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(255, 255, 255, 0.82);
        border: 1px solid #D2E4D9;
        border-radius: 15px;
        box-shadow: 0 4px 14px rgba(24, 76, 59, 0.045);
    }

    .alert-box {
        background: #FFF7E8;
        border: 1px solid #F0DFB8;
        border-left: 4px solid #D99A37;
        border-radius: 9px;
        padding: 12px 15px;
        margin-bottom: 9px;
        color: #70552C;
        font-size: 13px;
    }

    .critical-alert {
        background: #FFF0EF;
        border-color: #F1CECB;
        border-left-color: #D85F5F;
        color: #963D3D;
    }

    .healthy-alert {
        background: #EAF6EF;
        border-color: #C8E5D1;
        border-left-color: #27966A;
        color: #28694B;
    }

    div[data-testid="stMetric"] {
        background: #F6FBF7;
        padding: 12px;
        border-radius: 10px;
    }

    @media (max-width: 768px) {
        section.main .block-container {
            padding: 1rem;
        }
    }
</style>
"""


def apply_styles():
    st.markdown(PALETTE_CSS, unsafe_allow_html=True)


# --------------------------------------------------
# 3. NAVIGATION AND OWNER PROMOTION SETTINGS
# --------------------------------------------------

PAGES = [
    "Dashboard",
    "Demand Forecast",
    "Inventory Management",
    "Expiry & Promotions",
    "Optimization",
    "Scenario Analysis"
]

PAGE_ICONS = {
    "Dashboard": "📊",
    "Demand Forecast": "📈",
    "Inventory Management": "📦",
    "Expiry & Promotions": "⏳",
    "Optimization": "🛒",
    "Scenario Analysis": "🔀"
}

WEEKDAYS = [
    "Monday", "Tuesday", "Wednesday", "Thursday",
    "Friday", "Saturday", "Sunday"
]


def render_sidebar():
    with st.sidebar:
        st.markdown(
            """
            <div class="brand">📦 StockWise AI</div>
            <div class="brand-sub">Intelligent Inventory Management</div>
            <span class="sidebar-tag">● LIVE DATA PROTOTYPE</span>
            """,
            unsafe_allow_html=True
        )

        st.divider()

        page = st.radio(
            "MAIN MENU",
            PAGES,
            format_func=lambda name: f"{PAGE_ICONS[name]}  {name}"
        )

        st.divider()
        st.markdown("**OWNER SETTINGS**")
        promotion_days = st.multiselect(
            "Select Promotion Days",
            options=WEEKDAYS,
            default=["Wednesday", "Saturday"],
            max_selections=2,
            help="The owner can select up to two promotion weekdays."
        )

        st.caption(
            "Selected promotion days: "
            + (", ".join(promotion_days) if promotion_days else "None")
        )

        st.divider()
        st.caption("Smart inventory. Better decisions.")
        st.caption("StockWise AI | Hackathon Prototype")

    return page, promotion_days


# --------------------------------------------------
# 4. LOAD CONNECTED MODULE DATA
# --------------------------------------------------

@st.cache_data(ttl=60, show_spinner="Loading StockWise AI data...")
def load_all_data(promotion_days):
    # The tuple is passed as a cache key and converted to a list for forecasting.
    forecast_results = run_forecasting(promotion_days=list(promotion_days))
    inventory_results = run_inventory()
    optimizer_results = optimize_budget()

    return forecast_results, inventory_results, optimizer_results


def money(value):
    return f"₹{float(value):,.2f}"


def section_title(title, description):
    st.markdown(
        f"""
        <div class="section-heading">{title}</div>
        <div class="section-description">{description}</div>
        """,
        unsafe_allow_html=True
    )


def show_kpi(label, value, note, icon):
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{icon} &nbsp; {label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def get_stock_view(inventory_results):
    stock = inventory_results["reorder_report"].copy()

    def status(row):
        stock_qty = row["current_stock"]
        demand = row["predicted_demand"]

        if stock_qty <= 0:
            return "Out of Stock"
        if demand > 0 and stock_qty <= demand:
            return "Critical"
        if demand > 0 and stock_qty <= 2 * demand:
            return "Low Stock"
        if demand > 0 and stock_qty >= 8 * demand:
            return "Overstock"
        return "Healthy"

    stock["stock_status"] = stock.apply(status, axis=1)
    stock["inventory_value"] = stock["current_stock"] * stock["unit_cost"]
    return stock


def show_data_error(error):
    st.error("StockWise AI could not load one of its data modules.")
    st.exception(error)
    st.info(
        "Check that forecasting.py, inventory.py, optimizer.py and the "
        "required CSV files are saved in the StockWise-AI project folder."
    )


# --------------------------------------------------
# 5. DASHBOARD
# --------------------------------------------------

def show_dashboard(
    forecast_results,
    inventory_results,
    optimizer_results,
    promotion_days
):
    sales = forecast_results["sales_data"].copy()
    forecast = forecast_results["forecast"].copy()
    stock = get_stock_view(inventory_results)
    expiry = inventory_results["expiry_report"]
    alerts = inventory_results["alerts"]

    st.markdown(
        '<div class="page-heading">Dashboard Overview</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="page-subheading">Live view of sales, demand, inventory health and purchasing decisions.</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="sample-banner">LIVE PROJECT DATA: Dashboard values are connected to your sales, batch inventory, forecasting and optimization modules.</div>',
        unsafe_allow_html=True
    )

    # Today's promotion-day status, based on the owner's selection.
    today_name = date.today().strftime("%A")
    if today_name in promotion_days:
        st.success(f"🏷️ Today is {today_name} — PROMOTION DAY!")
    else:
        st.info(f"Today is {today_name} — REGULAR SALES DAY.")

    st.caption(
        "Owner's selected promotion days: "
        + (", ".join(promotion_days) if promotion_days else "No promotion days selected")
    )

    total_stock = int(stock["current_stock"].sum())
    total_demand = int(forecast["predicted_demand"].sum())
    expiry_count = int(
        expiry["expiry_status"].astype(str).str.startswith(
            ("Critical", "Expiring", "Expired")
        ).sum()
    )
    reorder_count = int((stock["recommended_reorder"] > 0).sum())
    promo_days_count = int(
        forecast.loc[forecast["promotion"] == True, "date"].nunique()
    ) if "promotion" in forecast.columns else 0
    inventory_value = stock["inventory_value"].sum()

    metrics = [
        ("Total Products", f"{stock['product_id'].nunique()}", "Products tracked", "📦"),
        ("Inventory Value", money(inventory_value), "Estimated at unit cost", "💰"),
        ("Expiry Alerts", str(expiry_count), "Batch-level attention required", "⏳"),
        ("Forecast Demand", f"{total_demand:,} Units", "Next forecast period", "📈"),
        ("Reorder Required", str(reorder_count), "Products needing replenishment", "🛒"),
        ("Promotion Days", str(promo_days_count), "Promotional forecast days", "🏷️")
    ]

    for start in (0, 3):
        cols = st.columns(3)
        for col, item in zip(cols, metrics[start:start + 3]):
            with col:
                show_kpi(*item)

    st.write("")
    section_title(
        "Sales & Inventory Analytics",
        "Historical sales and current stock distribution."
    )

    left, right = st.columns([1.6, 1])
    with left:
        with st.container(border=True):
            st.markdown("**Historical Sales Trends**")
            sales["date"] = pd.to_datetime(sales["date"], errors="coerce")
            trend = sales.groupby("date", as_index=False)["units_sold"].sum()
            fig = px.line(
                trend, x="date", y="units_sold", markers=True,
                labels={"date": "Date", "units_sold": "Units Sold"},
                template="plotly_white"
            )
            fig.update_traces(line=dict(color="#0F8B83", width=3))
            fig.update_layout(height=310, margin=dict(l=10, r=10, t=15, b=10))
            st.plotly_chart(fig, use_container_width=True)

    with right:
        with st.container(border=True):
            st.markdown("**Inventory Status**")
            counts = (
                stock["stock_status"]
                .value_counts()
                .rename_axis("Status")
                .reset_index(name="Products")
            )
            fig = px.pie(
                counts, names="Status", values="Products", hole=0.62,
                color="Status",
                color_discrete_map={
                    "Healthy": "#1C9A79",
                    "Low Stock": "#E5A23C",
                    "Critical": "#DC6464",
                    "Out of Stock": "#B83B3B",
                    "Overstock": "#5386B8"
                }
            )
            fig.update_layout(height=310, margin=dict(l=10, r=10, t=15, b=10))
            st.plotly_chart(fig, use_container_width=True)

    section_title(
        "Product-wise Forecast Demand",
        "Predicted demand for each product across the forecast period."
    )
    demand = forecast.groupby(
        ["product_id"], as_index=False
    )["predicted_demand"].sum()
    demand = demand.merge(
        stock[["product_id", "product_name"]],
        on="product_id",
        how="left"
    )

    with st.container(border=True):
        fig = px.bar(
            demand.sort_values("predicted_demand"),
            x="predicted_demand",
            y="product_name",
            orientation="h",
            text="predicted_demand",
            color="predicted_demand",
            color_continuous_scale=["#BCE8DD", "#0F8B83"],
            labels={
                "predicted_demand": "Predicted Units",
                "product_name": "Product"
            }
        )
        fig.update_layout(
            height=360,
            template="plotly_white",
            coloraxis_showscale=False
        )
        st.plotly_chart(fig, use_container_width=True)

    section_title(
        "Inventory Overview",
        "Current stock, forecast demand, stock health and reorder recommendation."
    )
    display = stock[
        [
            "product_id", "product_name", "current_stock",
            "predicted_demand", "stock_status", "recommended_reorder"
        ]
    ].rename(columns={
        "product_id": "Product ID",
        "product_name": "Product",
        "current_stock": "Current Stock",
        "predicted_demand": "Forecast Demand",
        "stock_status": "Stock Status",
        "recommended_reorder": "Recommended Reorder"
    })
    st.dataframe(display, use_container_width=True, hide_index=True)

    section_title(
        "Inventory Alerts",
        "Batch expiry and replenishment alerts."
    )
    if alerts.empty:
        st.success("No active inventory alerts.")
    else:
        for _, alert in alerts.iterrows():
            st.warning(
                f"{alert['product_name']} ({alert['product_id']}) — "
                f"{alert['alert_type']}: {alert['message']}"
            )


# --------------------------------------------------
# 6. DEMAND FORECAST
# --------------------------------------------------

def show_demand_forecast(forecast_results, promotion_days):
    st.markdown(
        '<div class="page-heading">Demand Forecast</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="page-subheading">Seven-day product demand forecast generated by the forecasting module.</div>',
        unsafe_allow_html=True
    )

    forecast = forecast_results["forecast"].copy()
    impact = forecast_results["promotion_impact"].copy()
    accuracy = forecast_results["accuracy"]

    st.caption(
        "Promotion schedule selected by owner: "
        + (", ".join(promotion_days) if promotion_days else "No promotion days selected")
    )

    forecast["date"] = pd.to_datetime(forecast["date"], errors="coerce")
    daily = forecast.groupby(
        "date", as_index=False
    )["predicted_demand"].sum()

    a, b = st.columns(2)
    with a:
        st.metric("Forecast Units", f"{forecast['predicted_demand'].sum():,.0f}")
    with b:
        st.metric("Products Forecast", f"{forecast['product_id'].nunique()}")

    section_title(
        "Daily Demand Forecast",
        "Total predicted demand by forecast date."
    )
    fig = px.line(
        daily, x="date", y="predicted_demand",
        markers=True, template="plotly_white"
    )
    fig.update_traces(line=dict(color="#0F8B83", width=3))
    fig.update_layout(
        height=330,
        xaxis_title="Forecast Date",
        yaxis_title="Predicted Units"
    )
    st.plotly_chart(fig, use_container_width=True)

    section_title(
        "Product Forecast Details",
        "Predicted demand and promotion schedule."
    )
    st.dataframe(forecast, use_container_width=True, hide_index=True)

    section_title(
        "Promotion Impact",
        "Average daily demand with and without promotions."
    )
    if not impact.empty:
        st.dataframe(impact, use_container_width=True, hide_index=True)
        normal_col = "normal_demand"
        promo_col = "promotion_demand"

        if normal_col in impact.columns and promo_col in impact.columns:
            chart_data = impact.melt(
                id_vars=["product_id"],
                value_vars=[normal_col, promo_col],
                var_name="Demand Type",
                value_name="Average Units"
            )
            fig = px.bar(
                chart_data,
                x="product_id",
                y="Average Units",
                color="Demand Type",
                barmode="group"
            )
            fig.update_layout(template="plotly_white", height=330)
            st.plotly_chart(fig, use_container_width=True)

    section_title(
        "Forecast Accuracy",
        "Baseline holdout evaluation returned by forecasting.py."
    )

    if isinstance(accuracy, dict):

        # Overall MAPE
        overall_mape = accuracy.get("overall_mape", 0)

        st.metric(
            "Overall MAPE",
            f"{overall_mape:.2f}%"
        )

        # Product-wise accuracy
        product_accuracy = accuracy.get("product_accuracy")

        if isinstance(product_accuracy, str):
            from io import StringIO

            product_df = pd.read_csv(
                StringIO(product_accuracy),
                sep=r"\s+"
            )

            st.markdown("**Product-wise Forecast Accuracy**")

            st.dataframe(
                product_df,
                use_container_width=True,
                hide_index=True
            )

        elif isinstance(product_accuracy, pd.DataFrame):
            st.dataframe(
                product_accuracy,
                use_container_width=True,
                hide_index=True
            )

        st.caption(
            "MAPE (Mean Absolute Percentage Error) measures forecast error. "
            "Lower MAPE indicates better forecasting performance."
        )

    elif isinstance(accuracy, pd.DataFrame):
        st.dataframe(
            accuracy,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.write(accuracy)


# --------------------------------------------------
# 7. INVENTORY MANAGEMENT
# --------------------------------------------------

def show_inventory(inventory_results):
    st.markdown(
        '<div class="page-heading">Inventory Management</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="page-subheading">Product-level stock position and replenishment recommendations.</div>',
        unsafe_allow_html=True
    )

    stock = get_stock_view(inventory_results)
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Units in Stock", f"{stock['current_stock'].sum():,.0f}")
    c2.metric("Inventory Value", money(stock["inventory_value"].sum()))
    c3.metric(
        "Products to Reorder",
        int((stock["recommended_reorder"] > 0).sum())
    )

    section_title(
        "Product Stock Summary",
        "Aggregated stock from all available inventory batches."
    )
    st.dataframe(stock, use_container_width=True, hide_index=True)

    section_title(
        "Reorder Recommendations",
        "Replenishment calculated using forecast demand and current stock."
    )
    st.dataframe(
        inventory_results["reorder_report"],
        use_container_width=True,
        hide_index=True
    )


# --------------------------------------------------
# 8. EXPIRY & PROMOTIONS
# --------------------------------------------------

def show_expiry_promotions(inventory_results, forecast_results, promotion_days):
    st.markdown(
        '<div class="page-heading">Expiry & Promotions</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="page-subheading">Monitor expiry at batch level and review promotion impact on demand.</div>',
        unsafe_allow_html=True
    )

    expiry = inventory_results["expiry_report"].copy()
    impact = forecast_results["promotion_impact"].copy()

    st.caption(
        "Owner-selected promotion weekdays: "
        + (", ".join(promotion_days) if promotion_days else "None")
    )

    critical = expiry["expiry_status"].astype(str).str.startswith(
        ("Critical", "Expired")
    ).sum()
    soon = expiry["expiry_status"].astype(str).str.startswith(
        "Expiring"
    ).sum()

    a, b, c = st.columns(3)
    a.metric("Critical / Expired Batches", int(critical))
    b.metric("Expiring Soon Batches", int(soon))
    c.metric("Total Batches", len(expiry))

    section_title(
        "Batch Expiry Monitor",
        "Each batch is assessed independently using its expiry date."
    )
    st.dataframe(expiry, use_container_width=True, hide_index=True)

    section_title(
        "Promotion Impact",
        "Compare normal and promotion-period average daily demand."
    )
    st.dataframe(impact, use_container_width=True, hide_index=True)


# --------------------------------------------------
# 9. OPTIMIZATION
# --------------------------------------------------

def show_optimization(optimizer_results):
    st.markdown(
        '<div class="page-heading">Budget Optimization</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="page-subheading">Purchase allocation within the configured procurement budget.</div>',
        unsafe_allow_html=True
    )

    summary = optimizer_results["summary"]
    a, b, c = st.columns(3)
    a.metric("Total Budget", money(summary["total_budget"]))
    b.metric("Allocated Spending", money(summary["total_spending"]))
    c.metric("Remaining Budget", money(summary["remaining_budget"]))

    section_title(
        "Budget Allocation Report",
        "Recommended quantities and estimated purchase costs."
    )
    st.dataframe(
        optimizer_results["allocation_report"],
        use_container_width=True,
        hide_index=True
    )

    if summary["products_ordered"] == 0:
        st.info(
            "No purchase orders are recommended with the current stock and "
            "forecast demand. The budget remains unspent."
        )


# --------------------------------------------------
# 10. SCENARIO ANALYSIS
# --------------------------------------------------

def show_scenarios(inventory_results):
    st.markdown(
        '<div class="page-heading">Scenario Analysis</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="page-subheading">Test how higher demand could affect replenishment and budget usage.</div>',
        unsafe_allow_html=True
    )

    stock = inventory_results["reorder_report"].copy()

    multiplier = st.slider(
        "Demand increase scenario",
        min_value=1.0,
        max_value=3.0,
        value=1.5,
        step=0.1,
        help="This changes the forecast demand for this simulation only."
    )
    scenario_budget = st.number_input(
        "Scenario procurement budget (₹)",
        min_value=0,
        max_value=1000000,
        value=50000,
        step=5000
    )

    stock["scenario_demand"] = (
        stock["predicted_demand"] * multiplier
    ).round().astype(int)
    stock["scenario_reorder"] = (
        stock["scenario_demand"] - stock["current_stock"]
    ).clip(lower=0)
    stock["scenario_cost"] = (
        stock["scenario_reorder"] * stock["unit_cost"]
    )

    remaining = float(scenario_budget)
    allocations = []

    for _, row in stock.sort_values(
        "scenario_cost", ascending=False
    ).iterrows():
        required = int(row["scenario_reorder"])
        unit_cost = float(row["unit_cost"])
        qty = min(
            required,
            int(remaining // unit_cost)
        ) if unit_cost > 0 else 0
        spend = qty * unit_cost
        remaining -= spend

        allocations.append({
            "product_id": row["product_id"],
            "product_name": row["product_name"],
            "current_stock": row["current_stock"],
            "scenario_demand": row["scenario_demand"],
            "required_reorder": required,
            "allocated_quantity": qty,
            "estimated_cost": round(spend, 2)
        })

    allocation = pd.DataFrame(allocations)
    total_cost = allocation["estimated_cost"].sum()

    a, b, c = st.columns(3)
    a.metric(
        "Scenario Demand",
        f"{stock['scenario_demand'].sum():,.0f} units"
    )
    b.metric("Estimated Purchase", money(total_cost))
    c.metric("Budget Remaining", money(remaining))

    section_title(
        "Scenario Replenishment Plan",
        f"Demand multiplier: {multiplier:.1f}×"
    )
    st.dataframe(allocation, use_container_width=True, hide_index=True)
    st.caption(
        "Scenario results are simulations only. They do not change the "
        "source forecast or inventory files."
    )


# --------------------------------------------------
# 11. APPLICATION ENTRY POINT
# --------------------------------------------------

def main():
    apply_styles()
    selected_page, promotion_days = render_sidebar()

    try:
        # A tuple is hashable and works as a Streamlit cache argument.
        promotion_days_key = tuple(promotion_days)

        forecast_results, inventory_results, optimizer_results = (
            load_all_data(promotion_days_key)
        )

        if selected_page == "Dashboard":
            show_dashboard(
                forecast_results,
                inventory_results,
                optimizer_results,
                promotion_days
            )

        elif selected_page == "Demand Forecast":
            show_demand_forecast(forecast_results, promotion_days)

        elif selected_page == "Inventory Management":
            show_inventory(inventory_results)

        elif selected_page == "Expiry & Promotions":
            show_expiry_promotions(
                inventory_results,
                forecast_results,
                promotion_days
            )

        elif selected_page == "Optimization":
            show_optimization(optimizer_results)

        elif selected_page == "Scenario Analysis":
            show_scenarios(inventory_results)

    except Exception as error:
        show_data_error(error)


if __name__ == "__main__":
    main()

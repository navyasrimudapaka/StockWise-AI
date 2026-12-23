
import pandas as pd
from pathlib import Path


# ==========================================
# STOCKWISE AI
# INVENTORY MANAGEMENT MODULE
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

INVENTORY_FILE = DATA_DIR / "inventory_batches.csv"
FORECAST_FILE = DATA_DIR / "forecast_output.csv"


# ==========================================
# 1. LOAD INVENTORY DATA
# ==========================================

def load_inventory_data():

    if not INVENTORY_FILE.exists():
        raise FileNotFoundError(
            f"Inventory file not found: {INVENTORY_FILE}"
        )

    data = pd.read_csv(INVENTORY_FILE)

    required_columns = [
        "product_id",
        "product_name",
        "batch_id",
        "remaining_stock",
        "expiry_date",
        "unit_cost"
    ]

    missing = [
        col for col in required_columns
        if col not in data.columns
    ]

    if missing:
        raise ValueError(
            f"Missing inventory columns: {missing}"
        )

    data["remaining_stock"] = pd.to_numeric(
        data["remaining_stock"], errors="coerce"
    ).fillna(0)

    data["expiry_date"] = pd.to_datetime(
        data["expiry_date"], errors="coerce"
    )

    data["unit_cost"] = pd.to_numeric(
        data["unit_cost"], errors="coerce"
    )

    return data


# ==========================================
# 2. LOAD FORECAST DATA
# ==========================================

def load_forecast_data():

    if not FORECAST_FILE.exists():
        raise FileNotFoundError(
            f"Forecast file not found: {FORECAST_FILE}"
        )

    forecast = pd.read_csv(FORECAST_FILE)

    required_columns = [
        "product_id",
        "predicted_demand"
    ]

    missing = [
        col for col in required_columns
        if col not in forecast.columns
    ]

    if missing:
        raise ValueError(
            f"Missing forecast columns: {missing}"
        )

    forecast["predicted_demand"] = pd.to_numeric(
        forecast["predicted_demand"],
        errors="coerce"
    ).fillna(0)

    return forecast


# ==========================================
# 3. EXPIRY MONITORING
# ==========================================

def calculate_expiry_status(inventory, today=None):

    inventory = inventory.copy()

    if today is None:
        today = pd.Timestamp.today().normalize()
    else:
        today = pd.Timestamp(today).normalize()

    inventory["days_to_expiry"] = (
        inventory["expiry_date"] - today
    ).dt.days

    def get_status(row):

        if row["remaining_stock"] <= 0:
            return "No Stock"

        days = row["days_to_expiry"]

        if pd.isna(days):
            return "Unknown"

        if days < 0:
            return "Expired - Remove from Sale"

        elif days <= 7:
            return "Critical - 25% Discount"

        elif days <= 30:
            return "Expiring Soon - 15% Discount"

        return "Safe"

    inventory["expiry_status"] = inventory.apply(
        get_status, axis=1
    )

    return inventory


# ==========================================
# 4. AGGREGATE PRODUCT STOCK
# ==========================================

def calculate_current_stock(inventory):

    stock_summary = inventory.groupby(
        ["product_id", "product_name"],
        as_index=False
    ).agg(
        current_stock=("remaining_stock", "sum"),
        unit_cost=("unit_cost", "mean")
    )

    return stock_summary


# ==========================================
# 5. INVENTORY REORDER ANALYSIS
# ==========================================

def calculate_reorder_recommendations(
    inventory,
    forecast
):

    stock_summary = calculate_current_stock(inventory)

    demand_summary = forecast.groupby(
        "product_id",
        as_index=False
    ).agg(
        predicted_demand=("predicted_demand", "sum")
    )

    result = stock_summary.merge(
        demand_summary,
        on="product_id",
        how="left"
    )

    result["predicted_demand"] = (
        result["predicted_demand"].fillna(0)
    )

    # Stock remaining after expected 7-day sales
    result["projected_stock"] = (
        result["current_stock"]
        - result["predicted_demand"]
    )

    # Basic replenishment requirement
    result["recommended_reorder"] = (
        result["predicted_demand"]
        - result["current_stock"]
    ).clip(lower=0)

    # Priority classification
    def get_priority(row):

        stock = row["current_stock"]
        demand = row["predicted_demand"]

        if demand <= 0:
            return "Normal"

        if stock <= demand:
            return "Critical"

        elif stock <= demand * 2:
            return "High"

        return "Normal"

    result["priority"] = result.apply(
        get_priority, axis=1
    )

    result["estimated_reorder_cost"] = (
        result["recommended_reorder"]
        * result["unit_cost"]
    )

    return result


# ==========================================
# 6. INVENTORY ALERTS
# ==========================================

def generate_inventory_alerts(
    expiry_report,
    reorder_report
):

    alerts = []

    # Expiry alerts
    for _, row in expiry_report.iterrows():

        if row["remaining_stock"] <= 0:
            continue

        status = row["expiry_status"]

        if status.startswith("Expired"):
            alerts.append({
                "product_id": row["product_id"],
                "product_name": row["product_name"],
                "alert_type": "Expired Stock",
                "message": (
                    f"Batch {row['batch_id']} has expired."
                )
            })

        elif status.startswith("Critical"):
            alerts.append({
                "product_id": row["product_id"],
                "product_name": row["product_name"],
                "alert_type": "Expiry Warning",
                "message": (
                    f"Batch {row['batch_id']} is expiring soon."
                )
            })

        elif status.startswith("Expiring"):
            alerts.append({
                "product_id": row["product_id"],
                "product_name": row["product_name"],
                "alert_type": "Expiry Notice",
                "message": (
                    f"Batch {row['batch_id']} expires soon."
                )
            })

    # Reorder alerts
    for _, row in reorder_report.iterrows():

        if row["priority"] in ["Critical", "High"]:

            alerts.append({
                "product_id": row["product_id"],
                "product_name": row["product_name"],
                "alert_type": "Reorder Alert",
                "message": (
                    f"Recommended reorder: "
                    f"{int(row['recommended_reorder'])} units."
                )
            })

    return pd.DataFrame(alerts)


# ==========================================
# 7. MAIN INVENTORY FUNCTION
# ==========================================

def run_inventory(today=None):

    inventory = load_inventory_data()

    forecast = load_forecast_data()

    expiry_report = calculate_expiry_status(
        inventory, today=today
    )

    reorder_report = calculate_reorder_recommendations(
        inventory, forecast
    )

    alerts = generate_inventory_alerts(
        expiry_report, reorder_report
    )

    return {
        "inventory_data": inventory,
        "current_stock": calculate_current_stock(inventory),
        "expiry_report": expiry_report,
        "reorder_report": reorder_report,
        "alerts": alerts
    }


# ==========================================
# 8. TEST MODULE
# ==========================================

if __name__ == "__main__":

    results = run_inventory()

    print("\nCURRENT STOCK:")
    print(results["current_stock"].to_string(index=False))

    print("\nEXPIRY MONITORING:")
    print(
        results["expiry_report"][
            [
                "product_id",
                "batch_id",
                "remaining_stock",
                "days_to_expiry",
                "expiry_status"
            ]
        ].to_string(index=False)
    )

    print("\nREORDER RECOMMENDATIONS:")
    print(
        results["reorder_report"].to_string(index=False)
    )

    print("\nINVENTORY ALERTS:")

    if not results["alerts"].empty:
        print(results["alerts"].to_string(index=False))
    else:
        print("No inventory alerts.")

    print("\nInventory analysis completed successfully!")

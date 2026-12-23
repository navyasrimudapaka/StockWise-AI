
import pandas as pd
from pathlib import Path


# ==========================================
# STOCKWISE AI
# DEMAND FORECASTING MODULE
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

SALES_FILE = DATA_DIR / "sales_6_months.csv"
FORECAST_FILE = DATA_DIR / "forecast_output.csv"

# Default schedule (owner can change this in app.py)
DEFAULT_PROMOTION_DAYS = ["Wednesday", "Saturday"]

WEEKDAYS = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]


# ==========================================
# 1. LOAD SALES DATA
# ==========================================

def load_sales_data(file_path=SALES_FILE):

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Sales data not found: {file_path}"
        )

    data = pd.read_csv(file_path)

    data = data.rename(columns={
        "promotion_applied": "promotion",
        "unit_price": "price"
    })

    required_columns = [
        "date",
        "product_id",
        "product_name",
        "units_sold",
        "promotion"
    ]

    missing = [
        col for col in required_columns
        if col not in data.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    data["date"] = pd.to_datetime(
        data["date"],
        format="%d-%m-%Y",
        errors="coerce"
    )

    data["units_sold"] = pd.to_numeric(
        data["units_sold"],
        errors="coerce"
    )

    data["promotion"] = pd.to_numeric(
        data["promotion"],
        errors="coerce"
    ).fillna(0).astype(int)

    data = data.dropna(
        subset=["date", "product_id", "units_sold"]
    )

    return data


# ==========================================
# 2. CALCULATE PROMOTION IMPACT
# ==========================================

def calculate_promotion_impact(data):

    results = []

    for product_id in data["product_id"].unique():

        product_data = data[
            data["product_id"] == product_id
        ]

        normal_sales = product_data[
            product_data["promotion"] == 0
        ]["units_sold"].mean()

        promotion_sales = product_data[
            product_data["promotion"] == 1
        ]["units_sold"].mean()

        results.append({
            "product_id": product_id,

            "normal_demand": (
                normal_sales
                if pd.notna(normal_sales) else 0
            ),

            "promotion_demand": (
                promotion_sales
                if pd.notna(promotion_sales) else 0
            )
        })

    return pd.DataFrame(results)


# ==========================================
# 3. GENERATE 7-DAY FORECAST
# ==========================================

def generate_forecast(
    data,
    promotion_days=None,
    forecast_start=None,
    periods=7
):

    if promotion_days is None:
        promotion_days = DEFAULT_PROMOTION_DAYS

    # Validate promotion schedule
    promotion_days = [
        str(day).strip().title()
        for day in promotion_days
    ]

    invalid_days = [
        day for day in promotion_days
        if day not in WEEKDAYS
    ]

    if invalid_days:
        raise ValueError(
            f"Invalid promotion days: {invalid_days}"
        )

    if len(promotion_days) > 2:
        raise ValueError(
            "Maximum 2 promotion days can be selected per week."
        )

    if len(promotion_days) != len(set(promotion_days)):
        raise ValueError(
            "Duplicate promotion days are not allowed."
        )

    promotion_days = set(promotion_days)

    # Forecast starts tomorrow by default
    if forecast_start is None:
        forecast_start = (
            pd.Timestamp.today().normalize()
            + pd.Timedelta(days=1)
        )
    else:
        forecast_start = pd.Timestamp(forecast_start).normalize()

    forecast_dates = pd.date_range(
        start=forecast_start,
        periods=periods
    )

    forecast_rows = []

    for product_id in data["product_id"].unique():

        product_data = data[
            data["product_id"] == product_id
        ]

        normal_sales = product_data[
            product_data["promotion"] == 0
        ]["units_sold"].mean()

        promotion_sales = product_data[
            product_data["promotion"] == 1
        ]["units_sold"].mean()

        if pd.isna(normal_sales):
            normal_sales = product_data["units_sold"].mean()

        if pd.isna(promotion_sales):
            promotion_sales = normal_sales

        # Check every forecast date against owner's schedule
        for day, forecast_date in enumerate(
            forecast_dates, start=1
        ):

            day_name = forecast_date.strftime("%A")

            is_promotion = day_name in promotion_days

            if is_promotion:
                demand = promotion_sales
                status = "Promotion"
            else:
                demand = normal_sales
                status = "Normal"

            forecast_rows.append({
                "date": forecast_date.strftime("%Y-%m-%d"),
                "product_id": product_id,
                "day": day_name,
                "promotion": is_promotion,
                "promotion_status": status,
                "predicted_demand": max(
                    0, round(demand)
                )
            })

    return pd.DataFrame(forecast_rows)


# ==========================================
# 4. FORECAST ACCURACY (MAPE)
# ==========================================

def calculate_forecast_accuracy(data):

    errors = []
    product_results = []

    for product_id in data["product_id"].unique():

        product_data = data[
            data["product_id"] == product_id
        ].sort_values("date")

        if len(product_data) <= 7:
            continue

        train_data = product_data.iloc[:-7]
        test_data = product_data.iloc[-7:]

        predicted = train_data["units_sold"].mean()

        actual_values = test_data["units_sold"].tolist()

        product_errors = []

        for actual in actual_values:

            if actual != 0:
                error = abs(
                    (actual - predicted) / actual
                ) * 100

                product_errors.append(error)
                errors.append(error)

        product_mape = (
            sum(product_errors) / len(product_errors)
            if product_errors else None
        )

        product_results.append({
            "product_id": product_id,
            "predicted_average": round(predicted, 2),
            "MAPE": (
                round(product_mape, 2)
                if product_mape is not None else None
            )
        })

    overall_mape = (
        sum(errors) / len(errors)
        if errors else None
    )

    return {
        "overall_mape": (
            round(overall_mape, 2)
            if overall_mape is not None else None
        ),
        "product_accuracy": pd.DataFrame(product_results)
    }


# ==========================================
# 5. SAVE FORECAST
# ==========================================

def save_forecast(forecast, file_path=FORECAST_FILE):

    file_path = Path(file_path)

    file_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    forecast.to_csv(file_path, index=False)

    return file_path


# ==========================================
# 6. MAIN FUNCTION
# ==========================================

def run_forecasting(
    promotion_days=None,
    forecast_start=None
):

    data = load_sales_data()

    promotion_impact = calculate_promotion_impact(data)

    forecast = generate_forecast(
        data,
        promotion_days=promotion_days,
        forecast_start=forecast_start
    )

    accuracy = calculate_forecast_accuracy(data)

    save_forecast(forecast)

    return {
        "sales_data": data,
        "promotion_impact": promotion_impact,
        "forecast": forecast,
        "accuracy": accuracy
    }


# ==========================================
# 7. TEST MODULE DIRECTLY
# ==========================================

if __name__ == "__main__":

    results = run_forecasting()

    print("\nPROMOTION IMPACT:")
    print(
        results["promotion_impact"].to_string(index=False)
    )

    print("\n7-DAY DEMAND FORECAST:")
    print(
        results["forecast"].to_string(index=False)
    )

    print("\nFORECAST ACCURACY:")
    print(
        results["accuracy"]["product_accuracy"].to_string(
            index=False
        )
    )

    print(
        "\nOverall MAPE:",
        results["accuracy"]["overall_mape"],
        "%"
    )

    print("\nForecast saved successfully!")


import pandas as pd

from inventory import run_inventory


# ==========================================
# STOCKWISE AI
# BUDGET OPTIMIZATION MODULE
# ==========================================

BUDGET = 50000


def optimize_budget(budget=BUDGET):

    results = run_inventory()

    reorder = results["reorder_report"].copy()

    priority_order = {
        "Critical": 1,
        "High": 2,
        "Normal": 3
    }

    reorder["priority_rank"] = (
        reorder["priority"].map(priority_order)
    )

    reorder = reorder.sort_values(
        by=["priority_rank", "estimated_reorder_cost"],
        ascending=[True, False]
    )

    remaining_budget = float(budget)

    allocations = []

    for _, row in reorder.iterrows():

        required_qty = int(row["recommended_reorder"])
        unit_cost = float(row["unit_cost"])

        allocated_qty = 0

        if required_qty > 0 and unit_cost > 0:

            affordable_qty = int(
                remaining_budget // unit_cost
            )

            allocated_qty = min(
                required_qty,
                affordable_qty
            )

        allocated_cost = allocated_qty * unit_cost

        remaining_budget -= allocated_cost

        allocations.append({
            "product_id": row["product_id"],
            "product_name": row["product_name"],
            "priority": row["priority"],
            "required_quantity": required_qty,
            "allocated_quantity": allocated_qty,
            "unit_cost": unit_cost,
            "allocated_cost": round(allocated_cost, 2),
            "status": (
                "No Order Required"
                if required_qty == 0
                else "Fully Allocated"
                if allocated_qty == required_qty
                else "Partially Allocated"
                if allocated_qty > 0
                else "No Order Required"
                if required_qty == 0
                else "Budget Insufficient"
            )
        })

    allocation_report = pd.DataFrame(allocations)

    total_spending = allocation_report[
        "allocated_cost"
    ].sum()

    summary = {
        "total_budget": float(budget),
        "total_spending": round(total_spending, 2),
        "remaining_budget": round(
            budget - total_spending, 2
        ),
        "total_products": len(allocation_report),
        "products_ordered": int(
            (allocation_report["allocated_quantity"] > 0).sum()
        )
    }

    return {
        "allocation_report": allocation_report,
        "summary": summary
    }


# ==========================================
# TEST MODULE
# ==========================================

if __name__ == "__main__":

    result = optimize_budget()

    print("\nBUDGET ALLOCATION REPORT")

    print(
        result["allocation_report"].to_string(index=False)
    )

    print("\nBUDGET SUMMARY")

    for key, value in result["summary"].items():
        print(f"{key}: {value}")

    print("\nBudget optimization completed successfully!")

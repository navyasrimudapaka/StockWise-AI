StockWise AI

AI-Powered Inventory and Demand Forecasting System

About the Project

StockWise AI is an intelligent inventory management prototype designed to help businesses make better inventory decisions using sales data, demand forecasting, inventory analysis, and optimization.

Key Features

- Dashboard: Displays important inventory and business insights.
- Demand Forecasting: Analyzes historical sales data to estimate future product demand.
- Inventory Management: Tracks product inventory and stock-related information.
- Expiry & Promotions Optimization: Analyzes expiry-related inventory and promotion opportunities.
- Scenario Analysis: Helps explore different inventory and demand scenarios.

Technologies Used

- Python
- Streamlit
- Pandas
- NumPy
- CSV datasets

Project Structure

StockWise-AI/
├── app.py
├── forecasting.py
├── inventory.py
├── optimizer.py
├── data/
│   ├── products.csv
│   ├── sales.csv
│   ├── sales_6_months.csv
│   ├── inventory_batches.csv
│   └── forecast_output.csv
├── requirements.txt
└── README.md

Installation and Execution

1. Clone the repository.
2. Install the required dependencies:

pip install -r requirements.txt

3. Run the application:

streamlit run app.py

Data

The prototype uses CSV datasets for product information, historical sales, inventory batches, and forecast results.

Project Status

Developed as a prototype for IGNITE 2026 Hackathon.

Team

Developed collaboratively by a team of three members.
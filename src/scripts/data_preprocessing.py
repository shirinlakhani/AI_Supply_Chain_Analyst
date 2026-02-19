import pandas as pd
import os

RAW_DATA_PATH = "data/raw/"
PROCESSED_DATA_PATH = "data/processed/"
os.makedirs(PROCESSED_DATA_PATH, exist_ok=True)

# Load raw data
df_products = pd.read_csv(os.path.join(RAW_DATA_PATH, "products.csv"))
df_orders = pd.read_csv(os.path.join(RAW_DATA_PATH, "orders.csv"))
df_customers = pd.read_csv(os.path.join(RAW_DATA_PATH, "customers.csv"))
df_sales = pd.read_csv(os.path.join(RAW_DATA_PATH, "sales_history.csv"))

# Example preprocessing steps
df_orders["OrderDate"] = pd.to_datetime(df_orders["OrderDate"])
df_orders["DeliveryDate"] = pd.to_datetime(df_orders["DeliveryDate"])
df_sales["Date"] = pd.to_datetime(df_sales["Date"])

# Merge orders with product info
df_orders = df_orders.merge(df_products[["SKU", "Category", "LeadTimeDays"]], on="SKU", how="left")
df_orders = df_orders.merge(df_customers, on="CustomerID", how="left")

# Save processed datasets
df_orders.to_csv(os.path.join(PROCESSED_DATA_PATH, "orders_processed.csv"), index=False)
df_sales.to_csv(os.path.join(PROCESSED_DATA_PATH, "sales_processed.csv"), index=False)

print("Data preprocessing complete! Processed files saved in data/processed/")

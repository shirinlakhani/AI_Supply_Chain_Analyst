import pandas as pd
import random
from faker import Faker
from datetime import datetime, timedelta
import numpy as np
import os

fake = Faker()
random.seed(42)
np.random.seed(42)

# -----------------------
# PARAMETERS
# -----------------------
NUM_PRODUCTS = 50
NUM_SUPPLIERS = 10
NUM_CUSTOMERS = 30
NUM_ORDERS = 200
SALES_HISTORY_DAYS = 180  # 6 months daily sales

categories = ["Electronics", "Home", "Grocery", "Clothing", "Toys"]
shipping_modes = ["Air", "Ground", "Sea"]

# -----------------------
# CREATE DATA FOLDER
# -----------------------
RAW_DATA_PATH = "data/raw/"
os.makedirs(RAW_DATA_PATH, exist_ok=True)

# -----------------------
# 1. PRODUCTS & INVENTORY
# -----------------------
products = []
for i in range(NUM_PRODUCTS):
    sku = f"SKU{i+1:03d}"
    product_name = fake.word().title() + " " + fake.word().title()
    category = random.choice(categories)
    inventory_qty = random.randint(50, 500)
    avg_daily_sales = round(random.uniform(5, 30), 2)
    lead_time_days = random.randint(1, 14)
    safety_stock = random.randint(10, 50)
    
    products.append({
        "SKU": sku,
        "ProductName": product_name,
        "Category": category,
        "InventoryQty": inventory_qty,
        "AvgDailySales": avg_daily_sales,
        "LeadTimeDays": lead_time_days,
        "SafetyStock": safety_stock
    })

df_products = pd.DataFrame(products)
df_products.to_csv(os.path.join(RAW_DATA_PATH, "products.csv"), index=False)

# -----------------------
# 2. SUPPLIERS
# -----------------------
suppliers = []
for i in range(NUM_SUPPLIERS):
    supplier_id = f"S{i+1:02d}"
    supplier_name = fake.company()
    reliability_score = round(random.uniform(0.7, 0.99), 2)
    max_capacity = random.randint(100, 1000)
    shipping_cost_per_unit = round(random.uniform(1, 10), 2)
    
    skus_supplied = random.sample([p["SKU"] for p in products], random.randint(5, 15))
    
    suppliers.append({
        "SupplierID": supplier_id,
        "SupplierName": supplier_name,
        "ReliabilityScore": reliability_score,
        "MaxCapacity": max_capacity,
        "ShippingCostPerUnit": shipping_cost_per_unit,
        "SKUsSupplied": ",".join(skus_supplied)
    })

df_suppliers = pd.DataFrame(suppliers)
df_suppliers.to_csv(os.path.join(RAW_DATA_PATH, "suppliers.csv"), index=False)

# -----------------------
# 3. CUSTOMERS
# -----------------------
customers = []
for i in range(NUM_CUSTOMERS):
    customer_id = f"C{i+1:03d}"
    region = fake.state()
    customer_type = random.choice(["Retail", "Wholesale"])
    
    customers.append({
        "CustomerID": customer_id,
        "Region": region,
        "CustomerType": customer_type
    })

df_customers = pd.DataFrame(customers)
df_customers.to_csv(os.path.join(RAW_DATA_PATH, "customers.csv"), index=False)

# -----------------------
# 4. ORDERS / SHIPMENTS
# -----------------------
orders = []
start_date = datetime.today() - timedelta(days=SALES_HISTORY_DAYS)

for i in range(NUM_ORDERS):
    order_id = f"O{i+1:04d}"
    sku = random.choice([p["SKU"] for p in products])
    customer_id = random.choice([c["CustomerID"] for c in customers])
    
    order_date = start_date + timedelta(days=random.randint(0, SALES_HISTORY_DAYS))
    quantity = random.randint(1, 20)
    shipping_mode = random.choice(shipping_modes)
    
    product_info = df_products[df_products["SKU"] == sku].iloc[0]
    lead_time = product_info["LeadTimeDays"]
    delivery_delay = np.random.choice([0,1,2,3], p=[0.7,0.2,0.08,0.02])
    delivery_date = order_date + timedelta(days=int(lead_time + delivery_delay))
    delivery_status = "OnTime" if delivery_delay == 0 else "Late"
    
    orders.append({
        "OrderID": order_id,
        "SKU": sku,
        "CustomerID": customer_id,
        "OrderDate": order_date.strftime("%Y-%m-%d"),
        "Quantity": quantity,
        "ShippingMode": shipping_mode,
        "DeliveryDate": delivery_date.strftime("%Y-%m-%d"),
        "DeliveryStatus": delivery_status
    })

df_orders = pd.DataFrame(orders)
df_orders.to_csv(os.path.join(RAW_DATA_PATH, "orders.csv"), index=False)

# -----------------------
# 5. SALES HISTORY
# -----------------------
sales_history = []
for p in products:
    sku = p["SKU"]
    current_date = start_date
    for _ in range(SALES_HISTORY_DAYS):
        daily_sales = max(0, int(np.random.normal(p["AvgDailySales"], p["AvgDailySales"]*0.3)))
        sales_history.append({
            "SKU": sku,
            "Date": current_date.strftime("%Y-%m-%d"),
            "DailySales": daily_sales
        })
        current_date += timedelta(days=1)

df_sales_history = pd.DataFrame(sales_history)
df_sales_history.to_csv(os.path.join(RAW_DATA_PATH, "sales_history.csv"), index=False)

print("Synthetic dataset generated in data/raw/")

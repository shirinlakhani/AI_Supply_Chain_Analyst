# ---------------- IMPORTS ----------------
import pandas as pd
import subprocess
import atexit
import time
import json
import logging
from pathlib import Path

# ---------------- LOGGING ----------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ---------------- PATHS ----------------
PROJECT_ROOT = Path.cwd()
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_PATH = PROJECT_ROOT / "data" / "processed"
OUTPUT_PATH = PROJECT_ROOT / "data" / "output"
OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

logging.info(f"RAW_DATA_PATH: {RAW_DATA_PATH}")
logging.info(f"PROCESSED_DATA_PATH: {PROCESSED_DATA_PATH}")
logging.info(f"OUTPUT_PATH: {OUTPUT_PATH}")

# ---------------- OLLAMA SERVER ----------------
logging.info("Starting Ollama server...")
ollama_process = subprocess.Popen(
    ["/Applications/Ollama.app/Contents/Resources/ollama", "serve"],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL
)

def stop_ollama():
    logging.info("Stopping Ollama server...")
    ollama_process.terminate()
    try:
        ollama_process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        logging.warning("Ollama did not terminate, forcing kill...")
        ollama_process.kill()

atexit.register(stop_ollama)
time.sleep(5)  # Give Ollama time to start

def ask_ollama(prompt: str) -> str:
    """Send prompt to Ollama via stdin and return the response."""
    process = subprocess.Popen(
        ["ollama", "run", "mistral"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    stdout, stderr = process.communicate(input=prompt)
    if process.returncode != 0:
        raise RuntimeError(f"Ollama call failed:\n{stderr}")
    return stdout.strip()

# ---------------- HELPERS ----------------
def detect_column(df, candidates):
    """Find first matching column from candidates in a dataframe."""
    for c in candidates:
        if c in df.columns:
            return c
    raise ValueError(f"None of these columns found: {candidates}. Found: {df.columns.tolist()}")

# ---------------- LOAD PROCESSED DATA ----------------
logging.info("Loading processed CSVs...")
df_sales = pd.read_csv(PROCESSED_DATA_PATH / "sales_processed.csv")
df_orders = pd.read_csv(PROCESSED_DATA_PATH / "orders_processed.csv")

logging.info(f"Sales columns: {df_sales.columns.tolist()}")
logging.info(f"Orders columns: {df_orders.columns.tolist()}")

# ---------------- COLUMN DETECTION ----------------
date_col = detect_column(df_sales, ["date", "Date"])
sku_col = detect_column(df_sales, ["sku", "SKU", "ProductID"])
sales_col = detect_column(df_sales, ["DailySales", "sales", "SalesAmount"])

df_sales[date_col] = pd.to_datetime(df_sales[date_col])

# ---------------- AGGREGATION ----------------
logging.info("Aggregating sales per SKU...")
total_sales = df_sales[sales_col].sum()
summary = (
    df_sales.groupby(sku_col)[sales_col]
    .sum()
    .reset_index()
    .sort_values(sales_col, ascending=False)
    .head(10)
)
summary["SalesPercent"] = (summary[sales_col] / total_sales * 100).round(2)

logging.info("Top SKUs with percentage of total sales:")
logging.info(f"\n{summary}")

# ---------------- PROMPT ----------------
prompt = f"""
You are a supply chain analyst.

Here are total sales per SKU:
{summary.to_string(index=False)}

Tasks:
1. Identify top performing SKUs.
2. Detect risk of over-dependence on few SKUs.
3. Recommend inventory actions.
4. Suggest demand forecasting improvements.

Respond in concise bullet points.
"""

# ---------------- ASK OLLAMA ----------------
logging.info("Running LLM step via Ollama...")
analysis_text = ask_ollama(prompt)

# ---------------- OUTPUT ----------------
output_json = {
    "summary": summary.to_dict(orient="records"),
    "analysis": analysis_text
}

output_file = OUTPUT_PATH / "sales_analysis.json"
with open(output_file, "w") as f:
    json.dump(output_json, f, indent=4)

logging.info(f"Analysis saved to {output_file}")
print(f"\nAnalysis saved to {output_file}")

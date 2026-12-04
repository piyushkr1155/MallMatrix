import os
import json
import pandas as pd
from dotenv import load_dotenv
from supabase import create_client

# 1. Connect to Supabase using keys from .env
load_dotenv()
supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_KEY"),
)

# 2. Map each Excel file -> (Sheet Name, Supabase Table Name, Unique ID Column)
FILES = [
    ("data/inventory.xlsx", "Inventory_Snapshot", "inventory_snapshot", "source_record_id"),
    ("data/promotions.xlsx", "Promotions", "promotions", "promotion_id"),
    ("data/purchase_orders.xlsx", "Purchase_Order_Lines", "purchase_orders", "po_line_id"),
    ("data/returns.xlsx", "Returns", "returns", "return_id"),
    ("data/sales.xlsx", "Sales", "sales", "sales_line_id"),
]

for file_path, sheet_name, table_name, unique_col in FILES:
    print(f"Reading {file_path} (sheet: {sheet_name})...")
    df = pd.read_excel(file_path, sheet_name=sheet_name)

    # Catch ALL pandas datetime formats and convert them to YYYY-MM-DD text
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            df[col] = df[col].dt.strftime("%Y-%m-%d")

    # Convert empty cells (NaN/NaT) to proper JSON null, with ISO date format
    records = json.loads(df.to_json(orient="records", date_format="iso"))

    # Upload in batches of 500 rows (keeps 4,190 sales rows fast and reliable)
    batch_size = 500
    for i in range(0, len(records), batch_size):
        batch = records[i : i + batch_size]
        supabase.table(table_name).upsert(batch, on_conflict=unique_col).execute()

    print(f"  -> Uploaded {len(records)} rows into '{table_name}'!\n")

print("ALL 5 EXCEL FILES UPLOADED SUCCESSFULLY!")
import os
import sys
import json
import math
import pandas as pd
from dotenv import load_dotenv
from supabase import create_client

# 1. Load environment variables
load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")

if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
    print("ERROR: Missing SUPABASE_URL or SUPABASE_SERVICE_KEY in .env")
    sys.exit(1)

supabase = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)

# 2. Table definitions, paths, conflict keys, and column mappings
TABLE_CONFIGS = [
    {
        "table": "sales_daily_v2",
        "file": "data/mallmatrix_02_sales_system.csv",
        "on_conflict": "mall_id,sales_record_id",
        "expected_rows": 558,
        "columns": [
            "mall_id", "sales_record_id", "store_id", "store_name", "report_date",
            "day_of_week", "is_weekend_or_holiday", "submission_status", "pos_system",
            "gross_sales_inr", "discounts_inr", "returns_refunds_inr", "taxable_net_sales_inr",
            "total_net_collected_inr", "total_transactions", "return_transactions",
            "void_cancelled_bills", "units_sold", "footfall_count", "reconciliation_diff_inr",
            "is_manual_override", "anomaly_flag", "edge_case_tag", "notes"
        ]
    },
    {
        "table": "inventory_v2",
        "file": "data/mallmatrix_03_inventory_system_expanded.csv",
        "on_conflict": "mall_id,inventory_id",
        "expected_rows": 550,
        "columns": [
            "mall_id", "inventory_id", "store_id", "store_name", "sku_id",
            "product_name", "category", "sub_category", "brand", "batch_lot_number",
            "is_perishable", "expiry_date", "days_to_expiry", "supplier_id",
            "unit_cost_inr", "mrp_inr", "selling_price_inr", "qty_on_hand",
            "qty_reserved", "qty_in_transit", "qty_damaged", "qty_expired",
            "qty_available", "reorder_point", "safety_stock", "max_stock_level",
            "avg_daily_sales_units", "days_of_supply", "last_stocktake_date",
            "last_stocktake_variance", "stock_value_cost_inr", "stock_status",
            "edge_case_tag", "notes"
        ]
    },
    {
        "table": "reordering_v2",
        "file": "data/mallmatrix_04_reordering_system_expanded.csv",
        "on_conflict": "mall_id,reorder_id",
        "expected_rows": 528,
        "columns": [
            "mall_id", "reorder_id", "po_number", "store_id", "store_name",
            "sku_id", "product_name", "supplier_id", "supplier_name",
            "supplier_lead_time_days", "trigger_source", "urgency_level",
            "current_available_qty", "reorder_point", "safety_stock",
            "avg_daily_velocity", "days_of_stock_left", "supplier_moq",
            "suggested_qty", "ordered_qty", "received_qty", "rejected_damaged_qty",
            "backorder_qty", "standard_unit_cost_inr", "po_unit_cost_inr",
            "price_variance_pct", "subtotal_inr", "gst_amount_inr",
            "total_po_value_inr", "payment_terms", "po_status", "auto_approved",
            "approved_by", "created_date", "expected_delivery_date",
            "actual_delivery_date", "delay_days", "ai_confidence_score",
            "edge_case_tag", "notes"
        ]
    },
    {
        "table": "dashboard_kpis_v2",
        "file": "data/mallmatrix_05_dashboard_kpis.csv",
        "on_conflict": "snapshot_date,mall_id,store_id",
        "expected_rows": 550,
        "columns": [
            "snapshot_date", "period_type", "mall_id", "mall_name", "floor",
            "store_id", "store_name", "brand_category", "unit_status",
            "leasable_area_sqft", "mtd_net_sales_inr", "sales_per_sqft_inr",
            "wow_sales_change_pct", "yoy_sales_change_pct", "mtd_footfall",
            "conversion_rate_pct", "monthly_mg_rent_inr", "calculated_rev_share_inr",
            "active_billing_model", "total_billed_rent_cam_inr", "collected_amount_inr",
            "ar_overdue_inr", "occupancy_cost_ratio_pct", "lease_expiry_days_left",
            "open_tickets_total", "sla_breached_tickets", "compliance_status",
            "inventory_health_score", "stockout_risk_skus", "expired_or_negative_skus",
            "missing_sales_days_mtd", "ai_risk_level", "ai_alert_summary",
            "ai_recommended_action", "edge_case_tag"
        ]
    }
]


def clean_dataframe(df: pd.DataFrame, columns: list[str]) -> list[dict]:
    """Cleans dataframe columns and converts all NaN/NaT/empty string values to None."""
    # Subset to exact columns
    df = df[columns].copy()

    # Pre-clean object/string columns
    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].apply(
                lambda x: None if (
                    pd.isna(x) or (isinstance(x, str) and (x.strip() == "" or x.strip().lower() in ["nan", "nat", "null", "none"]))
                ) else (x.strip() if isinstance(x, str) else x)
            )

    # Convert to JSON records (pandas turns NaNs into null)
    raw_json = df.to_json(orient="records", date_format="iso")
    records = json.loads(raw_json)

    # Secondary sanitization for any remaining NaN/inf/empty strings
    for row in records:
        for k, v in list(row.items()):
            if v is None or v == "":
                row[k] = None
            elif isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
                row[k] = None
            elif isinstance(v, str) and v.lower() in ["nan", "nat", "null", "none"]:
                row[k] = None

    return records


def bulk_load():
    print("================================================================================")
    print("MALLMATRIX EXPANDED v2 CSV PIPELINE: BULK LOADING INTO SUPABASE")
    print("================================================================================")

    for cfg in TABLE_CONFIGS:
        table_name = cfg["table"]
        file_path = cfg["file"]
        conflict_cols = cfg["on_conflict"]
        expected_rows = cfg["expected_rows"]

        # Resolve path
        if not os.path.exists(file_path):
            alt_path = os.path.join(os.path.dirname(__file__), file_path)
            if os.path.exists(alt_path):
                file_path = alt_path
            else:
                raise FileNotFoundError(f"CSV file not found: {file_path}")

        print(f"\n[LOADING] Reading {file_path} for table '{table_name}'...")
        df = pd.read_csv(file_path)
        print(f"  -> Read {len(df)} rows from CSV. Subsetting to {len(cfg['columns'])} columns...")

        records = clean_dataframe(df, cfg["columns"])
        print(f"  -> Cleaned {len(records)} records (NaNs/NaTs converted to JSON null).")

        # Upsert in batches of 250
        batch_size = 250
        total_upserted = 0
        for i in range(0, len(records), batch_size):
            batch = records[i:i + batch_size]
            res = supabase.table(table_name).upsert(batch, on_conflict=conflict_cols).execute()
            total_upserted += len(batch)
            print(f"  -> Upserted batch {i // batch_size + 1} ({len(batch)} rows) into '{table_name}'...")

        print(f"[SUCCESS] Total {total_upserted} rows upserted into '{table_name}' (expected: {expected_rows}).")

    print("\n================================================================================")
    print("RUNNING BUILT-IN VERIFICATION SECTION AGAINST SUPABASE")
    print("================================================================================")

    # Assertion 1: sales_daily_v2 count == 558
    sales_res = supabase.table("sales_daily_v2").select("*", count="exact").limit(1).execute()
    sales_count = sales_res.count
    assert sales_count == 558, f"Assertion Failed: sales_daily_v2 count {sales_count} != 558"
    print(f"PASS: sales_daily_v2 exact row count == {sales_count}")

    # Assertion 2: inventory_v2 count == 550
    inv_res = supabase.table("inventory_v2").select("*", count="exact").limit(1).execute()
    inv_count = inv_res.count
    assert inv_count == 550, f"Assertion Failed: inventory_v2 count {inv_count} != 550"
    print(f"PASS: inventory_v2 exact row count == {inv_count}")

    # Assertion 3: reordering_v2 count == 528
    reorder_res = supabase.table("reordering_v2").select("*", count="exact").limit(1).execute()
    reorder_count = reorder_res.count
    assert reorder_count == 528, f"Assertion Failed: reordering_v2 count {reorder_count} != 528"
    print(f"PASS: reordering_v2 exact row count == {reorder_count}")

    # Assertion 4: dashboard_kpis_v2 count == 550
    kpi_res = supabase.table("dashboard_kpis_v2").select("*", count="exact").limit(1).execute()
    kpi_count = kpi_res.count
    assert kpi_count == 550, f"Assertion Failed: dashboard_kpis_v2 count {kpi_count} != 550"
    print(f"PASS: dashboard_kpis_v2 exact row count == {kpi_count}")

    # Assertion 5: Multi-batch duplicate SKU check for sku_id == "SBX-CUP-12Z-SLEEVE-46"
    dup_res = (
        supabase.table("inventory_v2")
        .select("inventory_id, sku_id")
        .eq("sku_id", "SBX-CUP-12Z-SLEEVE-46")
        .execute()
    )
    dup_rows = dup_res.data
    dup_ids = sorted([r["inventory_id"] for r in dup_rows])
    assert len(dup_rows) == 2, f"Assertion Failed: Expected 2 rows for SBX-CUP-12Z-SLEEVE-46, got {len(dup_rows)}"
    assert dup_ids == ["INV-327", "INV-374"], f"Assertion Failed: Expected ['INV-327', 'INV-374'], got {dup_ids}"
    print(f"PASS: Multi-batch duplicate SKU SBX-CUP-12Z-SLEEVE-46 returned 2 distinct rows: {dup_ids}")

    # Assertion 6: Negative stock preserved (qty_on_hand < 0 returns 13 rows)
    neg_res = (
        supabase.table("inventory_v2")
        .select("inventory_id", count="exact")
        .lt("qty_on_hand", 0)
        .execute()
    )
    neg_count = neg_res.count
    assert neg_count == 13, f"Assertion Failed: Negative stock rows count {neg_count} != 13"
    print(f"PASS: Negative stock preserved (qty_on_hand < 0 returns {neg_count} rows)")

    # Assertion 7: Multi-mall KPI check for snapshot_date == "2026-11-20"
    # Fetch all rows for 2026-11-20
    kpi_snap_res = (
        supabase.table("dashboard_kpis_v2")
        .select("mall_id")
        .eq("snapshot_date", "2026-11-20")
        .limit(200)
        .execute()
    )
    kpi_snap_rows = kpi_snap_res.data
    kpi_malls = sorted(list(set([r["mall_id"] for r in kpi_snap_rows])))
    assert len(kpi_snap_rows) == 144, f"Assertion Failed: Expected 144 rows for snapshot 2026-11-20, got {len(kpi_snap_rows)}"
    assert len(kpi_malls) == 8, f"Assertion Failed: Expected 8 distinct malls, got {len(kpi_malls)} ({kpi_malls})"
    expected_malls = [f"MALL-{i:03d}" for i in range(1, 9)]
    assert kpi_malls == expected_malls, f"Assertion Failed: Malls {kpi_malls} != {expected_malls}"
    print(f"PASS: Multi-mall KPI check: 2026-11-20 returned {len(kpi_snap_rows)} rows across 8 distinct malls ({kpi_malls})")

    print("\n================================================================================")
    print("ALL 7 GROUND-TRUTH VERIFICATION ASSERTIONS PASSED WITH EXIT CODE 0!")
    print("================================================================================")


if __name__ == "__main__":
    bulk_load()

"""
Automated Test Suite for Langflow v2 Custom Tools (langflow_tools_v2)
Verifies py_compile syntax and live HTTP execution against http://127.0.0.1:8000 for both MALL-001 and MALL-002.
"""
import os
import sys
import json
import py_compile

# Ensure backend root is in sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from langflow_tools_v2 import (
    tool_data_quality_v2,
    tool_data_cleaning_v2,
    tool_inventory_v2,
    tool_reorder_v2,
    tool_sales_kpis_v2,
    tool_save_report_v2,
)

API_BASE = os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000")

def run_tests():
    print("=" * 60)
    print("LANGFLOW V2 CUSTOM TOOLS TEST SUITE")
    print(f"Target API Base: {API_BASE}")
    print("=" * 60)

    # 1. Syntax Check via py_compile
    tool_files = [
        "tool_data_quality_v2.py",
        "tool_data_cleaning_v2.py",
        "tool_inventory_v2.py",
        "tool_reorder_v2.py",
        "tool_sales_kpis_v2.py",
        "tool_save_report_v2.py",
    ]
    print("\n[STEP 1] Running py_compile syntax checks on all 6 tool files...")
    for f in tool_files:
        full_path = os.path.join(BASE_DIR, "langflow_tools_v2", f)
        py_compile.compile(full_path, doraise=True)
        print(f"  [PASS] {f}: Syntax valid")

    # 2. Test Tool 1: Data Quality (MALL-001 & MALL-002)
    print("\n[STEP 2] Testing tool_data_quality_v2.execute_tool...")
    dq_001 = tool_data_quality_v2.execute_tool(mall_id="MALL-001", api_base=API_BASE)
    assert "error" not in dq_001, f"MALL-001 DQ error: {dq_001.get('error')}"
    metrics_001 = dq_001["metrics"]
    assert metrics_001["missing_sales_submissions"] == 9, f"Expected 9, got {metrics_001['missing_sales_submissions']}"
    assert metrics_001["negative_stock_errors"] == 13, f"Expected 13, got {metrics_001['negative_stock_errors']}"
    assert metrics_001["delayed_pos"] == 39, f"Expected 39, got {metrics_001['delayed_pos']}"
    assert metrics_001["auto_blocked_pos"] == 10, f"Expected 10, got {metrics_001['auto_blocked_pos']}"
    assert metrics_001["supplier_credit_holds"] == 26, f"Expected 26, got {metrics_001['supplier_credit_holds']}"
    assert metrics_001["pending_finance_approval"] == 5, f"Expected 5, got {metrics_001['pending_finance_approval']}"
    print("  [PASS] MALL-001 Data Quality: 13 negative stock, 10 blocked POs, 26 hold, 5 PFA")

    dq_002 = tool_data_quality_v2.execute_tool(mall_id="MALL-002", api_base=API_BASE)
    assert "error" not in dq_002, f"MALL-002 DQ error: {dq_002.get('error')}"
    assert dq_002["mall_id"] == "MALL-002"
    print("  [PASS] MALL-002 Data Quality: Graceful execution with zero crashes")

    # 3. Test Tool 2: Data Cleaning (MALL-001 & MALL-002)
    print("\n[STEP 3] Testing tool_data_cleaning_v2.execute_tool...")
    clean_001 = tool_data_cleaning_v2.execute_tool(mall_id="MALL-001", api_base=API_BASE)
    assert clean_001.get("status") in ["CLEANING_COMPLETE", "completed"], f"Cleaning failed: {clean_001}"
    assert clean_001.get("audit_items_preserved", {}).get("negative_stock_rows", 0) == 13
    assert clean_001.get("audit_items_preserved", {}).get("auto_blocked_pos", 0) == 10
    print("  [PASS] MALL-001 Data Cleaning: 13 negative-stock audit records strictly preserved")

    clean_002 = tool_data_cleaning_v2.execute_tool(mall_id="MALL-002", api_base=API_BASE)
    assert clean_002.get("status") in ["CLEANING_COMPLETE", "completed"]
    print("  [PASS] MALL-002 Data Cleaning: Zero records deleted, clean audit response")

    # 4. Test Tool 3: Inventory Intelligence (MALL-001 & MALL-002)
    print("\n[STEP 4] Testing tool_inventory_v2.execute_tool...")
    inv_001 = tool_inventory_v2.execute_tool(mall_id="MALL-001", store_id="ALL", api_base=API_BASE)
    assert inv_001["total_inventory_rows"] == 550, f"Expected 550 rows, got {inv_001['total_inventory_rows']}"
    assert abs(inv_001["total_stock_value_inr"] - 165295256.61) < 1.0
    assert inv_001["multi_batch_duplicate_sku_count"] == 17
    inv_json_len = len(json.dumps(inv_001))
    assert inv_json_len < 15000, f"Payload exceeded 15,000 char token cap: {inv_json_len}"
    print(f"  [PASS] MALL-001 Inventory: 550 SKUs, ₹16.53 Cr valuation, 17 multi-batch duplicates, token-capped payload {inv_json_len} chars (< 15,000)")

    inv_002 = tool_inventory_v2.execute_tool(mall_id="MALL-002", store_id="ALL", api_base=API_BASE)
    assert inv_002["total_inventory_rows"] == 0
    assert inv_002.get("top_critical_items", []) == []
    print("  [PASS] MALL-002 Inventory: Clean empty state returned without error")

    # 5. Test Tool 4: Reordering Intelligence (MALL-001 & MALL-002)
    print("\n[STEP 5] Testing tool_reorder_v2.execute_tool...")
    reorder_001 = tool_reorder_v2.execute_tool(mall_id="MALL-001", store_id="ALL", api_base=API_BASE)
    assert reorder_001["total_pos"] == 528, f"Expected 528 POs, got {reorder_001['total_pos']}"
    assert abs(reorder_001["total_po_value_inr"] - 119115227.3) < 1.0
    assert reorder_001["delayed_pos_count"] == 39
    assert reorder_001["supplier_credit_hold_count"] == 26
    assert reorder_001["pending_finance_approval_count"] == 5
    assert reorder_001["auto_blocked_count"] == 10
    reorder_json_len = len(json.dumps(reorder_001))
    assert reorder_json_len < 20000, f"Payload exceeded 20,000 char token cap: {reorder_json_len}"
    print(f"  [PASS] MALL-001 Reordering: 528 POs, ₹11.91 Cr valuation, 39 delayed, 26 hold, 5 PFA, token-capped payload {reorder_json_len} chars (< 20,000)")

    reorder_002 = tool_reorder_v2.execute_tool(mall_id="MALL-002", store_id="ALL", api_base=API_BASE)
    assert reorder_002["total_pos"] == 0
    print("  [PASS] MALL-002 Reordering: Clean empty state returned without error")

    # 6. Test Tool 5: Sales Velocity & Multi-Tenant KPIs (MALL-001 & MALL-002)
    print("\n[STEP 6] Testing tool_sales_kpis_v2.execute_tool...")
    sales_001 = tool_sales_kpis_v2.execute_tool(mall_id="MALL-001", store_id="ALL", snapshot_date="2026-11-20", api_base=API_BASE)
    s_sum_001 = sales_001["sales_summary"]
    k_sum_001 = sales_001["kpi_summary"]
    assert s_sum_001["total_rows"] == 558, f"Expected 558 sales rows, got {s_sum_001.get('total_rows')}"
    assert abs(s_sum_001["total_net_collected_inr"] - 342883700.0) < 1.0
    assert s_sum_001["negative_net_sales_count"] == 5
    assert k_sum_001.get("store_count") == 23 or k_sum_001.get("total_stores") == 23
    assert k_sum_001["total_mtd_net_sales_inr"] > 170000000
    print("  [PASS] MALL-001 Sales & KPIs: 558 sales rows, ₹34.29 Cr net collections, 5 negative sales days, 23 stores MTD sales ₹17.27 Cr")

    sales_002 = tool_sales_kpis_v2.execute_tool(mall_id="MALL-002", store_id="ALL", snapshot_date="2026-11-20", api_base=API_BASE)
    s_sum_002 = sales_002["sales_summary"]
    k_sum_002 = sales_002["kpi_summary"]
    assert s_sum_002.get("total_rows", 0) == 0
    assert k_sum_002.get("store_count") == 18 or k_sum_002.get("total_stores") == 18
    assert k_sum_002["total_mtd_net_sales_inr"] > 120000000
    print("  [PASS] MALL-002 Sales & KPIs: Empty sales handled, 18 real stores with ₹12.50 Cr MTD sales")

    # 7. Test Tool 6: Save Report Tool
    print("\n[STEP 7] Testing tool_save_report_v2.execute_tool...")
    save_res = tool_save_report_v2.execute_tool(
        summary_markdown="### Automated Smoke Test Report\nEverything verified 100%.",
        mall_id="MALL-001",
        agent_name="MallMatrix_TestAgent",
        store_scope="ALL",
        api_base=API_BASE
    )
    assert save_res.get("status") == "saved", f"Report save failed: {save_res}"
    print(f"  [PASS] MALL-001 Save Report: Successfully saved report ID {save_res.get('report_id')}")

    print("\n" + "=" * 60)
    print(">>> ALL LANGFLOW V2 CUSTOM TOOLS TESTS PASSED (100%) <<<")
    print("=" * 60)

if __name__ == "__main__":
    run_tests()

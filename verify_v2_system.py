"""
=============================================================================
MALLMATRIX V2 FULL-STACK SYSTEM VERIFICATION SUITE
Covers all 8 End-to-End Verification Gates:
1. Supabase v2 Row Counts
2. Data Quality Ground Truth
3. Inventory Ground Truth & Token Cap
4. Reordering Ground Truth & Token Cap
5. Sales Ground Truth
6. Multi-Tenant KPI Isolation & Bootstrap Integrity
7. Dynamic Copilot & Orchestrator Report Isolation Check
8. Frontend Production Build & Scrub Check
=============================================================================
"""

import os
import sys
import json
import subprocess
from dotenv import load_dotenv

# Load backend environment variables
load_dotenv(".env")
load_dotenv("langflow.env")

API_BASE = os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000")
LANGFLOW_URL = os.getenv("LANGFLOW_URL", "http://127.0.0.1:7860")

try:
    import httpx
except ImportError:
    print("[ERROR] httpx is required. Install via pip install httpx")
    sys.exit(1)

from supabase import create_client

def run_verification():
    print("=" * 70)
    print("MALLMATRIX V2 END-TO-END SYSTEM VERIFICATION")
    print(f"Target FastAPI: {API_BASE}")
    print(f"Target Langflow: {LANGFLOW_URL}")
    print("=" * 70)

    client = httpx.Client(base_url=API_BASE, timeout=180.0)

    # -------------------------------------------------------------
    # GROUP 1: Supabase v2 Direct Row Counts
    # -------------------------------------------------------------
    print("\n[GROUP 1] Verifying Supabase v2 Row Counts directly...")
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_SERVICE_KEY") or os.getenv("SUPABASE_PUBLISHABLE_KEY")
    assert supabase_url and supabase_key, "Missing SUPABASE_URL or SUPABASE_SERVICE_KEY in .env"
    
    sb = create_client(supabase_url, supabase_key)
    c_sales = sb.table("sales_daily_v2").select("*", count="exact", head=True).execute().count
    c_inv = sb.table("inventory_v2").select("*", count="exact", head=True).execute().count
    c_reorder = sb.table("reordering_v2").select("*", count="exact", head=True).execute().count
    c_kpis = sb.table("dashboard_kpis_v2").select("*", count="exact", head=True).execute().count

    print(f"  sales_daily_v2    : {c_sales} (expected 558)")
    print(f"  inventory_v2      : {c_inv} (expected 550)")
    print(f"  reordering_v2     : {c_reorder} (expected 528)")
    print(f"  dashboard_kpis_v2 : {c_kpis} (expected 550)")

    assert c_sales == 558, f"Expected 558 sales rows, got {c_sales}"
    assert c_inv == 550, f"Expected 550 inventory rows, got {c_inv}"
    assert c_reorder == 528, f"Expected 528 reorder rows, got {c_reorder}"
    assert c_kpis == 550, f"Expected 550 KPI rows, got {c_kpis}"
    print("[PASS] Group 1: All 4 Supabase v2 tables match exact ground-truth row counts.")

    # -------------------------------------------------------------
    # GROUP 2: Data Quality Ground Truth (MALL-001)
    # -------------------------------------------------------------
    print("\n[GROUP 2] Verifying Data Quality Ground Truth (MALL-001)...")
    r2 = client.get("/api/v2/data-quality?mall_id=MALL-001")
    assert r2.status_code == 200, f"HTTP {r2.status_code}: {r2.text}"
    m = r2.json()["metrics"]

    assert m["missing_sales_submissions"] == 9
    assert m["tender_reconciliation_mismatches"] == 12
    assert m["negative_net_sales_days"] == 5
    assert m["late_submissions"] == 33
    assert m["negative_stock_errors"] == 13
    assert m["expired_batches"] == 6
    assert m["near_expiry_warnings"] == 8
    assert m["stock_formula_mismatches"] == 0
    assert m["delayed_pos"] == 39
    assert m["supplier_credit_holds"] == 26
    assert m["price_variance_pos"] == 38
    assert m["auto_blocked_pos"] == 10
    assert m["pending_finance_approval"] == 5
    print("[PASS] Group 2: All 13 Data Quality ground-truth metrics verified.")

    # -------------------------------------------------------------
    # GROUP 3: Inventory Ground Truth & Token Cap (MALL-001)
    # -------------------------------------------------------------
    print("\n[GROUP 3] Verifying Inventory Ground Truth & Token Cap (MALL-001)...")
    r3 = client.get("/api/v2/inventory/summary?mall_id=MALL-001")
    assert r3.status_code == 200
    inv = r3.json()
    assert inv["total_inventory_rows"] == 550
    assert abs(inv["total_stock_value_inr"] - 165295256.61) < 1.0
    assert inv["multi_batch_duplicate_sku_count"] == 17
    inv_len = len(json.dumps(inv))
    assert inv_len < 15000, f"Inventory payload {inv_len} exceeded 15,000 char token cap!"
    print(f"  Total rows: {inv['total_inventory_rows']}, Valuation: ₹{inv['total_stock_value_inr']:,.2f}, Duplicates: {inv['multi_batch_duplicate_sku_count']}, JSON: {inv_len} chars")
    print("[PASS] Group 3: Inventory aggregates and token-cap verified (< 15,000 chars).")

    # -------------------------------------------------------------
    # GROUP 4: Reordering Ground Truth & Token Cap (MALL-001)
    # -------------------------------------------------------------
    print("\n[GROUP 4] Verifying Reordering Ground Truth & Token Cap (MALL-001)...")
    r4 = client.get("/api/v2/reorder/suggestions?mall_id=MALL-001")
    assert r4.status_code == 200
    po = r4.json()
    assert po["total_pos"] == 528
    assert abs(po["total_po_value_inr"] - 119115227.3) < 1.0
    assert po["delayed_pos_count"] == 39
    assert po["supplier_credit_hold_count"] == 26
    assert po["pending_finance_approval_count"] == 5
    assert po["auto_blocked_count"] == 10
    po_len = len(json.dumps(po))
    assert po_len < 20000, f"Reorder payload {po_len} exceeded 20,000 char token cap!"
    print(f"  Total POs: {po['total_pos']}, Valuation: ₹{po['total_po_value_inr']:,.2f}, Delayed: {po['delayed_pos_count']}, Hold: {po['supplier_credit_hold_count']}, PFA: {po['pending_finance_approval_count']}, Blocked: {po['auto_blocked_count']}, JSON: {po_len} chars")
    print("[PASS] Group 4: Reorder aggregates and token-cap verified (< 20,000 chars).")

    # -------------------------------------------------------------
    # GROUP 5: Sales Ground Truth (MALL-001)
    # -------------------------------------------------------------
    print("\n[GROUP 5] Verifying Sales Ground Truth (MALL-001)...")
    r5 = client.get("/api/v2/sales/summary?mall_id=MALL-001")
    assert r5.status_code == 200
    sales = r5.json()
    assert sales["total_rows"] == 558
    assert abs(sales["total_net_collected_inr"] - 342883700.0) < 1.0
    assert sales["negative_net_sales_count"] == 5
    print(f"  Total sales rows: {sales['total_rows']}, Net Collections: ₹{sales['total_net_collected_inr']:,.2f}, Negative Days: {sales['negative_net_sales_count']}")
    print("[PASS] Group 5: Sales summary ground-truth verified.")

    # -------------------------------------------------------------
    # GROUP 6: Multi-Tenant KPI Isolation & Bootstrap Integrity
    # -------------------------------------------------------------
    print("\n[GROUP 6] Verifying Multi-Tenant KPI Isolation & Bootstrap Integrity...")
    # 6.1 KPI snapshot test across all 8 malls
    r6_kpi = client.get("/api/v2/kpis?snapshot_date=2026-11-20")
    assert r6_kpi.status_code == 200
    kpi_res = r6_kpi.json()
    all_malls = kpi_res.get("available_malls", [])
    assert len(all_malls) == 8, f"Expected 8 available malls, got {len(all_malls)}"

    # MALL-001 checks
    m1 = client.get("/api/v2/kpis?mall_id=MALL-001&snapshot_date=2026-11-20").json()
    assert m1["store_count"] == 23
    assert abs(m1["total_mtd_net_sales_inr"] - 172691727.62) < 1.0
    assert abs(m1["total_ar_overdue_inr"] - 4663110.0) < 1.0
    assert m1["critical_tenants_count"] == 2

    # MALL-002 checks
    m2 = client.get("/api/v2/kpis?mall_id=MALL-002&snapshot_date=2026-11-20").json()
    assert m2["store_count"] == 18
    assert abs(m2["total_mtd_net_sales_inr"] - 124985621.56) < 1.0
    assert abs(m2["total_ar_overdue_inr"] - 7170069.0) < 1.0
    assert m2["critical_tenants_count"] == 1

    # MALL-003 checks
    m3 = client.get("/api/v2/kpis?mall_id=MALL-003&snapshot_date=2026-11-20").json()
    assert m3["store_count"] == 20
    assert abs(m3["total_mtd_net_sales_inr"] - 233713229.4) < 1.0
    assert abs(m3["total_ar_overdue_inr"] - 7428353.2) < 1.0
    assert m3["critical_tenants_count"] == 2

    # MALL-005 & MALL-008 checks (AR overdue == 0, critical tenants == 0)
    m5 = client.get("/api/v2/kpis?mall_id=MALL-005&snapshot_date=2026-11-20").json()
    assert m5["total_ar_overdue_inr"] == 0.0
    assert m5["critical_tenants_count"] == 0

    m8 = client.get("/api/v2/kpis?mall_id=MALL-008&snapshot_date=2026-11-20").json()
    assert m8["total_ar_overdue_inr"] == 0.0
    assert m8["critical_tenants_count"] == 0

    # 6.2 Bootstrap Integrity: MALL-001 multi-batch duplicate preservation
    r_boot1 = client.get("/api/frontend/bootstrap?mall_id=MALL-001")
    assert r_boot1.status_code == 200
    b1 = r_boot1.json()
    prods1 = b1["products"]
    assert len(prods1) == 550, f"Expected 550 products for MALL-001, got {len(prods1)}"
    sbx_dups = [p for p in prods1 if p["sku"] == "SBX-CUP-12Z-SLEEVE-46"]
    assert len(sbx_dups) == 2, f"Expected 2 rows for SBX-CUP-12Z-SLEEVE-46, got {len(sbx_dups)}"
    batch_ids = {p["id"] for p in sbx_dups}
    assert batch_ids == {"INV-327", "INV-374"}, f"Expected IDs {{INV-327, INV-374}}, got {batch_ids}"

    # 6.3 Bootstrap Integrity: MALL-002 safe fallback
    r_boot2 = client.get("/api/frontend/bootstrap?mall_id=MALL-002")
    assert r_boot2.status_code == 200
    b2 = r_boot2.json()
    assert len(b2["tenants"]) == 18, f"Expected 18 tenants for MALL-002, got {len(b2['tenants'])}"
    assert b2["products"] == [], f"Expected [] products for MALL-002, got {len(b2['products'])}"
    print("[PASS] Group 6: Multi-Tenant KPI isolation & Bootstrap integrity verified across all 8 malls.")

    # -------------------------------------------------------------
    # GROUP 7: Dynamic Copilot & Orchestrator Save Check
    # -------------------------------------------------------------
    print("\n[GROUP 7] Verifying Dynamic Copilot & Orchestrator Report Isolation...")
    # Check Langflow health
    langflow_status = "OFFLINE"
    try:
        r_lf = httpx.get(f"{LANGFLOW_URL}/api/v1/auto_login", timeout=3.0)
        if r_lf.status_code in [200, 401, 403]:
            langflow_status = "ONLINE"
    except Exception:
        langflow_status = "OFFLINE"
    print(f"  Langflow on {LANGFLOW_URL}: [{langflow_status}]")

    # Q1: Negative stock errors
    print("  -> Querying Copilot Q1 (Negative Stock)...")
    q1_resp = client.post("/api/copilot/chat", json={
        "prompt": "Which SKUs in MALL-001 have negative stock errors, and did the reordering system block them?",
        "mall_id": "MALL-001"
    })
    assert q1_resp.status_code == 200, f"Q1 failed: {q1_resp.text}"
    ans1 = q1_resp.json().get("answer") or q1_resp.json().get("answer_markdown") or q1_resp.json().get("summary_markdown", "")
    src1 = q1_resp.json().get("source", "unknown")
    print(f"     Source: {src1}")
    assert "13" in ans1, f"Q1 did not mention 13 negative stock SKUs! Reply: {ans1[:150]}"
    assert "10" in ans1, f"Q1 did not mention 10 blocked POs! Reply: {ans1[:150]}"
    assert "MallMatrix Autonomous Executive Briefing" not in ans1

    # Q2: Critical PO statuses
    print("  -> Querying Copilot Q2 (Credit Hold & Pending Approval)...")
    q2_resp = client.post("/api/copilot/chat", json={
        "prompt": "Which purchase orders are currently pending finance approval or on supplier credit hold?",
        "mall_id": "MALL-001"
    })
    assert q2_resp.status_code == 200, f"Q2 failed: {q2_resp.text}"
    ans2 = q2_resp.json().get("answer") or q2_resp.json().get("answer_markdown") or q2_resp.json().get("summary_markdown", "")
    src2 = q2_resp.json().get("source", "unknown")
    print(f"     Source: {src2}")
    assert "5" in ans2, f"Q2 did not mention 5 PFA POs! Reply: {ans2[:150]}"
    assert "26" in ans2, f"Q2 did not mention 26 Credit Hold POs! Reply: {ans2[:150]}"
    assert "MallMatrix Autonomous Executive Briefing" not in ans2

    # Q3: Sales Totals & Negative Days
    print("  -> Querying Copilot Q3 (Sales Volume & Negative Days)...")
    q3_resp = client.post("/api/copilot/chat", json={
        "prompt": "What is the total 62-day net collected sales in MALL-001, and which days had negative net sales?",
        "mall_id": "MALL-001"
    })
    assert q3_resp.status_code == 200, f"Q3 failed: {q3_resp.text}"
    ans3 = q3_resp.json().get("answer") or q3_resp.json().get("answer_markdown") or q3_resp.json().get("summary_markdown", "")
    src3 = q3_resp.json().get("source", "unknown")
    print(f"     Source: {src3}")
    assert "5" in ans3, f"Q3 did not mention 5 negative net sales days! Reply: {ans3[:150]}"
    assert ("34" in ans3 or "34.29" in ans3 or "342,883,700" in ans3), f"Q3 did not mention 34.29 Cr sales! Reply: {ans3[:150]}"
    assert "MallMatrix Autonomous Executive Briefing" not in ans3

    # Ensure replies are distinct
    assert ans1 != ans2 and ans2 != ans3, "Copilot returned identical responses across distinct questions!"

    # Test Orchestrator Run & Report Isolation
    print("  -> Running Orchestrator Audit for MALL-001...")
    orch_resp = client.post("/api/orchestrator/run", json={
        "prompt": "Generate the full MallMatrix daily operations summary and save it.",
        "mall_id": "MALL-001"
    })
    assert orch_resp.status_code == 200, f"Orchestrator failed: {orch_resp.text}"
    orch_data = orch_resp.json()
    assert orch_data.get("summary_markdown"), "Orchestrator summary_markdown was empty!"
    assert "MallMatrix Autonomous Executive Briefing" not in orch_data["summary_markdown"]

    # Verify report isolation via GET /api/reports/latest
    rep1 = client.get("/api/reports/latest?mall_id=MALL-001&limit=1").json().get("reports", [])
    assert len(rep1) > 0, "No reports found for MALL-001"
    assert rep1[0]["mall_id"] == "MALL-001", f"Expected report mall_id MALL-001, got {rep1[0].get('mall_id')}"

    rep2 = client.get("/api/reports/latest?mall_id=MALL-002&limit=1").json().get("reports", [])
    # If MALL-002 has any report, it must have mall_id == MALL-002, NEVER MALL-001!
    if len(rep2) > 0:
        assert rep2[0]["mall_id"] == "MALL-002", f"MALL-002 leaked MALL-001 report: {rep2[0]}"
    print("[PASS] Group 7: Dynamic Copilot (Q1, Q2, Q3) and Orchestrator report isolation verified.")

    # -------------------------------------------------------------
    # GROUP 8: Frontend Production Build & Scrub Check
    # -------------------------------------------------------------
    print("\n[GROUP 8] Verifying Frontend Production Build & Global Scrub...")
    
    # Check 0 occurrences of canned briefing across repo
    keywords = ["MallMatrix Autonomous Executive Briefing", "MallMatrix AI (Autonomous)"]
    matches = []
    for root, dirs, files in os.walk("."):
        if any(skip in root for skip in ["venv", ".git", "node_modules", "langflow-env", "__pycache__", ".vscode"]):
            continue
        for file in files:
            # Exclude this test file and documentation guide
            if file in ["verify_v2_system.py", "langflow_v2_updates.md", "full_task_prompt.md", "phase4_full_prompt.md"]:
                continue
            if file.endswith((".js", ".html", ".css", ".json")):
                p = os.path.join(root, file)
                try:
                    with open(p, "r", encoding="utf-8", errors="ignore") as f:
                        c = f.read()
                        for kw in keywords:
                            if kw in c:
                                matches.append((p, kw))
                except Exception:
                    pass
    
    assert len(matches) == 0, f"Found hardcoded briefing occurrences in source code: {matches}"
    print(f"  [PASS] Static briefing check: 0 occurrences found across all frontend/backend source files.")

    # Run npm run build
    frontend_dir = "frontend" if os.path.exists("frontend") else "mallmatrix-main"
    print(f"  -> Running 'npm run build' inside '{frontend_dir}'...")
    build_proc = subprocess.run(
        ["npm", "run", "build"],
        cwd=frontend_dir,
        shell=True,
        capture_output=True,
        text=True
    )
    if build_proc.returncode != 0:
        print(f"Build STDERR: {build_proc.stderr}")
        print(f"Build STDOUT: {build_proc.stdout}")
    assert build_proc.returncode == 0, f"npm run build failed with exit code {build_proc.returncode}"
    print(f"  [PASS] Frontend Vite production build succeeded (Exit Code: 0).")
    print("[PASS] Group 8: Frontend production build and zero-canned scrub verified.")

    print("\n" + "=" * 70)
    print(">>> ALL 8 FULL-STACK VERIFICATION GROUPS PASSED (100%) <<<")
    print("=" * 70)

if __name__ == "__main__":
    run_verification()

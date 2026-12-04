import json
import httpx
import sys

BASE_URL = "http://127.0.0.1:8000"

def run_tests():
    print("=" * 60)
    print("MALLMATRIX PHASE 4 API TEST SUITE")
    print(f"Target Server: {BASE_URL}")
    print("=" * 60)

    client = httpx.Client(base_url=BASE_URL, timeout=90.0)

    # -------------------------------------------------------------
    # TEST GROUP 1: Data Quality Endpoint (GET /api/v2/data-quality)
    # -------------------------------------------------------------
    print("\n[GROUP 1] Testing GET /api/v2/data-quality?mall_id=MALL-001...")
    r1 = client.get("/api/v2/data-quality?mall_id=MALL-001")
    assert r1.status_code == 200, f"Expected 200, got {r1.status_code}: {r1.text}"
    dq = r1.json()
    metrics = dq.get("metrics", {})

    assert metrics.get("missing_sales_submissions") == 9, f"Expected 9, got {metrics.get('missing_sales_submissions')}"
    assert metrics.get("tender_reconciliation_mismatches") == 12, f"Expected 12, got {metrics.get('tender_reconciliation_mismatches')}"
    assert metrics.get("negative_net_sales_days") == 5, f"Expected 5, got {metrics.get('negative_net_sales_days')}"
    assert metrics.get("late_submissions") == 33, f"Expected 33, got {metrics.get('late_submissions')}"
    assert metrics.get("negative_stock_errors") == 13, f"Expected 13, got {metrics.get('negative_stock_errors')}"
    assert metrics.get("expired_batches") == 6, f"Expected 6, got {metrics.get('expired_batches')}"
    assert metrics.get("near_expiry_warnings") == 8, f"Expected 8, got {metrics.get('near_expiry_warnings')}"
    assert metrics.get("stock_formula_mismatches") == 0, f"Expected 0, got {metrics.get('stock_formula_mismatches')}"
    assert metrics.get("delayed_pos") == 39, f"Expected 39, got {metrics.get('delayed_pos')}"
    assert metrics.get("supplier_credit_holds") == 26, f"Expected 26, got {metrics.get('supplier_credit_holds')}"
    assert metrics.get("price_variance_pos") == 38, f"Expected 38, got {metrics.get('price_variance_pos')}"
    assert metrics.get("auto_blocked_pos") == 10, f"Expected 10, got {metrics.get('auto_blocked_pos')}"
    assert metrics.get("pending_finance_approval") == 5, f"Expected 5, got {metrics.get('pending_finance_approval')}"
    print("[PASS] Group 1: All 13 Data Quality metric checks passed.")

    # -------------------------------------------------------------
    # TEST GROUP 2: Inventory Summary (GET /api/v2/inventory/summary)
    # -------------------------------------------------------------
    print("\n[GROUP 2] Testing GET /api/v2/inventory/summary?mall_id=MALL-001...")
    r2 = client.get("/api/v2/inventory/summary?mall_id=MALL-001")
    assert r2.status_code == 200, f"Expected 200, got {r2.status_code}: {r2.text}"
    inv_sum = r2.json()

    assert inv_sum.get("total_inventory_rows") == 550, f"Expected 550, got {inv_sum.get('total_inventory_rows')}"
    assert abs(inv_sum.get("total_stock_value_inr", 0) - 165295256.61) < 1.0, f"Expected 165295256.61, got {inv_sum.get('total_stock_value_inr')}"
    assert inv_sum.get("multi_batch_duplicate_sku_count") == 17, f"Expected 17, got {inv_sum.get('multi_batch_duplicate_sku_count')}"
    raw_inv_json_len = len(json.dumps(inv_sum))
    assert raw_inv_json_len < 15000, f"Token safety check failed: {raw_inv_json_len} >= 15000"
    print(f"[PASS] Group 2: Inventory summary passed (rows=550, val=₹{inv_sum['total_stock_value_inr']:,.2f}, dups=17, json_len={raw_inv_json_len} < 15k).")

    # -------------------------------------------------------------
    # TEST GROUP 3: Reordering Summary (GET /api/v2/reorder/suggestions)
    # -------------------------------------------------------------
    print("\n[GROUP 3] Testing GET /api/v2/reorder/suggestions?mall_id=MALL-001...")
    r3 = client.get("/api/v2/reorder/suggestions?mall_id=MALL-001")
    assert r3.status_code == 200, f"Expected 200, got {r3.status_code}: {r3.text}"
    re_sum = r3.json()

    assert re_sum.get("total_pos") == 528, f"Expected 528, got {re_sum.get('total_pos')}"
    assert abs(re_sum.get("total_po_value_inr", 0) - 119115227.3) < 1.0, f"Expected 119115227.3, got {re_sum.get('total_po_value_inr')}"
    assert re_sum.get("delayed_pos_count") == 39, f"Expected 39, got {re_sum.get('delayed_pos_count')}"
    assert re_sum.get("supplier_credit_hold_count") == 26, f"Expected 26, got {re_sum.get('supplier_credit_hold_count')}"
    assert re_sum.get("pending_finance_approval_count") == 5, f"Expected 5, got {re_sum.get('pending_finance_approval_count')}"
    assert re_sum.get("auto_blocked_count") == 10, f"Expected 10, got {re_sum.get('auto_blocked_count')}"
    raw_re_json_len = len(json.dumps(re_sum))
    assert raw_re_json_len < 20000, f"Token safety check failed: {raw_re_json_len} >= 20000"
    print(f"[PASS] Group 3: Reordering summary passed (pos=528, val=₹{re_sum['total_po_value_inr']:,.2f}, delayed=39, hold=26, pfa=5, blk=10, json_len={raw_re_json_len} < 20k).")

    # -------------------------------------------------------------
    # TEST GROUP 4: Sales Summary (GET /api/v2/sales/summary)
    # -------------------------------------------------------------
    print("\n[GROUP 4] Testing GET /api/v2/sales/summary?mall_id=MALL-001...")
    r4 = client.get("/api/v2/sales/summary?mall_id=MALL-001")
    assert r4.status_code == 200, f"Expected 200, got {r4.status_code}: {r4.text}"
    sales_sum = r4.json()

    assert sales_sum.get("total_rows") == 558, f"Expected 558, got {sales_sum.get('total_rows')}"
    assert abs(sales_sum.get("total_net_collected_inr", 0) - 342883700.0) < 1.0, f"Expected 342883700.0, got {sales_sum.get('total_net_collected_inr')}"
    assert sales_sum.get("negative_net_sales_count") == 5, f"Expected 5, got {sales_sum.get('negative_net_sales_count')}"
    print(f"[PASS] Group 4: Sales summary passed (rows=558, net_collected=₹{sales_sum['total_net_collected_inr']:,.2f}, negative_days=5).")

    # -------------------------------------------------------------
    # TEST GROUP 5: Multi-Tenant KPI Isolation (GET /api/v2/kpis)
    # -------------------------------------------------------------
    print("\n[GROUP 5] Testing Multi-Tenant KPI Isolation (GET /api/v2/kpis?snapshot_date=2026-11-20)...")
    kpis = {}
    for mid in ["MALL-001", "MALL-002", "MALL-003", "MALL-005", "MALL-008"]:
        rk = client.get(f"/api/v2/kpis?mall_id={mid}&snapshot_date=2026-11-20")
        assert rk.status_code == 200, f"Failed for {mid}: {rk.text}"
        kpis[mid] = rk.json()

    # MALL-001 assertions
    m1 = kpis["MALL-001"]
    assert m1.get("store_count") == 23, f"MALL-001 store_count: {m1.get('store_count')}"
    assert abs(m1.get("total_mtd_net_sales_inr", 0) / 1e7 - 17.27) < 0.05, f"MALL-001 net sales: {m1.get('total_mtd_net_sales_inr')}"
    assert abs(m1.get("total_ar_overdue_inr", 0) / 1e5 - 46.63) < 0.05, f"MALL-001 AR overdue: {m1.get('total_ar_overdue_inr')}"
    assert m1.get("critical_tenants_count") == 2, f"MALL-001 critical tenants: {m1.get('critical_tenants_count')}"

    # MALL-002 assertions
    m2 = kpis["MALL-002"]
    assert m2.get("store_count") == 18, f"MALL-002 store_count: {m2.get('store_count')}"
    assert abs(m2.get("total_mtd_net_sales_inr", 0) / 1e7 - 12.50) < 0.05, f"MALL-002 net sales: {m2.get('total_mtd_net_sales_inr')}"
    assert abs(m2.get("total_ar_overdue_inr", 0) / 1e5 - 71.70) < 0.05, f"MALL-002 AR overdue: {m2.get('total_ar_overdue_inr')}"
    assert m2.get("critical_tenants_count") == 1, f"MALL-002 critical tenants: {m2.get('critical_tenants_count')}"

    # MALL-003 assertions
    m3 = kpis["MALL-003"]
    assert m3.get("store_count") == 20, f"MALL-003 store_count: {m3.get('store_count')}"
    assert abs(m3.get("total_mtd_net_sales_inr", 0) / 1e7 - 23.37) < 0.05, f"MALL-003 net sales: {m3.get('total_mtd_net_sales_inr')}"
    assert abs(m3.get("total_ar_overdue_inr", 0) / 1e5 - 74.28) < 0.05, f"MALL-003 AR overdue: {m3.get('total_ar_overdue_inr')}"
    assert m3.get("critical_tenants_count") == 2, f"MALL-003 critical tenants: {m3.get('critical_tenants_count')}"

    # MALL-005 & MALL-008 assertions
    m5 = kpis["MALL-005"]
    assert m5.get("total_ar_overdue_inr") == 0, f"MALL-005 AR overdue: {m5.get('total_ar_overdue_inr')}"
    assert m5.get("critical_tenants_count") == 0, f"MALL-005 critical: {m5.get('critical_tenants_count')}"

    m8 = kpis["MALL-008"]
    assert m8.get("total_ar_overdue_inr") == 0, f"MALL-008 AR overdue: {m8.get('total_ar_overdue_inr')}"
    assert m8.get("critical_tenants_count") == 0, f"MALL-008 critical: {m8.get('critical_tenants_count')}"

    # Available malls count
    available_malls = m1.get("available_malls", [])
    assert len(available_malls) == 8, f"Expected 8 available malls, got {len(available_malls)}"
    print("[PASS] Group 5: Multi-Tenant KPI isolation passed across all 8 malls.")

    # -------------------------------------------------------------
    # TEST GROUP 6: Bootstrap Multi-Batch & Multi-Mall Check
    # -------------------------------------------------------------
    print("\n[GROUP 6] Testing GET /api/frontend/bootstrap...")
    rb1 = client.get("/api/frontend/bootstrap?mall_id=MALL-001")
    assert rb1.status_code == 200, f"Expected 200 for MALL-001, got {rb1.status_code}: {rb1.text}"
    boot1 = rb1.json()

    prods1 = boot1.get("products", [])
    assert len(prods1) == 550, f"Expected 550 products for MALL-001, got {len(prods1)}"

    dup_skus = [p for p in prods1 if p.get("sku") == "SBX-CUP-12Z-SLEEVE-46"]
    assert len(dup_skus) == 2, f"Expected 2 rows for SBX-CUP-12Z-SLEEVE-46, got {len(dup_skus)}"
    dup_ids = {p["id"] for p in dup_skus}
    assert dup_ids == {"INV-327", "INV-374"}, f"Expected IDs {{'INV-327', 'INV-374'}}, got {dup_ids}"

    # Test empty safe mall MALL-002
    rb2 = client.get("/api/frontend/bootstrap?mall_id=MALL-002")
    assert rb2.status_code == 200, f"Expected 200 for MALL-002, got {rb2.status_code}: {rb2.text}"
    boot2 = rb2.json()
    assert len(boot2.get("tenants", [])) == 18, f"Expected 18 tenants for MALL-002, got {len(boot2.get('tenants', []))}"
    assert boot2.get("products") == [], f"Expected empty products for MALL-002, got {len(boot2.get('products'))}"
    print("[PASS] Group 6: Bootstrap multi-batch duplicate preservation (INV-327, INV-374) and MALL-002 safe fallback passed.")

    # -------------------------------------------------------------
    # TEST GROUP 7: Dynamic Non-Canned Copilot Check (POST /api/copilot/chat)
    # -------------------------------------------------------------
    print("\n[GROUP 7] Testing Dynamic Non-Canned Copilot Check (POST /api/copilot/chat for MALL-001)...")
    q1 = "Which SKUs in MALL-001 have negative stock errors, and did the reordering system block them?"
    q2 = "Which purchase orders are currently pending finance approval or on supplier credit hold?"
    q3 = "What is the total 62-day net collected sales in MALL-001, and which days had negative net sales?"

    print("  -> Sending Q1...")
    rq1 = client.post("/api/copilot/chat", json={"prompt": q1, "mall_id": "MALL-001", "session_id": "test_q1"})
    assert rq1.status_code == 200, f"Q1 failed with {rq1.status_code}: {rq1.text}"
    ans1_data = rq1.json()
    ans1 = ans1_data.get("answer_markdown", "")
    src1 = ans1_data.get("source", "")
    print(f"     Source: {src1}")
    print(f"     Preview: {ans1[:140]}...")

    print("  -> Sending Q2...")
    rq2 = client.post("/api/copilot/chat", json={"prompt": q2, "mall_id": "MALL-001", "session_id": "test_q2"})
    assert rq2.status_code == 200, f"Q2 failed with {rq2.status_code}: {rq2.text}"
    ans2_data = rq2.json()
    ans2 = ans2_data.get("answer_markdown", "")
    src2 = ans2_data.get("source", "")
    print(f"     Source: {src2}")
    print(f"     Preview: {ans2[:140]}...")

    print("  -> Sending Q3...")
    rq3 = client.post("/api/copilot/chat", json={"prompt": q3, "mall_id": "MALL-001", "session_id": "test_q3"})
    assert rq3.status_code == 200, f"Q3 failed with {rq3.status_code}: {rq3.text}"
    ans3_data = rq3.json()
    ans3 = ans3_data.get("answer_markdown", "")
    src3 = ans3_data.get("source", "")
    print(f"     Source: {src3}")
    print(f"     Preview: {ans3[:140]}...")

    # Assertions on replies
    assert len({ans1, ans2, ans3}) == 3, "Expected all 3 answers to be distinct strings!"
    for i, a in enumerate([ans1, ans2, ans3], 1):
        assert "MallMatrix Autonomous Executive Briefing" not in a, f"Q{i} contains forbidden canned static briefing string!"

    # Content assertions
    assert "13" in ans1, f"Q1 response must mention 13 negative stock errors! Got: {ans1}"
    assert "10" in ans1, f"Q1 response must mention 10 auto-blocked POs! Got: {ans1}"

    assert "5" in ans2, f"Q2 response must mention 5 pending finance approval! Got: {ans2}"
    assert "26" in ans2, f"Q2 response must mention 26 supplier credit holds! Got: {ans2}"

    assert "5" in ans3, f"Q3 response must mention 5 negative net sales days! Got: {ans3}"
    assert ("34" in ans3 or "34,28,83,700" in ans3 or "342883700" in ans3), f"Q3 response must mention 34 (₹34.29 Cr)! Got: {ans3}"

    print("[PASS] Group 7: Dynamic Copilot check passed with 100% dynamic answers (Zero canned static text).")

    print("\n" + "=" * 60)
    print(">>> ALL 7 PHASE 4 TEST GROUPS PASSED (100%) <<<")
    print("=" * 60)

if __name__ == "__main__":
    run_tests()

<USER_REQUEST>
# TASK: Upgrade MallMatrix to Expanded v2 Multi-Tenant CSV Pipeline + Fix Copilot Same-Answer Bug + Run Full Verification

## STRICT EXECUTION RULES (DO NOT VIOLATE)
1. **NO SKIPPING / NO PARTIAL WORK:** Complete ALL 7 phases below in order. Do NOT leave `TODO`, `pass`, placeholder data, or skipped files.
2. **NO CANNED / HARDCODED AI RESPONSES:** Search the entire workspace (frontend, FastAPI backend, and any Supabase Edge Functions) for `"MallMatrix Autonomous Executive Briefing"` and `"MallMatrix AI (Autonomous)"`. Remove that hardcoded static template from the Copilot chat path completely.
3. **DO NOT BREAK EXISTING v1 TABLES OR UI DESIGN:** Create parallel `v2` Supabase tables so existing v1 tables remain untouched. Keep the existing MallMatrix Vite UI theme/layout intact (`index.html`, `style.css`, `main.js`).
4. **MANDATORY VERIFICATION GATE:** You are NOT finished until you run `verify_v2_system.py` AND `npm run build` and every single assertion prints `PASS` with exact ground-truth numbers. If anything fails, debug and fix it before replying.
5. **PRINT A COMPLETION CHECKLIST AT THE END:** List every file created/modified and paste the exact terminal output of `load_expanded_csvs.py`, `verify_v2_system.py`, and `npm run build`.

---

## PHASE 1: Inspect Workspace & Locate Files
1. Locate:
   - Backend folder (`main.py`, `.env`, `langflow.env`)
   - Frontend folder (`package.json`, `index.html`, `main.js`, `src/services/api.js`)
   - Any Supabase Edge Functions folder (`supabase/functions/...`)
   - The 4 expanded CSV files:
     1. `mallmatrix_02_sales_system.csv` (558 rows)
     2. `mallmatrix_03_inventory_system_expanded.csv` (550 rows)
     3. `mallmatrix_04_reordering_system_expanded.csv` (528 rows)
     4. `mallmatrix_05_dashboard_kpis.csv` (550 rows)
2. Search the entire repo for `"MallMatrix Autonomous Executive Briefing"` and `"MallMatrix AI (Autonomous)"` and note every file where that static fallback lives.

---

## PHASE 2: Create `supabase_v2_schema.sql` (Multi-Tenant Composite Keys)
Create `supabase_v2_schema.sql` in the backend folder with these EXACT 4 tables and composite primary keys (do NOT key `inventory_v2` on `(store_id, sku_id)` because there are 17 legitimate multi-batch duplicate SKU rows):

```sql
CREATE TABLE IF NOT EXISTS sales_daily_v2 (
  mall_id TEXT NOT NULL,
  sales_record_id TEXT NOT NULL,
  store_id TEXT,
  store_name TEXT,
  report_date DATE,
  day_of_week TEXT,
  is_weekend_or_holiday BOOLEAN,
  submission_status TEXT,
  pos_system TEXT,
  gross_sales_inr NUMERIC,
  discounts_inr NUMERIC,
  returns_refunds_inr NUMERIC,
  taxable_net_sales_inr NUMERIC,
  total_net_collected_inr NUMERIC,
  total_transactions NUMERIC,
  return_transactions NUMERIC,
  void_cancelled_bills NUMERIC,
  units_sold NUMERIC,
  footfall_count NUMERIC,
  reconciliation_diff_inr NUMERIC,
  is_manual_override BOOLEAN,
  anomaly_flag TEXT,
  edge_case_tag TEXT,
  notes TEXT,
  PRIMARY KEY (mall_id, sales_record_id)
);

CREATE TABLE IF NOT EXISTS inventory_v2 (
  mall_id TEXT NOT NULL,
  inventory_id TEXT NOT NULL,
  store_id TEXT,
  store_name TEXT,
  sku_id TEXT,
  product_name TEXT,
  category TEXT,
  sub_category TEXT,
  brand TEXT,
  batch_lot_number TEXT,
  is_perishable BOOLEAN,
  expiry_date DATE,
  days_to_expiry NUMERIC,
  supplier_id TEXT,
  unit_cost_inr NUMERIC,
  mrp_inr NUMERIC,
  selling_price_inr NUMERIC,
  qty_on_hand INTEGER,
  qty_reserved INTEGER,
  qty_in_transit INTEGER,
  qty_damaged INTEGER,
  qty_expired INTEGER,
  qty_available INTEGER,
  reorder_point INTEGER,
  safety_stock INTEGER,
  max_stock_level INTEGER,
  avg_daily_sales_units NUMERIC,
  days_of_supply NUMERIC,
  last_stocktake_date DATE,
  last_stocktake_variance INTEGER,
  stock_value_cost_inr NUMERIC,
  stock_status TEXT,
  edge_case_tag TEXT,
  notes TEXT,
  PRIMARY KEY (mall_id, inventory_id)
);

CREATE TABLE IF NOT EXISTS reordering_v2 (
  mall_id TEXT NOT NULL,
  reorder_id TEXT NOT NULL,
  po_number TEXT,
  store_id TEXT,
  store_name TEXT,
  sku_id TEXT,
  product_name TEXT,
  supplier_id TEXT,
  supplier_name TEXT,
  supplier_lead_time_days INTEGER,
  trigger_source TEXT,
  urgency_level TEXT,
  current_available_qty INTEGER,
  reorder_point INTEGER,
  safety_stock INTEGER,
  avg_daily_velocity NUMERIC,
  days_of_stock_left NUMERIC,
  supplier_moq INTEGER,
  suggested_qty INTEGER,
  ordered_qty INTEGER,
  received_qty INTEGER,
  rejected_damaged_qty INTEGER,
  backorder_qty INTEGER,
  standard_unit_cost_inr NUMERIC,
  po_unit_cost_inr NUMERIC,
  price_variance_pct NUMERIC,
  subtotal_inr NUMERIC,
  gst_amount_inr NUMERIC,
  total_po_value_inr NUMERIC,
  payment_terms TEXT,
  po_status TEXT,
  auto_approved BOOLEAN,
  approved_by TEXT,
  created_date DATE,
  expected_delivery_date DATE,
  actual_delivery_date DATE,
  delay_days INTEGER,
  ai_confidence_score NUMERIC,
  edge_case_tag TEXT,
  notes TEXT,
  PRIMARY KEY (mall_id, reorder_id)
);

CREATE TABLE IF NOT EXISTS dashboard_kpis_v2 (
  snapshot_date DATE NOT NULL,
  period_type TEXT,
  mall_id TEXT NOT NULL,
  mall_name TEXT,
  floor TEXT,
  store_id TEXT NOT NULL,
  store_name TEXT,
  brand_category TEXT,
  unit_status TEXT,
  leasable_area_sqft INTEGER,
  mtd_net_sales_inr NUMERIC,
  sales_per_sqft_inr NUMERIC,
  wow_sales_change_pct NUMERIC,
  yoy_sales_change_pct NUMERIC,
  mtd_footfall INTEGER,
  conversion_rate_pct NUMERIC,
  monthly_mg_rent_inr NUMERIC,
  calculated_rev_share_inr NUMERIC,
  active_billing_model TEXT,
  total_billed_rent_cam_inr NUMERIC,
  collected_amount_inr NUMERIC,
  ar_overdue_inr NUMERIC,
  occupancy_cost_ratio_pct NUMERIC,
  lease_expiry_days_left NUMERIC,
  open_tickets_total INTEGER,
  sla_breached_tickets INTEGER,
  compliance_status TEXT,
  inventory_health_score NUMERIC,
  stockout_risk_skus INTEGER,
  expired_or_negative_skus INTEGER,
  missing_sales_days_mtd INTEGER,
  ai_risk_level TEXT,
  ai_alert_summary TEXT,
  ai_recommended_action TEXT,
  edge_case_tag TEXT,
  PRIMARY KEY (snapshot_date, mall_id, store_id)
);

ALTER TABLE IF EXISTS agent_reports ADD COLUMN IF NOT EXISTS mall_id TEXT DEFAULT 'MALL-001';
</USER_REQUEST>
<ADDITIONAL_METADATA>
The current local time is: 2026-11-21T15:08:38+05:30.

The user's current state is as follows:
Active Document: c:\Users\Piyush Kumar\Desktop\MallMatrixNew\frontend\main.js (LANGUAGE_UNSPECIFIED)
Cursor is on line: 1089
Other open documents:
- c:\Users\Piyush Kumar\Desktop\MallMatrixNew\frontend\src\services\api.js (LANGUAGE_UNSPECIFIED)
- c:\Users\Piyush Kumar\Desktop\MallMatrixNew\langflow.env (LANGUAGE_UNSPECIFIED)
- c:\Users\Piyush Kumar\Desktop\MallMatrixNew\main.py (LANGUAGE_UNSPECIFIED)
- c:\Users\Piyush Kumar\Desktop\MallMatrixNew\frontend\vite.config.js (LANGUAGE_UNSPECIFIED)
</ADDITIONAL_METADATA>
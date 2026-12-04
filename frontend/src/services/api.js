// src/services/api.js — MallMatrix v2 API Integration Client

export const API_BASE = import.meta.env?.VITE_API_BASE || 'http://127.0.0.1:8000';
export const SUPABASE_URL =
  import.meta.env?.VITE_SUPABASE_URL || 'https://vxskwkgznjzxtgszxpms.supabase.co';
const DEFAULT_SUPABASE_ANON_KEY =
  'sb_publishable_EnreSbbeJdYJ2d34UuQuvw_qH2FF2nO';
export const SUPABASE_ANON_KEY =
  import.meta.env?.VITE_SUPABASE_ANON_KEY || DEFAULT_SUPABASE_ANON_KEY;
export const COPILOT_FUNCTION_URL =
  import.meta.env?.VITE_COPILOT_FUNCTION_URL || `${SUPABASE_URL}/functions/v1/ai-copilot`;

const PO_STATUS_MAP = {
  'Fulfilled - Closed': 'Delivered',
  'In Transit': 'Shipped',
  'Approved - Sent to Supplier': 'Approved',
  'Cancelled - Store Exit Freeze': 'Rejected',
  'Pending Finance Approval': 'Pending',
  'Delayed - Supplier Hold': 'Pending',
  'Blocked - Inventory Audit Required': 'Pending',
  'Partially Received (GRN Shortage)': 'Pending',
};

async function fetchSupabaseTable(table, params = '') {
  const url = `${SUPABASE_URL}/rest/v1/${table}${params ? `?${params}` : ''}`;
  const res = await fetch(url, {
    headers: {
      apikey: SUPABASE_ANON_KEY,
      Authorization: `Bearer ${SUPABASE_ANON_KEY}`,
    },
  });
  if (!res.ok) {
    throw new Error(`Supabase ${table} HTTP ${res.status}: ${await res.text()}`);
  }
  return await res.json();
}

async function fetchMallBootstrapFromSupabase(mallId = 'MALL-001', snapshotDate = '2026-11-20') {
  const encodedMall = encodeURIComponent(mallId);
  const encodedDate = encodeURIComponent(snapshotDate);

  const [invRows, reorderRows, kpiRows, allMallRows, salesRows, reportRows] = await Promise.all([
    fetchSupabaseTable('inventory_v2', `mall_id=eq.${encodedMall}&limit=1000`),
    fetchSupabaseTable('reordering_v2', `mall_id=eq.${encodedMall}&limit=1000`),
    fetchSupabaseTable('dashboard_kpis_v2', `mall_id=eq.${encodedMall}&snapshot_date=eq.${encodedDate}&limit=500`),
    fetchSupabaseTable('dashboard_kpis_v2', 'select=mall_id,mall_name&limit=1000'),
    fetchSupabaseTable('sales_daily_v2', `mall_id=eq.${encodedMall}&select=gross_sales_inr,total_net_collected_inr,returns_refunds_inr&limit=1000`),
    fetchSupabaseTable('agent_reports', `mall_id=eq.${encodedMall}&order=created_at.desc&limit=1`).catch(() => []),
  ]);

  const mallMap = new Map();
  for (const r of allMallRows) {
    if (r.mall_id && !mallMap.has(r.mall_id)) {
      mallMap.set(r.mall_id, r.mall_name || r.mall_id);
    }
  }
  const availableMalls = Array.from(mallMap.entries()).map(([mall_id, mall_name]) => ({
    mall_id,
    mall_name,
  }));
  const mallName = mallMap.get(mallId) || kpiRows[0]?.mall_name || mallId;

  const products = invRows.map((r) => ({
    id: String(r.inventory_id ?? ''),
    name: String(r.product_name ?? ''),
    sku: String(r.sku_id ?? ''),
    tenant: String(r.store_name ?? ''),
    unit: String(r.store_id ?? ''),
    category: String(r.category ?? ''),
    stock: Number(r.qty_available ?? 0),
    onHand: Number(r.qty_on_hand ?? 0),
    minBuffer: Math.max(1, Number(r.reorder_point ?? 2)),
    price: Number(r.unit_cost_inr ?? 0),
    incomingQty: Number(r.qty_in_transit ?? 0),
    daysOfCover: Number(r.days_of_supply ?? 0),
    batchLot: String(r.batch_lot_number ?? ''),
    stockStatus: String(r.stock_status ?? ''),
    edgeCaseTag: String(r.edge_case_tag ?? ''),
    supplierId: String(r.supplier_id ?? ''),
  }));

  const purchaseOrders = reorderRows.map((r) => {
    const rawStat = String(r.po_status ?? 'Pending');
    const uiStatus = PO_STATUS_MAP[rawStat] || 'Pending';
    const val = Number(r.total_po_value_inr ?? 0);
    const qty = Number(r.ordered_qty ?? 0);
    const unitPrice = Number(r.po_unit_cost_inr ?? 0);
    const tagStr = r.edge_case_tag ? ` • Tag: ${r.edge_case_tag}` : '';
    const notesStr = r.notes ? ` • ${r.notes}` : '';

    return {
      id: String(r.po_number || r.reorder_id || ''),
      reorderId: String(r.reorder_id ?? ''),
      supplier: String(r.supplier_name || r.supplier_id || 'Supplier'),
      vendorContact: `${r.supplier_name ?? ''} (${r.supplier_id ?? ''})`,
      leadTime: `${Number(r.supplier_lead_time_days ?? 7)} business days`,
      items: `${qty}x ${r.product_name ?? ''}`,
      tenant: `${r.store_name ?? ''} (${r.store_id ?? ''})`,
      unit: String(r.store_id ?? ''),
      value: val,
      status: uiStatus,
      rawStatus: rawStat,
      reason: `Status: ${rawStat}${tagStr}${notesStr}`,
      createdDate: String(r.created_date ?? ''),
      expectedDelivery: String(r.expected_delivery_date ?? ''),
      timeline: {
        created: String(r.created_date ?? ''),
        approved: r.approved_by ? String(r.approved_by) : null,
        shipped: uiStatus === 'Delivered' ? String(r.actual_delivery_date ?? '') : null,
        delivered: uiStatus === 'Delivered' ? String(r.actual_delivery_date ?? '') : null,
      },
      lineItems: [
        {
          name: String(r.product_name ?? ''),
          sku: String(r.sku_id ?? ''),
          qty,
          price: unitPrice,
          subtotal: val,
        },
      ],
      rejectionReason: uiStatus === 'Rejected' && r.notes ? String(r.notes) : null,
    };
  });

  const tenants = kpiRows.map((r) => {
    const rev = Number(r.mtd_net_sales_inr ?? 0);
    const arOverdue = Number(r.ar_overdue_inr ?? 0);
    return {
      id: String(r.store_id ?? ''),
      name: String(r.store_name ?? ''),
      unit: `${r.store_id ?? ''}, ${r.floor || 'Floor 1'}`,
      floor: String(r.floor || 'Floor 1'),
      category: String(r.brand_category ?? ''),
      department: String(r.brand_category ?? ''),
      skus: `${Number(r.stockout_risk_skus ?? 0)} Risk SKUs`,
      skuCount: Number(r.stockout_risk_skus ?? 0),
      stockHealth: Number(r.inventory_health_score ?? 100),
      salesToday: `₹${rev.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`,
      salesAmount: rev,
      unitsSold: Number(r.mtd_footfall ?? 0),
      turnoverRate: Number(r.conversion_rate_pct ?? 15),
      changePct: Number(r.wow_sales_change_pct ?? 0),
      sparkline: [24, 28, 30, 27, 33, 35, 38],
      posStatus: 'online',
      lastSync: 'Live (Supabase v2)',
      manager: `${r.store_name ?? ''} Manager`,
      phone: '+91 98000-00000',
      email: `${String(r.store_id ?? '').toLowerCase()}@mallmatrix.in`,
      contact: String(r.store_id ?? ''),
      status: String(r.unit_status || 'Active'),
      leaseStart: '01 May 2026',
      leaseEnd: '30 Apr 2029',
      monthlyRent: Number(r.monthly_mg_rent_inr ?? 45000),
      rentStatus: arOverdue === 0 ? 'Paid' : 'Overdue',
      terminals: 2,
      offlineSince: null,
      arOverdueInr: arOverdue,
      aiRiskLevel: String(r.ai_risk_level || 'Low'),
      complianceStatus: String(r.compliance_status || 'Compliant'),
    };
  });

  const criticalSkusCount = products.filter((p) => p.stock <= 0 || p.stockStatus.includes('Critical')).length;
  const lowBufferCount = products.filter((p) => p.stock > 0 && p.stock <= p.minBuffer).length;
  const totalMtdNetSales = kpiRows.reduce((s, r) => s + Number(r.mtd_net_sales_inr ?? 0), 0);
  const totalArOverdue = kpiRows.reduce((s, r) => s + Number(r.ar_overdue_inr ?? 0), 0);
  const storesWithOverdueRent = kpiRows.filter((r) => Number(r.ar_overdue_inr ?? 0) > 0).length;
  const totalGrossSales = salesRows.reduce((s, r) => s + Number(r.gross_sales_inr ?? 0), 0);
  const totalNetSales = salesRows.reduce((s, r) => s + Number(r.total_net_collected_inr ?? 0), 0);

  return {
    mall_id: mallId,
    mall_name: mallName,
    snapshot_date: snapshotDate,
    available_malls: availableMalls,
    products,
    tenants,
    purchaseOrders,
    inventory_summary: {
      critical_stock_skus_count: criticalSkusCount,
      low_safety_buffer_skus_count: lowBufferCount,
    },
    reorder_summary: { total_pos: purchaseOrders.length },
    sales_summary: {
      total_gross_sales_inr: totalGrossSales,
      total_net_sales_inr: totalNetSales,
    },
    kpis: {
      mall_name: mallName,
      available_malls: availableMalls,
      total_mtd_net_sales_inr: totalMtdNetSales,
      total_ar_overdue_inr: totalArOverdue,
      stores_with_overdue_rent: storesWithOverdueRent,
    },
    data_quality: null,
    latest_orchestrator_report: reportRows[0] || null,
  };
}

/**
 * Helper to handle fetch responses and extract meaningful error details.
 */
async function handleResponse(response) {
  if (!response.ok) {
    let errDetail;
    try {
      const errJson = await response.json();
      errDetail = errJson.detail || errJson.error || errJson.message || JSON.stringify(errJson);
    } catch {
      errDetail = await response.text();
    }
    throw new Error(errDetail || `HTTP ${response.status}: ${response.statusText}`);
  }
  return await response.json();
}

/**
 * 1. Bootstrap MallMatrix Dashboard State for a specific Mall
 * @param {string} mallId - e.g. "MALL-001"
 * @param {string} snapshotDate - e.g. "2026-11-20"
 */
export async function fetchMallBootstrap(mallId = 'MALL-001', snapshotDate = '2026-11-20') {
  if (import.meta.env?.VITE_API_BASE) {
    try {
      const url = `${API_BASE}/api/frontend/bootstrap?mall_id=${encodeURIComponent(mallId)}&snapshot_date=${encodeURIComponent(snapshotDate)}`;
      const res = await fetch(url);
      return await handleResponse(res);
    } catch (err) {
      console.warn('FastAPI bootstrap unreachable, falling back to direct Supabase REST:', err);
    }
  }
  return await fetchMallBootstrapFromSupabase(mallId, snapshotDate);
}

/**
 * 2. Send query to MallMatrix AI Copilot
 * @param {string} prompt
 * @param {string} mallId
 * @param {string|null} sessionId
 */
export async function askCopilot(prompt, mallId = 'MALL-001', sessionId = null) {
  const headers = { 'Content-Type': 'application/json' };
  if (SUPABASE_ANON_KEY) {
    headers['apikey'] = SUPABASE_ANON_KEY;
    headers['Authorization'] = `Bearer ${SUPABASE_ANON_KEY}`;
  }

  const res = await fetch(COPILOT_FUNCTION_URL, {
    method: 'POST',
    headers,
    body: JSON.stringify({
      prompt,
      mall_id: mallId,
      session_id: sessionId,
    }),
  });
  return await handleResponse(res);
}

/**
 * 3. Run Executive Orchestrator Audit and persist report to Supabase
 * @param {string} prompt
 * @param {string} mallId
 */
export async function runOrchestratorAudit(
  prompt = 'Generate the full MallMatrix daily operations summary and save it.',
  mallId = 'MALL-001'
) {
  const res = await fetch(`${API_BASE}/api/orchestrator/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      prompt,
      mall_id: mallId,
    }),
  });
  return await handleResponse(res);
}

/**
 * 4. Multi-Tenant CSV / Excel Dataset Ingestion (v2)
 * @param {"sales"|"inventory"|"reordering"|"dashboard_kpis"} dataset
 * @param {File} file
 * @param {string} mallId
 */
export async function uploadDatasetV2(dataset, file, mallId = 'MALL-001') {
  const formData = new FormData();
  formData.append('file', file);

  const url = `${API_BASE}/api/v2/ingest/${encodeURIComponent(dataset)}?mall_id=${encodeURIComponent(mallId)}`;
  const res = await fetch(url, {
    method: 'POST',
    body: formData,
  });
  return await handleResponse(res);
}

// Backward compatibility alias
export const uploadExcelDataset = uploadDatasetV2;

/**
 * 5. Run Data Cleaning & Audit Preservation
 * @param {string} mallId
 */
export async function runDataCleaningV2(mallId = 'MALL-001') {
  const res = await fetch(`${API_BASE}/api/v2/data-cleaning?mall_id=${encodeURIComponent(mallId)}`, {
    method: 'POST',
  });
  return await handleResponse(res);
}

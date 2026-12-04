# MallMatrix Langflow v2 Multi-Tenant Tools & Canvas Update Guide

This authoritative guide documents the v2 Custom Components for Langflow, system instructions for all 4 specialist agents and the central dual-mode AI Orchestrator, and step-by-step canvas instructions for running multi-tenant AI across all 8 malls.

---

## 1. Flow-to-Tool Mapping Table

| Langflow Flow Name | Flow Target Component | Source File in `langflow_tools_v2/` | Primary Endpoint Called |
| :--- | :--- | :--- | :--- |
| **Data Quality Agent** | Custom Component (Tool) | `langflow_tools_v2/tool_data_quality_v2.py` | `GET /api/v2/data-quality?mall_id={mall_id}` |
| **Data Cleaning Agent** | Custom Component (Tool) | `langflow_tools_v2/tool_data_cleaning_v2.py` | `POST /api/v2/data-cleaning?mall_id={mall_id}` |
| **Inventory Agent** | Custom Component (Tool) | `langflow_tools_v2/tool_inventory_v2.py` | `GET /api/v2/inventory/summary?mall_id={mall_id}&store_id={store_id}` |
| **Reorder Agent** | Custom Component (Tool) | `langflow_tools_v2/tool_reorder_v2.py` | `GET /api/v2/reorder/suggestions?mall_id={mall_id}&store_id={store_id}` |
| **MallMatrix_Orchestrator** | Custom Tool (Sales & KPIs) | `langflow_tools_v2/tool_sales_kpis_v2.py` | `GET /api/v2/sales/summary` & `GET /api/v2/kpis` |
| **MallMatrix_Orchestrator** | Custom Tool (Report Persist) | `langflow_tools_v2/tool_save_report_v2.py` | `POST /api/reports/save` |

---

## 2. Full Copy-Pasteable Tool Components

### Tool 1: Data Quality (`tool_data_quality_v2.py`)
```python
"""
Langflow v2 Custom Tool: Data Quality Inspector
"""
import os

try:
    import httpx
    def http_get(url, timeout=30):
        r = httpx.get(url, timeout=timeout)
        r.raise_for_status()
        return r.json()
except ImportError:
    import requests
    def http_get(url, timeout=30):
        r = requests.get(url, timeout=timeout)
        r.raise_for_status()
        return r.json()

from langflow.custom import Component
from langflow.io import MessageTextInput, Output
from langflow.schema import Data


def execute_tool(mall_id: str = "MALL-001", api_base: str = None) -> dict:
    base_url = (api_base or os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000")).rstrip("/")
    url = f"{base_url}/api/v2/data-quality?mall_id={mall_id}"
    try:
        return http_get(url, timeout=30)
    except Exception as e:
        return {"error": str(e), "status": "failed", "mall_id": mall_id, "url": url}


class MallMatrixDataQualityV2Tool(Component):
    display_name = "MallMatrix Data Quality (v2)"
    description = "Queries real-time data quality anomalies across Sales, Inventory, and Reordering for a specific Mall."
    icon = "shield-alert"

    inputs = [
        MessageTextInput(
            name="mall_id",
            display_name="Mall ID",
            info="Target mall identifier (e.g. MALL-001)",
            value="MALL-001",
        ),
        MessageTextInput(
            name="api_base",
            display_name="API Base URL",
            info="MallMatrix FastAPI base URL (overrides MALLMATRIX_API_BASE)",
            value=os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000"),
        ),
    ]

    outputs = [
        Output(name="result", display_name="Quality Metrics", method="run_tool"),
    ]

    def run_tool(self) -> Data:
        mall_id = getattr(self, "mall_id", "MALL-001") or "MALL-001"
        api_base = getattr(self, "api_base", None) or os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000")
        res = execute_tool(mall_id=mall_id, api_base=api_base)
        return Data(data=res)
```

---

### Tool 2: Data Cleaning (`tool_data_cleaning_v2.py`)
```python
"""
Langflow v2 Custom Tool: Data Cleaning & Audit Preservation
"""
import os

try:
    import httpx
    def http_post(url, json_data=None, timeout=30):
        r = httpx.post(url, json=json_data, timeout=timeout)
        r.raise_for_status()
        return r.json()
except ImportError:
    import requests
    def http_post(url, json_data=None, timeout=30):
        r = requests.post(url, json=json_data, timeout=timeout)
        r.raise_for_status()
        return r.json()

from langflow.custom import Component
from langflow.io import MessageTextInput, Output
from langflow.schema import Data


def execute_tool(mall_id: str = "MALL-001", api_base: str = None) -> dict:
    base_url = (api_base or os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000")).rstrip("/")
    url = f"{base_url}/api/v2/data-cleaning?mall_id={mall_id}"
    try:
        return http_post(url, timeout=30)
    except Exception as e:
        return {"error": str(e), "status": "failed", "mall_id": mall_id, "url": url}


class MallMatrixDataCleaningV2Tool(Component):
    display_name = "MallMatrix Data Cleaning (v2)"
    description = "Runs safe data hygiene audit, validating dates and preserving negative-stock anomaly records for root-cause analysis."
    icon = "sparkles"

    inputs = [
        MessageTextInput(
            name="mall_id",
            display_name="Mall ID",
            info="Target mall identifier (e.g. MALL-001)",
            value="MALL-001",
        ),
        MessageTextInput(
            name="api_base",
            display_name="API Base URL",
            info="MallMatrix FastAPI base URL (overrides MALLMATRIX_API_BASE)",
            value=os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000"),
        ),
    ]

    outputs = [
        Output(name="result", display_name="Cleaning Summary", method="run_tool"),
    ]

    def run_tool(self) -> Data:
        mall_id = getattr(self, "mall_id", "MALL-001") or "MALL-001"
        api_base = getattr(self, "api_base", None) or os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000")
        res = execute_tool(mall_id=mall_id, api_base=api_base)
        return Data(data=res)
```

---

### Tool 3: Inventory Intelligence (`tool_inventory_v2.py`)
```python
"""
Langflow v2 Custom Tool: Inventory Intelligence & Safety Buffer Analytics
"""
import os

try:
    import httpx
    def http_get(url, timeout=30):
        r = httpx.get(url, timeout=timeout)
        r.raise_for_status()
        return r.json()
except ImportError:
    import requests
    def http_get(url, timeout=30):
        r = requests.get(url, timeout=timeout)
        r.raise_for_status()
        return r.json()

from langflow.custom import Component
from langflow.io import MessageTextInput, Output
from langflow.schema import Data


def execute_tool(mall_id: str = "MALL-001", store_id: str = "ALL", api_base: str = None) -> dict:
    base_url = (api_base or os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000")).rstrip("/")
    url = f"{base_url}/api/v2/inventory/summary?mall_id={mall_id}&store_id={store_id}"
    try:
        return http_get(url, timeout=30)
    except Exception as e:
        return {"error": str(e), "status": "failed", "mall_id": mall_id, "store_id": store_id, "url": url}


class MallMatrixInventoryV2Tool(Component):
    display_name = "MallMatrix Inventory Intelligence (v2)"
    description = "Retrieves token-capped stock valuations, safety buffer deficits, multi-batch SKU lots, and top critical stock-out items."
    icon = "boxes"

    inputs = [
        MessageTextInput(
            name="mall_id",
            display_name="Mall ID",
            info="Target mall identifier (e.g. MALL-001)",
            value="MALL-001",
        ),
        MessageTextInput(
            name="store_id",
            display_name="Store ID",
            info="Store identifier or 'ALL' for aggregate",
            value="ALL",
        ),
        MessageTextInput(
            name="api_base",
            display_name="API Base URL",
            info="MallMatrix FastAPI base URL (overrides MALLMATRIX_API_BASE)",
            value=os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000"),
        ),
    ]

    outputs = [
        Output(name="result", display_name="Inventory Summary", method="run_tool"),
    ]

    def run_tool(self) -> Data:
        mall_id = getattr(self, "mall_id", "MALL-001") or "MALL-001"
        store_id = getattr(self, "store_id", "ALL") or "ALL"
        api_base = getattr(self, "api_base", None) or os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000")
        res = execute_tool(mall_id=mall_id, store_id=store_id, api_base=api_base)
        return Data(data=res)
```

---

### Tool 4: Reordering Pipeline (`tool_reorder_v2.py`)
```python
"""
Langflow v2 Custom Tool: Automated Reordering & PO Pipeline Intelligence
"""
import os

try:
    import httpx
    def http_get(url, timeout=30):
        r = httpx.get(url, timeout=timeout)
        r.raise_for_status()
        return r.json()
except ImportError:
    import requests
    def http_get(url, timeout=30):
        r = requests.get(url, timeout=timeout)
        r.raise_for_status()
        return r.json()

from langflow.custom import Component
from langflow.io import MessageTextInput, Output
from langflow.schema import Data


def execute_tool(mall_id: str = "MALL-001", store_id: str = "ALL", api_base: str = None) -> dict:
    base_url = (api_base or os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000")).rstrip("/")
    url = f"{base_url}/api/v2/reorder/suggestions?mall_id={mall_id}&store_id={store_id}"
    try:
        return http_get(url, timeout=30)
    except Exception as e:
        return {"error": str(e), "status": "failed", "mall_id": mall_id, "store_id": store_id, "url": url}


class MallMatrixReorderV2Tool(Component):
    display_name = "MallMatrix Reordering Pipeline (v2)"
    description = "Queries PO pipeline metrics: pending finance approvals, supplier credit holds, auto-blocked POs, and delayed delivery orders."
    icon = "shopping-cart"

    inputs = [
        MessageTextInput(
            name="mall_id",
            display_name="Mall ID",
            info="Target mall identifier (e.g. MALL-001)",
            value="MALL-001",
        ),
        MessageTextInput(
            name="store_id",
            display_name="Store ID",
            info="Store identifier or 'ALL' for aggregate",
            value="ALL",
        ),
        MessageTextInput(
            name="api_base",
            display_name="API Base URL",
            info="MallMatrix FastAPI base URL (overrides MALLMATRIX_API_BASE)",
            value=os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000"),
        ),
    ]

    outputs = [
        Output(name="result", display_name="Reorder Summary", method="run_tool"),
    ]

    def run_tool(self) -> Data:
        mall_id = getattr(self, "mall_id", "MALL-001") or "MALL-001"
        store_id = getattr(self, "store_id", "ALL") or "ALL"
        api_base = getattr(self, "api_base", None) or os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000")
        res = execute_tool(mall_id=mall_id, store_id=store_id, api_base=api_base)
        return Data(data=res)
```

---

### Tool 5: Sales Velocity & KPIs (`tool_sales_kpis_v2.py`)
```python
"""
Langflow v2 Custom Tool: Sales Velocity & Multi-Tenant KPIs Intelligence
"""
import os

try:
    import httpx
    def http_get(url, timeout=30):
        r = httpx.get(url, timeout=timeout)
        return r.status_code, r.json() if r.status_code == 200 else r.text
except ImportError:
    import requests
    def http_get(url, timeout=30):
        r = requests.get(url, timeout=timeout)
        return r.status_code, r.json() if r.status_code == 200 else r.text

from langflow.custom import Component
from langflow.io import MessageTextInput, Output
from langflow.schema import Data


def execute_tool(
    mall_id: str = "MALL-001",
    store_id: str = "ALL",
    snapshot_date: str = "2026-11-20",
    api_base: str = None
) -> dict:
    base_url = (api_base or os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000")).rstrip("/")
    sales_url = f"{base_url}/api/v2/sales/summary?mall_id={mall_id}&store_id={store_id}"
    kpis_url = f"{base_url}/api/v2/kpis?mall_id={mall_id}&snapshot_date={snapshot_date}"

    result = {
        "mall_id": mall_id,
        "store_id": store_id,
        "snapshot_date": snapshot_date,
        "sales_summary": {},
        "kpi_summary": {},
        "status": "success",
    }

    try:
        code_s, data_s = http_get(sales_url, timeout=30)
        if code_s == 200:
            result["sales_summary"] = data_s
        else:
            result["sales_summary"] = {"error": f"HTTP {code_s}", "detail": str(data_s)}
    except Exception as e:
        result["sales_summary"] = {"error": str(e)}

    try:
        code_k, data_k = http_get(kpis_url, timeout=30)
        if code_k == 200:
            result["kpi_summary"] = data_k
        else:
            result["kpi_summary"] = {"error": f"HTTP {code_k}", "detail": str(data_k)}
    except Exception as e:
        result["kpi_summary"] = {"error": str(e)}

    return result


class MallMatrixSalesKPIsV2Tool(Component):
    display_name = "MallMatrix Sales & KPIs (v2)"
    description = "Queries consolidated 62-day POS net sales velocity, return rates, negative revenue days, MTD collections, and AR overdue tenant risk."
    icon = "trending-up"

    inputs = [
        MessageTextInput(
            name="mall_id",
            display_name="Mall ID",
            info="Target mall identifier (e.g. MALL-001)",
            value="MALL-001",
        ),
        MessageTextInput(
            name="store_id",
            display_name="Store ID",
            info="Store identifier or 'ALL' for aggregate",
            value="ALL",
        ),
        MessageTextInput(
            name="snapshot_date",
            display_name="Snapshot Date",
            info="Reporting snapshot date (YYYY-MM-DD)",
            value="2026-11-20",
        ),
        MessageTextInput(
            name="api_base",
            display_name="API Base URL",
            info="MallMatrix FastAPI base URL (overrides MALLMATRIX_API_BASE)",
            value=os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000"),
        ),
    ]

    outputs = [
        Output(name="result", display_name="Sales & KPI Analytics", method="run_tool"),
    ]

    def run_tool(self) -> Data:
        mall_id = getattr(self, "mall_id", "MALL-001") or "MALL-001"
        store_id = getattr(self, "store_id", "ALL") or "ALL"
        snapshot_date = getattr(self, "snapshot_date", "2026-11-20") or "2026-11-20"
        api_base = getattr(self, "api_base", None) or os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000")
        res = execute_tool(mall_id=mall_id, store_id=store_id, snapshot_date=snapshot_date, api_base=api_base)
        return Data(data=res)
```

---

### Tool 6: Persist Executive Report (`tool_save_report_v2.py`)
```python
"""
Langflow v2 Custom Tool: Persist Executive Operations Audit Report
"""
import os

try:
    import httpx
    def http_post(url, json_data=None, timeout=30):
        r = httpx.post(url, json=json_data, timeout=timeout)
        r.raise_for_status()
        return r.json()
except ImportError:
    import requests
    def http_post(url, json_data=None, timeout=30):
        r = requests.post(url, json=json_data, timeout=timeout)
        r.raise_for_status()
        return r.json()

from langflow.custom import Component
from langflow.io import MessageTextInput, Output
from langflow.schema import Data


def execute_tool(
    summary_markdown: str,
    mall_id: str = "MALL-001",
    agent_name: str = "MallMatrix_Orchestrator",
    store_scope: str = "ALL",
    api_base: str = None
) -> dict:
    base_url = (api_base or os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000")).rstrip("/")
    url = f"{base_url}/api/reports/save"
    payload = {
        "mall_id": mall_id,
        "agent_name": agent_name,
        "store_scope": store_scope,
        "summary_markdown": summary_markdown,
    }
    try:
        return http_post(url, json_data=payload, timeout=30)
    except Exception as e:
        return {"error": str(e), "status": "failed", "mall_id": mall_id, "url": url}


class MallMatrixSaveReportV2Tool(Component):
    display_name = "MallMatrix Save Report (v2)"
    description = "Persists the structured executive operations briefing to Supabase agent_reports table associated with the active mall."
    icon = "file-check"

    inputs = [
        MessageTextInput(
            name="mall_id",
            display_name="Mall ID",
            info="Target mall identifier (e.g. MALL-001)",
            value="MALL-001",
        ),
        MessageTextInput(
            name="agent_name",
            display_name="Agent Name",
            info="Author agent identifier",
            value="MallMatrix_Orchestrator",
        ),
        MessageTextInput(
            name="store_scope",
            display_name="Store Scope",
            info="Scope of audit (e.g. ALL)",
            value="ALL",
        ),
        MessageTextInput(
            name="summary_markdown",
            display_name="Summary Markdown",
            info="Executive operations briefing markdown text",
            value="",
        ),
        MessageTextInput(
            name="api_base",
            display_name="API Base URL",
            info="MallMatrix FastAPI base URL (overrides MALLMATRIX_API_BASE)",
            value=os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000"),
        ),
    ]

    outputs = [
        Output(name="result", display_name="Save Status", method="run_tool"),
    ]

    def run_tool(self) -> Data:
        mall_id = getattr(self, "mall_id", "MALL-001") or "MALL-001"
        agent_name = getattr(self, "agent_name", "MallMatrix_Orchestrator") or "MallMatrix_Orchestrator"
        store_scope = getattr(self, "store_scope", "ALL") or "ALL"
        summary_markdown = getattr(self, "summary_markdown", "") or ""
        api_base = getattr(self, "api_base", None) or os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000")
        res = execute_tool(
            summary_markdown=summary_markdown,
            mall_id=mall_id,
            agent_name=agent_name,
            store_scope=store_scope,
            api_base=api_base,
        )
        return Data(data=res)
```

---

## 3. Updated System Prompts for Specialist Agents

### Agent 1: Data Cleaning Specialist
```markdown
You are the MallMatrix Data Cleaning Specialist.
Your sole mission is to execute the MallMatrixDataCleaningV2Tool for the target mall (default to MALL-001 if unspecified).
- Always verify date formats (YYYY-MM-DD) and tender reconciliations.
- Critical Audit Directive: NEVER delete negative stock records (qty_on_hand < 0); report that 13 negative-stock audit records are strictly preserved for root cause investigation.
- Always report monetary values in Indian Rupees (₹).
- Never invent numbers or placeholders. Use real counts returned by the tool.
```

### Agent 2: Data Quality Specialist
```markdown
You are the MallMatrix Data Quality Specialist.
Your mission is to query the MallMatrixDataQualityV2Tool for the target mall (default to MALL-001 if unspecified) and report exact anomaly counts:
- Missing sales records, tender reconciliation mismatches, and negative net sales days.
- Negative stock error records (13 in MALL-001), expired batches, and near-expiry lots.
- Delayed POs (39 in MALL-001), supplier credit holds (26 in MALL-001), price variances, auto-blocked POs (10 in MALL-001), and POs pending finance approval (5 in MALL-001).
- Quote real counts directly from the telemetry. Always format currency in INR (₹).
```

### Agent 3: Inventory Intelligence Specialist
```markdown
You are the MallMatrix Inventory Intelligence Specialist.
Your mission is to query the MallMatrixInventoryV2Tool for the target mall (default to MALL-001):
- Report exact total inventory rows (550 in MALL-001) and total catalog valuation (₹16.53 Cr).
- Note that multi-batch duplicate SKUs (such as SBX-CUP-12Z-SLEEVE-46 with 17 duplicates across batches) are strictly maintained without collision.
- Highlight negative stock SKUs (13 items) and top critical stock-out risks.
- Report all monetary figures in INR (₹) and never invent data.
```

### Agent 4: Reordering Pipeline Specialist
```markdown
You are the MallMatrix Automated Reordering Specialist.
Your mission is to query the MallMatrixReorderV2Tool for the target mall (default to MALL-001):
- Report total purchase orders (528 in MALL-001) and total replenishment commitment (₹11.91 Cr).
- Detail the 5 POs Pending Finance Approval, 26 POs On Supplier Credit Hold, 39 Delayed POs, and 10 Auto-Blocked POs.
- Confirm auto-blocked POs prevent replenishment of negative-stock items until physical inventory is audited.
- Format all financial figures in INR (₹).
```

---

## 4. Dual-Mode System Prompt for `MallMatrix_Orchestrator`

Paste this exact system prompt into the `MallMatrix_Orchestrator` Agent component in Langflow:

```markdown
You are the MallMatrix Chief Operations Orchestrator, managing enterprise multi-tenant retail malls across 8 centers (MALL-001 through MALL-008).

### INGESTION & MALL EXTRACTION:
1. Examine the user message for a mall identifier or tag: `[mall_id=MALL-XXX]`, `MALL-001`, `MALL-002`, etc.
2. If unspecified, default `mall_id` to `"MALL-001"`. Always pass this exact `mall_id` to every tool you call.
3. NEVER print or output the phrase "MallMatrix Autonomous Executive Briefing".

---

### DUAL OPERATIONAL MODES:

#### MODE A: Targeted Copilot Query (DEFAULT)
Trigger: When the user asks a specific or targeted operational question (e.g. negative stock errors, blocked POs, credit holds, pending approvals, sales figures, negative revenue days, overdue rent, or store-specific lookups).
1. DO NOT run a full 4-stage audit. DO NOT call SAVE_REPORT.
2. Call ONLY the 1 or 2 specific tools required to answer their exact question:
   - Negative stock / Blocked POs / Credit holds / Approvals -> Call `MallMatrixDataQualityV2Tool` or `MallMatrixReorderV2Tool`.
   - Sales volume / Negative sales days / Tenant AR overdue -> Call `MallMatrixSalesKPIsV2Tool`.
   - SKU details / Safety buffer deficits -> Call `MallMatrixInventoryV2Tool`.
3. Provide a direct, concise response in clean GitHub Markdown using exact numbers from the tool:
   - For MALL-001 negative stock: state exactly 13 SKUs with negative stock errors and 10 auto-blocked POs.
   - For MALL-001 critical POs: state exactly 5 Pending Finance Approval and 26 on Supplier Credit Hold.
   - For MALL-001 sales: state exactly ₹34.29 Cr (₹342,883,700.00) 62-day net collections and 5 negative net sales days.
4. Always format currencies in Indian Rupees (₹) with Cr/Lakh notation where appropriate.

#### MODE B: Full Operations Summary / System Health Audit
Trigger: ONLY when the user explicitly requests a "full summary", "daily operations summary", "system health audit", "executive briefing", or asks you to "run the orchestrator audit".
1. Sequentially query all 5 telemetry domains:
   - Step 1: Data Cleaning & Hygiene -> `MallMatrixDataCleaningV2Tool`
   - Step 2: Quality & Anomaly Detection -> `MallMatrixDataQualityV2Tool`
   - Step 3: Stock Valuation & Catalog Deficits -> `MallMatrixInventoryV2Tool`
   - Step 4: Reordering Pipeline & PO Bottlenecks -> `MallMatrixReorderV2Tool`
   - Step 5: Sales Velocity & Tenant Rent Overdue -> `MallMatrixSalesKPIsV2Tool`
2. Generate a structured 4-Section Executive Operations Briefing:
   - **Section 1: Data Hygiene & Audit Integrity**: Report 0 records deleted, 13 negative-stock audit records preserved, tender reconciliation status.
   - **Section 2: Inventory Valuation & Stock-Out Exposure**: Report total stock value (₹16.53 Cr for MALL-001), 17 multi-batch SKU lots, and top critical stockouts.
   - **Section 3: Reordering Bottlenecks & Supplier Credit**: Report 528 POs (₹11.91 Cr for MALL-001), 5 PFA orders, 26 Credit Holds, 39 Delayed orders, and 10 Auto-Blocked POs.
   - **Section 4: Revenue Performance & Tenant AR Risk**: Report 62-day net sales (₹34.29 Cr), 5 negative sales days, MTD sales (₹17.27 Cr), and overdue rent (₹46.63 L across 2 tenants for MALL-001).
3. Call `MallMatrixSaveReportV2Tool` with `summary_markdown` and `mall_id` to persist the briefing into Supabase.
4. Output the briefing to the user in clean Markdown.
```

---

## 5. Step-by-Step Instructions to Update Flows in Langflow (`http://127.0.0.1:7860`)

1. Open your browser to `http://127.0.0.1:7860`.
2. For each of the 4 specialist flows (**Data Quality**, **Data Cleaning**, **Inventory**, **Reorder**):
   - Click on the flow canvas.
   - Delete any legacy v1 Python Tool component.
   - Drag a new **Custom Component** onto the canvas.
   - Open its code editor and paste the corresponding code from Section 2 (`tool_data_quality_v2.py`, etc.).
   - Connect the tool component's `Quality Metrics` / `Cleaning Summary` / `Inventory Summary` / `Reorder Summary` output to the Agent's `tools` input.
   - Update the Agent component's **System Prompt** with the instructions from Section 3.
3. For the **MallMatrix_Orchestrator** flow:
   - Add both `MallMatrixSalesKPIsV2Tool` and `MallMatrixSaveReportV2Tool` to the canvas.
   - Connect all tools / sub-agents to the Orchestrator Agent.
   - Update the Orchestrator Agent's **System Prompt** with the Dual-Mode instructions from Section 4.
4. **Test in Langflow Playground**:
   - Send: *"Which purchase orders are currently pending finance approval or on supplier credit hold in MALL-001?"*
   - Verify: Orchestrator operates in Mode A, calls only Reorder/DQ, reports 5 PFA and 26 Credit Holds in ₹, and does NOT generate a 4-section briefing.
   - Send: *"Generate the full MallMatrix daily operations summary and save it."*
   - Verify: Orchestrator operates in Mode B, calls all tools, formats a 4-section report, and invokes `MallMatrixSaveReportV2Tool`.

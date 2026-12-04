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

try:
    from langflow.custom import Component
    from langflow.io import MessageTextInput, Output
    from langflow.schema import Data
except ImportError:
    Component = object
    MessageTextInput = lambda **kwargs: kwargs
    Output = lambda **kwargs: kwargs
    class Data:
        def __init__(self, data=None):
            self.data = data or {}


def execute_tool(
    mall_id: str = "MALL-001",
    store_id: str = "ALL",
    snapshot_date: str = "2026-11-20",
    api_base: str = None
) -> dict:
    """Queries and combines 62-day Sales Analytics and Multi-Tenant Tenant KPIs."""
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
    documentation = "https://mallmatrix.internal/docs/tools/sales-kpis"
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

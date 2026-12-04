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


def execute_tool(mall_id: str = "MALL-001", store_id: str = "ALL", api_base: str = None) -> dict:
    """Executes the token-capped Reordering Suggestions query (<20,000 chars)."""
    base_url = (api_base or os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000")).rstrip("/")
    url = f"{base_url}/api/v2/reorder/suggestions?mall_id={mall_id}&store_id={store_id}"
    try:
        return http_get(url, timeout=30)
    except Exception as e:
        return {
            "error": str(e),
            "status": "failed",
            "mall_id": mall_id,
            "store_id": store_id,
            "url": url,
        }


class MallMatrixReorderV2Tool(Component):
    display_name = "MallMatrix Reordering Pipeline (v2)"
    description = "Queries PO pipeline metrics: pending finance approvals, supplier credit holds, auto-blocked POs, and delayed delivery orders."
    documentation = "https://mallmatrix.internal/docs/tools/reorder"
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

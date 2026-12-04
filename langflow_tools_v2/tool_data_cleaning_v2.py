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


def execute_tool(mall_id: str = "MALL-001", api_base: str = None) -> dict:
    """Executes the safe data cleaning check preserving audit negative stock records."""
    base_url = (api_base or os.getenv("MALLMATRIX_API_BASE", "http://127.0.0.1:8000")).rstrip("/")
    url = f"{base_url}/api/v2/data-cleaning?mall_id={mall_id}"
    try:
        return http_post(url, timeout=30)
    except Exception as e:
        return {
            "error": str(e),
            "status": "failed",
            "mall_id": mall_id,
            "url": url,
        }


class MallMatrixDataCleaningV2Tool(Component):
    display_name = "MallMatrix Data Cleaning (v2)"
    description = "Runs safe data hygiene audit, validating dates and preserving negative-stock anomaly records for root-cause analysis."
    documentation = "https://mallmatrix.internal/docs/tools/data-cleaning"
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

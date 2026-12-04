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
    summary_markdown: str,
    mall_id: str = "MALL-001",
    agent_name: str = "MallMatrix_Orchestrator",
    store_scope: str = "ALL",
    api_base: str = None
) -> dict:
    """Saves the executive operations briefing to the Supabase agent_reports table."""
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
        return {
            "error": str(e),
            "status": "failed",
            "mall_id": mall_id,
            "url": url,
        }


class MallMatrixSaveReportV2Tool(Component):
    display_name = "MallMatrix Save Report (v2)"
    description = "Persists the structured executive operations briefing to Supabase agent_reports table associated with the active mall."
    documentation = "https://mallmatrix.internal/docs/tools/save-report"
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

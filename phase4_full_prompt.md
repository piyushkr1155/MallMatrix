<USER_REQUEST>
# PHASE 4 ONLY: Upgrade FastAPI (`main.py`) with `v2` Multi-Tenant, Token-Capped Endpoints & Dynamic Copilot/Orchestrator AI

Phase 3 is complete and all 4 `v2` tables (`sales_daily_v2`, `inventory_v2`, `reordering_v2`, `dashboard_kpis_v2`) are populated in Supabase. Execute **Phase 4 completely** without skipping any endpoint, null-guard, or verification assertion.

## STRICT RULES
1. **DO NOT SKIP ANY ENDPOINT OR TEST:** Implement all 10 backend items below in `main.py`. No `TODO`, `pass`, or placeholder returns.
2. **DO NOT BREAK EXISTING v1 ENDPOINTS:** Keep all existing `/api/...` v1 routes intact while adding `/api/v2/...`, upgrading `/api/frontend/bootstrap`, and fixing `/api/copilot/chat` + `/api/orchestrator/run`.
3. **ERADICATE HARDCODED AI RESPONSES:** Search the entire backend directory (and any Supabase Edge Functions folder if present) for `"MallMatrix Autonomous Executive Briefing"` and `"MallMatrix AI (Autonomous)"`. Delete any static/canned fallback from the Copilot chat path.
4. **SAFE EMPTY-TABLE HANDLING FOR ALL 8 MALLS:** `MALL-001` has data in all 4 `v2` tables, while `MALL-002` through `MALL-008` currently only have rows in `dashboard_kpis_v2`. Every endpoint MUST handle empty DataFrames gracefully (returning `0`s and `[]`, NEVER throwing `KeyError` or `500` when queried for `MALL-002`..`MALL-008`).
5. **ENFORCE LLM TOKEN CAPPING:** Never dump all 550 `inventory_v2` or 528 `reordering_v2` rows into Langflow or Groq. Summary endpoints MUST return exact aggregates + capped top critical slices so serialized JSON stays under `15,000` characters.
6. **MANDATORY VERIFICATION GATE:** You MUST write and run `test_phase4_api.py` against the live FastAPI server (`http://127.0.0.1:8000`) and verify every single assertion prints `PASS`. Fix any failure before replying.

---

## STEP 1: Verify Dependencies & `.env`
1. Confirm `main.py` has access to `pandas`, `httpx`, `python-multipart`, `fastapi`, `pydantic`, `supabase`, and `python-dotenv` inside `venv`.
2. Check `.env` contains:
   - `SUPABASE_URL`
   - `SUPABASE_SERVICE_KEY`
   - `LANGFLOW_URL` (default `http://127.0.0.1:7860`)
   - `LANGFLOW_API_KEY`
   - `ORCHESTRATOR_FLOW_ID`
   - `GROQ_API_KEY`
   *(If `GROQ_API_KEY` is missing in `.env`, still implement the full Groq fallback code cleanly and report clearly in your final output if the live Copilot test needs `GROQ_API_KEY` or running Langflow.)*

---

## STEP 2: Implement All 10 Upgrades in `main.py`

### 1. Paginated Multi-Tenant Helper (`fetch_all_rows_v2`)
Add a helper function:
```python
def fetch_all_rows_v2(
    table_name: str,
    mall_id: str | None = "MALL-001",
    store_id: str | None = None,
    snapshot_date: str | None = None,
) -> pd.DataFrame:
</USER_REQUEST>
<ADDITIONAL_METADATA>
The current local time is: 2026-11-21T15:40:26+05:30.

The user's current state is as follows:
Active Document: c:\Users\Piyush Kumar\Desktop\MallMatrixNew\frontend\main.js (LANGUAGE_UNSPECIFIED)
Cursor is on line: 1089
Other open documents:
- c:\Users\Piyush Kumar\Desktop\MallMatrixNew\frontend\src\services\api.js (LANGUAGE_UNSPECIFIED)
- c:\Users\Piyush Kumar\Desktop\MallMatrixNew\langflow.env (LANGUAGE_UNSPECIFIED)
- c:\Users\Piyush Kumar\Desktop\MallMatrixNew\main.py (LANGUAGE_UNSPECIFIED)
- c:\Users\Piyush Kumar\Desktop\MallMatrixNew\frontend\vite.config.js (LANGUAGE_UNSPECIFIED)
</ADDITIONAL_METADATA>
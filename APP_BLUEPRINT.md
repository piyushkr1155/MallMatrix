# MallMatrixNew — Application Blueprint (`APP_BLUEPRINT.md`)

> Comprehensive, code-verified architectural and functional reference for **MallMatrix v2** (`MallMatrixNew`).  
> Every file path, symbol, route, UI control, API endpoint, schema, and behavior documented below is derived strictly from the repository source files. Partially implemented, client-only/hardcoded, or placeholder features are explicitly tagged with `[MOCK]`, `[WIP]`, or `[STUB]`.

---

## 1. Project Overview & Tech Stack

### 1.1 What the Application Does
**MallMatrix** is a multi-tenant mall retail operations, inventory management, automated purchase-order (PO) replenishment, POS sales analytics, and AI Copilot platform (`MallMatrix API v2` + Vanilla JS/Vite SPA).

Based on the actual implemented code, the platform provides:
- **Multi-Mall Telemetry & Analytics (Backend + Supabase):** Aggregates sales (`sales_daily_v2`), inventory (`inventory_v2`), PO reordering (`reordering_v2`), and store-level KPI snapshots (`dashboard_kpis_v2`) across 8 malls (`MALL-001` through `MALL-008`, with `MALL-001` containing full SKU/PO/sales datasets and all 8 malls containing KPI snapshots on `2026-11-20`), plus a legacy v1 analytics/ingestion compatibility layer (`inventory_snapshot`, `promotions`, `purchase_orders`, `returns`, `sales`).
- **Frontend Operations Console (`frontend/`):** A single-page application (`frontend/index.html` + `frontend/main.js`) featuring a public marketing landing view, a client-side sign-in view, a 404 fallback view, and 9 protected operational views (`dashboard`, `inventory`, `reordering`, `sales`, `staff`, `tenants`, `copilot`, `export`, `profile`) with Light/Dark theming, USD/INR currency switching, global `Ctrl+K` command palette, slide-over drawers, and client-side CSV/Excel/PDF report generation.
- **AI Copilot & Executive Orchestrator:**
  - **AI Copilot (`askCopilot`):** Frontend calls the deployed Supabase Edge Function `ai-copilot` (`supabase/functions/ai-copilot/index.ts`), which forwards prompts to a configured Langflow flow (`${LANGFLOW_URL}/api/v1/run/${ORCHESTRATOR_FLOW_ID}`) and falls back to Groq (`llama-3.3-70b-versatile`) grounded in live Supabase telemetry if Langflow fails or times out.
  - **Executive Orchestrator Audit (`runOrchestratorAudit`):** FastAPI endpoint `POST /api/orchestrator/run` (`main.py`) tries Langflow → Groq → deterministic context-grounded summary, and persists reports into Supabase `agent_reports`.
  - **Langflow v2 Custom Tools (`langflow_tools_v2/`):** Six Langflow `Component` wrappers that call the FastAPI v2 endpoints (`data-quality`, `data-cleaning`, `inventory/summary`, `reorder/suggestions`, `sales/summary` + `kpis`, and `reports/save`).

### 1.2 Tech Stack

| Layer | Technology / Library | Source / Evidence |
| :--- | :--- | :--- |
| **Frontend Runtime & Bundler** | Vanilla ES Modules + HTML5 + CSS3, bundled with **Vite** (`^6.0.0`) | `frontend/package.json`, `frontend/vite.config.js` |
| **Frontend Styling System** | Custom CSS3 with CSS Custom Properties (`--bg`, `--surface`, `--accent`, etc.), Light ("Violet Pulse") & Dark (`html.dark`) themes, Google Fonts (`Plus Jakarta Sans`, `JetBrains Mono`, `Manrope`, `Cabin`, `Instrument Serif`, `Inter`) | `frontend/style.css`, `frontend/landing.css`, `frontend/index.html` |
| **Frontend State Management** | Plain JS global state objects `MallState` and `window.MallApp`, persisted selectively to `localStorage` and `sessionStorage` | `frontend/main.js`, `frontend/src/services/*.js`, `frontend/src/utils/*.js` |
| **Frontend Export Libraries** | **SheetJS** (`xlsx@^0.18.5`), **jsPDF** (`jspdf@^4.2.1`), **jsPDF-AutoTable** (`jspdf-autotable@^5.0.9`), browser `Blob` CSV with UTF-8 BOM (`\uFEFF`) | `frontend/package.json`, `frontend/src/utils/exportData.js` |
| **Frontend Supabase Package** | `@supabase/supabase-js` (`^2.119.2`) listed in `package.json`; runtime code in `frontend/src/services/api.js` uses native `fetch()` directly against Supabase REST `/rest/v1/*` and Edge Function `/functions/v1/ai-copilot` | `frontend/package.json`, `frontend/src/services/api.js` |
| **Frontend Hosting / Routing** | Vercel SPA rewrite (`/(.*) -> /index.html`) | `frontend/vercel.json` |
| **Backend API Framework** | **FastAPI** (`0.165.0`), **Uvicorn** (`0.54.0`), **Starlette** (`1.10.0`), **Pydantic** (`2.14.4`) | `requirements.txt`, `main.py` |
| **Backend Data & HTTP Clients** | **Pandas** (`3.1.1`), **NumPy** (`2.5.5`), **OpenPyXL** (`3.1.5`), **HTTPX** (`0.28.1`) | `requirements.txt`, `main.py` |
| **Database & BaaS** | **Supabase** (PostgreSQL 17, REST API, Edge Functions Deno runtime, `supabase==2.34.1` Python client) — Project Ref `vxskwkgznjzxtgszxpms` | `.env`, `supabase/.temp/linked-project.json`, `supabase_v2_schema.sql`, `main.py` |
| **Edge Function Runtime** | **Deno** (`Deno.serve`, `Deno.env.get`), `@supabase/supabase-js@2` via `esm.sh` | `supabase/functions/ai-copilot/index.ts` |
| **AI & Agent Orchestration** | **Langflow** (`langflow-env`, `langflow.env`, custom components in `langflow_tools_v2/`) and **Groq API** (`https://api.groq.com/openai/v1/chat/completions`, model `llama-3.3-70b-versatile`) | `main.py`, `supabase/functions/ai-copilot/index.ts`, `langflow.env`, `langflow_tools_v2/` |
| **Authentication** | `[MOCK]` Client-side hardcoded credential check (`DEMO_CREDENTIALS`) with random token in `localStorage` | `frontend/src/services/auth.js` |

### 1.3 Environment Variables

| File | Variables Used |
| :--- | :--- |
| `.env` (root) | `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`, `SUPABASE_SERVICE_KEY`, `SUPABASE_DB_URL`, `SUPABASE_ACCESS_TOKEN`, `LANGFLOW_URL`, `LANGFLOW_API_KEY`, `ORCHESTRATOR_FLOW_ID`, `MALLMATRIX_API_BASE` (plus optional `GROQ_API_KEY` read by `main.py`) |
| `langflow.env` | `LANGFLOW_AUTO_LOGIN`, `LANGFLOW_SUPERUSER_PASSWORD`, `LANGFLOW_SSRF_ALLOWED_HOSTS`, `LANGFLOW_EVENT_DELIVERY`, `MALLMATRIX_API_BASE` |
| `frontend/.env` | `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`, `VITE_LANGFLOW_URL` (`/api/langflow`), `VITE_LANGFLOW_API_KEY`, `VITE_ORCHESTRATOR_FLOW_ID` (optional runtime vars in `api.js`: `VITE_API_BASE`, `VITE_COPILOT_FUNCTION_URL`) |
| Supabase Edge Function Secrets | `LANGFLOW_URL`, `LANGFLOW_API_KEY`, `ORCHESTRATOR_FLOW_ID`, and optional `GROQ_API_KEY` (plus auto-injected `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, `SUPABASE_ANON_KEY`) |

### 1.4 High-Level Folder Structure

```text
MallMatrixNew/
├── .env                                 # Backend & Langflow secrets/config
├── langflow.env                         # Langflow runtime env vars
├── main.py                              # FastAPI v1 & v2 server + AI Copilot/Orchestrator bridge
├── requirements.txt                     # Python backend dependencies
├── supabase_v2_schema.sql               # PostgreSQL DDL for v2 tables & agent_reports column
├── upload_data.py                       # v1 Excel-to-Supabase batch uploader
├── load_expanded_csvs.py                # v2 CSV-to-Supabase bulk loader + count assertions
├── test_langflow_tools_v2.py            # Automated tests for langflow_tools_v2 against localhost:8000
├── test_phase4_api.py                   # Phase 4 FastAPI endpoint test suite
├── verify_v2_system.py                  # Full-stack 8-gate verification script
├── extract_prompt.py                    # Local helper script to extract prompt from transcript logs
├── langflow_v2_updates.md               # Guide & instructions for Langflow v2 flows/tools
├── full_task_prompt.md / phase4_*       # Saved task prompt/spec artifacts
├── data/                                # Source datasets (v1 .xlsx and v2 .csv files)
├── langflow_tools_v2/                   # 6 Langflow custom Component Python modules
│   ├── tool_data_cleaning_v2.py
│   ├── tool_data_quality_v2.py
│   ├── tool_inventory_v2.py
│   ├── tool_reorder_v2.py
│   ├── tool_sales_kpis_v2.py
│   └── tool_save_report_v2.py
├── supabase/
│   ├── .temp/                           # Supabase CLI link metadata (linked-project.json, cli-latest)
│   └── functions/
│       └── ai-copilot/
│           └── index.ts                 # Deployed Supabase Edge Function (Langflow + Groq fallback)
└── frontend/
    ├── .env                             # Vite client env vars
    ├── .vscode/tasks.json               # Auto-run `npm run dev` task on folder open
    ├── package.json                     # Vite & export dependencies
    ├── vite.config.js                   # Multi-page Rollup input (index.html, landing.html) + /api/langflow proxy
    ├── vercel.json                      # SPA rewrite to /index.html
    ├── index.html                       # Single-file DOM container for Landing, Login, App Shell, Modals/Drawers, 404
    ├── landing.html                     # Standalone landing page HTML entry point
    ├── landing.js                       # Isolated script for standalone landing.html
    ├── landing.css                      # Scoped landing page styles (.lp-root)
    ├── style.css                        # Main app design system, dark mode overrides, responsive rules (10,714 lines)
    ├── main.js                          # Core SPA controller (MallState + window.MallApp, 8,797 lines)
    ├── mallmatrix_logo.jpg              # Brand icon asset (also mirrored in frontend/public/)
    └── src/
        ├── data/mallData.js             # Hardcoded fallback data (48 stores, 8 SKUs, 4 POs, 4 staff) + formatters
        ├── services/
        │   ├── api.js                   # Supabase REST bootstrap, Edge Function askCopilot, FastAPI upload/orchestrator
        │   ├── auth.js                  # [MOCK] Demo credential auth & localStorage session
        │   └── profile.js               # Default profile data & localStorage persistence
        └── utils/
            ├── exportData.js            # Pure browser CSV, Excel (SheetJS), and PDF (jsPDF) exporter
            └── toast.js                 # ToastProvider & useToast notification manager
```

---

## 2. Global Layout & Navigation Architecture

### 2.1 Root Layout Wrappers, Theme Initialization & Auth Guards
- **HTML Shell (`frontend/index.html`):**
  - Inline `<head>` script (`lines 22-37`) checks `localStorage.getItem('theme')` or `window.matchMedia('(prefers-color-scheme: dark)')` before first paint and toggles `document.documentElement.classList.add('dark')` + `colorScheme`.
  - Contains 4 mutually exclusive top-level root views toggled via `style.display` in `MallApp.switchView()` (`frontend/main.js:827-918`):
    1. `#view-landing` (`style="display: none;"`, shown as `block`)
    2. `#view-login` (`style="display: none;"`, shown as `flex`)
    3. `#appLayout` (`<div class="app-layout">`, shown as `flex`) — houses the persistent Sidebar, Main Header, 9 `.view-panel` sections, shared modals/drawers, and `#toastContainer`.
    4. `#view-not-found` (`style="display: none;"`, shown as `flex`)
- **App Initialization (`frontend/main.js:132-158` & `8795-8797`):**
  - On `DOMContentLoaded`, `MallApp.init()` runs: `initTheme()`, `loadStateFromStorage()`, `bindNavigation()`, `bindModals()`, `bindInventoryFilters()`, `bindCopilot()`, `bindCommandPalette()`, `updateNotificationBadge()`, `renderAll()`, `syncWithBackend()` (async), `initLanding()`, `updateUserProfile()`, `checkRoute()`, `bindProfileDropdown()`, attaches `popstate`/`hashchange` listeners, and runs `simulateRefresh(600)` if starting on a protected app view.
- **Auth Guard / Middleware (`frontend/main.js:726-803`):**
  - Protected views list: `PROTECTED_VIEWS = ['dashboard', 'inventory', 'reorder', 'sales', 'staff', 'tenants', 'export', 'copilot', 'profile']`.
  - Executed client-side in `MallApp.navigateRoute()` and `MallApp.checkRoute()` using `isAuthenticated()` (`frontend/src/services/auth.js:81-84`):
    - If unauthenticated user requests any view in `PROTECTED_VIEWS`: saves target path in `sessionStorage.setItem('mallmatrix_redirect_after_login', returnPath)` and switches to `login` (`/login`).
    - If authenticated user visits `/login`: redirects immediately to `dashboard` (`/dashboard`).
  - **Role-Based Visibility Rules:** None enforced in UI (`[MOCK]`). `DEFAULT_PROFILE.accessLevel` is `'Admin'` with all 6 permission flags (`inv`, `reorder`, `sales`, `staff`, `tenants`, `export`) hardcoded `granted: true` (`frontend/src/services/profile.js:36-44`), and no conditional route/button hiding exists.

### 2.2 Persistent UI Elements inside `#appLayout`

#### A. Sidebar (`#sidebar`, `frontend/index.html:391-559`, CSS `--sidebar-width: 250px` / collapsed `72px`)
- **Backdrop:** `#sidebarBackdrop` (for `<1024px` mobile overlay drawer).
- **Brand Header:** `<a href="/">` (`MallApp.navigateRoute('/', event)`) displaying `/mallmatrix_logo.jpg` and `MallMatrix` wordmark.
- **Primary CTA Button:** `#sidebarCreateOrderBtn` (`"Create New Order"`) → opens `#newProductModal`.
- **Navigation Menu (`<nav class="sidebar-menu">`):**
  1. `#nav-dashboard` (`data-view="dashboard"`, label `"Dashboard"`) → `/dashboard`
  2. `#nav-inventory` (`data-view="inventory"`, label `"Inventory"`) → `/inventory`
  3. `#nav-reorder` (`data-view="reorder"`, label `"Reordering System"`) → `/reordering`
  4. `#nav-sales` (`data-view="sales"`, label `"Manage Sales"`) → `/sales`
  5. `#nav-staff` (`data-view="staff"`, label `"Staff Management"`) → `/staff`
  6. `#nav-tenants` (`data-view="tenants"`, label `"Tenant Stores"`) → `/tenants`
  7. `#nav-copilot` (`data-view="copilot"`, label `"AI Copilot"` + `"Smart"` badge) → `/copilot`
  8. `#nav-export` (`data-view="export"`, label `"Export Center"`) → `/export`
  9. `#nav-settings` (no `data-view`, `onclick="MallApp.openSettingsModal()"`, label `"Inventory Settings"`) → opens `#settingsModal`
- **Collapse Toggle:** `#sidebarCollapseBtn` (`"Collapse Sidebar"` / `"Expand Sidebar"`, shortcut `Ctrl+[` / `Cmd+[`) toggles `body.sidebar-is-collapsed` and persists to `localStorage` (`mallmatrix_sidebar_collapsed`).
- **Sidebar User Footer:** Avatar (`.user-avatar-preview`), name (`.user-footer-name`), role (`.user-footer-role`) linking to `/profile`, plus `.user-footer-logout-btn` (`MallApp.logout()`).

#### B. Two-Row Top Header (`#mainAppHeader`, `frontend/index.html:564-788`)
- **Row 1 — Utility Bar (`.header-row-utility`):**
  - Left:
    - `#mobileMenuBtn`: Hamburger toggle visible under `1024px`. *(Note: has `onclick="MallApp.toggleMobileSidebar()"` which is undefined on `MallApp`, while `bindNavigation()` also attaches `openMobileSidebar()` via `addEventListener`.)*
    - `#headerGlobalSearchBtn`: Global Search trigger (`"Search SKUs, stores, POs..."`, `Ctrl K` badge) → opens `#commandPaletteModal`.
  - Right:
    - `#headerMallSwitcher`: `<select>` populated dynamically by `populateMallSwitcher()` (8 malls from Supabase `dashboard_kpis_v2` or hardcoded fallback list `MALL-001`–`MALL-008`) → calls `MallApp.switchMall(val)`.
    - `#headerDateChip`: Calendar icon + `#headerLiveDate` formatted by `formatShortDate(new Date())`.
    - `#headerRefreshDataBtn`: Calls `MallApp.simulateRefresh()` (600ms skeleton + `syncWithBackend()`).
    - `#headerNotificationBtn` + `#notificationBadge` + `#notificationDropdown`: Lists critical stock alerts (`stock < minBuffer * 0.5`), hardcoded rent overdue notice (`Zara Flagship`, `14500.00`) `[MOCK]`, and pending POs (`status === 'Pending'`), with `"Mark all as read"` button.
    - `#headerThemeToggleBtn`: Toggles Light/Dark mode (`MallApp.toggleTheme()`).
    - `#headerProfileBtn` + `#headerProfileDropdown`: Clicking avatar/name navigates to `/profile`; clicking `.header-chevron-icon` toggles dropdown menu with items: `My Profile` (`/profile`), `Inventory Settings` (`openSettingsModal()`), `Dark mode` switch (`toggleTheme()`), and `Log out` (`logout()`).
- **Row 2 — Page Header (`.header-row-page`):**
  - Left: Breadcrumbs (`#pageBreadcrumbs`: `MallMatrix › {category} › {current}`), `h1#pageMainTitle`, `p#pageMainSubtitle`.
  - Right (`#headerPageActions`):
    - `#headerUploadBtn` (`"Upload CSV"`) → `MallApp.openUploadModal()` (persistent across all app views).
    - `#headerExportBtnWrap` → rendered per-view by `renderHeaderActions()` (`frontend/main.js:5345-5433`):
      - `dashboard`, `inventory`, `reorder`, `sales`, `staff`, `tenants`: Export dropdown (`CSV`, `Excel (.xlsx)`, `PDF`, with filtered vs. all-rows scope toggle when filtered).
      - `profile`: `"Export my data"` button (`exportProfileData('json')`).
      - `export`, `copilot`: empty.
    - `#headerPrimaryActionWrap` → view-specific CTA button:
      - `dashboard`: `"Create New Order"` → `openProductModal()`
      - `inventory`: `"Add SKU Product"` → `openProductModal()`
      - `reorder`: `"Batch Reorder All Low Stock"` → `openBatchReorderModal()`
      - `staff`: `"Schedule Staff"` → toast `'Staff schedule dispatch active'` `[STUB]`
      - `tenants`: `"Onboard Tenant"` → `openOnboardTenantModal()`
      - `sales`, `export`, `copilot`, `profile`: empty.

#### C. Global Persistent Overlays & Floating Elements
- **Inline Error Banner (`#globalErrorContainer`, `frontend/index.html:791`):** Hidden by default; displayed by `MallApp.showErrorBanner(message)` (e.g., via Command Palette `"Simulate Telemetry Error"`) with `"Retry"` button (`retryDataLoad()`).
- **Floating AI Copilot Pill (`#floatingCopilotBtn`, `frontend/index.html:1881-1891`):** Fixed bottom-right button visible on all app views except `copilot`, `landing`, `login`, `not-found`, and hidden when overlays open (`copilot-overlay-hidden` class).
- **Toast Container (`#toastContainer`, `frontend/index.html:2537`):** Managed by `ToastProvider` (`frontend/src/utils/toast.js`) — top-right stacked notifications (`success`, `error`/`danger`, `warning`, `info`), 4-second auto-dismiss, close button, progress bar.
- **Shared Modals & Slide-Over Drawers (`frontend/index.html:1895-2534`):**
  - `#newProductModal` (Create New Order / Add SKU)
  - `#invRestockDrawer` + `#invDrawerBackdrop` (Restock side drawer)
  - `#batchReorderModal` (Batch Reorder confirmation)
  - `#poRejectModal` (Reject PO reason modal)
  - `#poDetailDrawer` + `#poDrawerBackdrop` (PO detail & fulfillment timeline drawer)
  - `#tenantDetailDrawer` + `#tenantDrawerBackdrop` (Tenant store detail drawer)
  - `#onboardTenantModal` (Onboard new retail tenant modal)
  - `#settingsModal` (Currency USD/INR, export totals toggle, static telemetry text)
  - `#csvUploadModal` (CSV/Excel upload to FastAPI `/api/v2/ingest/{dataset}`)
  - `#commandPaletteModal` (`Ctrl+K` / `Cmd+K` global search & quick actions)
  - `#deleteAccountModal` (Typed `"DELETE"` confirmation modal for profile danger zone)

### 2.3 Complete Route Map

Routing is resolved client-side in `MallApp.checkRoute()` (`frontend/main.js:745-803`) and `MallApp.navigateRoute()` (`lines 693-743`) via `window.history.pushState` (with hash fallback) and Vite/Vercel fallback to `index.html`. Standalone `landing.html` is also compiled as a separate Vite entry (`frontend/vite.config.js`).

| Route / URL Path | Access | Resolved View ID | Source File(s) |
| :--- | :--- | :--- | :--- |
| `/`, `/landing`, `/home` | Public | `landing` (`#view-landing`) | `frontend/index.html:44-223`, `frontend/main.js:512-624, 865-874` |
| `/landing.html` | Public | Standalone HTML page | `frontend/landing.html`, `frontend/landing.js`, `frontend/vite.config.js` |
| `/login`, `/signin` | Public (redirects to `/dashboard` if authenticated) | `login` (`#view-login`) | `frontend/index.html:228-381`, `frontend/main.js:6612-6831, 876-886`, `frontend/src/services/auth.js` |
| `/dashboard` | Protected | `dashboard` (`#view-dashboard`) | `frontend/index.html:796-1226`, `frontend/main.js:333-363, 1900-2002` |
| `/inventory` | Protected | `inventory` (`#view-inventory`) | `frontend/index.html:1231-1329`, `frontend/main.js:1034-1321, 1431-1688, 2004-2456` |
| `/reordering`, `/reorder` | Protected | `reorder` (`#view-reorder`) | `frontend/index.html:1334-1398`, `frontend/main.js:1690-1874, 2458-3123` |
| `/sales` | Protected | `sales` (`#view-sales`) | `frontend/index.html:1403-1501`, `frontend/main.js:3126-3492, 5106-5136` |
| `/staff` | Protected | `staff` (`#view-staff`) | `frontend/index.html:1506-1526`, `frontend/main.js:3494-3549` |
| `/tenants` | Protected | `tenants` (`#view-tenants`) | `frontend/index.html:1531-1623`, `frontend/main.js:3551-4906` |
| `/copilot` | Protected | `copilot` (`#view-copilot`) | `frontend/index.html:1628-1788`, `frontend/main.js:1323-1429` |
| `/export` | Protected | `export` (`#view-export`) | `frontend/index.html:1793-1873`, `frontend/main.js:5472-5800` |
| `/profile` & `/profile?tab={personal\|work\|contact\|security\|preferences\|activity}` | Protected | `profile` (`#view-profile`) | `frontend/index.html:1876-1878`, `frontend/main.js:6860-8782`, `frontend/src/services/profile.js` |
| Any unknown path | Public | `not-found` (`#view-not-found`) | `frontend/index.html:2543-2556`, `frontend/main.js:783, 888-897` |

---

## 3. Page-by-Page & Section-by-Section Breakdown

### 3.1 Landing Page (`/`, `/landing`, `/home`, and `/landing.html`)
- **Route & File Path:** `/`, `/landing`, `/home` → `#view-landing` in `frontend/index.html:44-223`, controlled by `MallApp.initLanding()` in `frontend/main.js:512-624`. Standalone page `frontend/landing.html:1-203` with `frontend/landing.js:1-171`, both styled by `frontend/landing.css:1-711`.
- **Layout & Visual Structure:** Full-viewport (`min-height: 100vh`) dark `#0b0914` hero container (`.lp-hero`) with a full-bleed background `<video>` (`z-index: 1`), transparent top overlay navbar (`.lp-navbar`), centered hero typography block (`.lp-hero-content`), hidden full-screen mobile overlay drawer (`#lpMobileMenu`), hidden demo modal (`#lpDemoModal`), and bottom-right floating AI Copilot pill.
- **Sections (in exact render order):**
  1. **Hero Background Video** (`frontend/index.html:48-53`, `frontend/landing.html:29-34`):
     - UI: Autoplay looping muted `<video class="lp-video-bg">` sourced from CloudFront MP4.
  2. **Overlay Navbar** (`frontend/index.html:56-104`, `frontend/landing.html:37-84`):
     - UI: Inline SVG 4-square logo + `"MallMatrix"` text; desktop `<ul class="lp-nav-links">` (`Home`, `Features` dropdown icon, `Dashboard`, `Contact us`); action buttons (`Sign In`, `Get Started`); mobile `#lpHamburgerBtn` (`<1024px`).
     - Interactions: In SPA `#view-landing`, `Dashboard`, `Sign In`, and `Get Started` call `MallApp.navigateRoute('/login', event)`. `[STUB]` `Features` (`#features`) and `Contact us` (`#contact`) have no corresponding sections in the HTML (`landing.js` scrolls `#features` to `.lp-hero-content`; `#view-landing` uses standard anchor links).
  3. **Mobile Full-Screen Overlay Menu (`#lpMobileMenu`)** (`frontend/index.html:107-147`, `frontend/landing.html:87-124`):
     - UI: Close button (`#lpCloseBtn`), mobile link list (`Home`, `Features`, `Dashboard`, `Contact us`), `Sign In` and `Get Started` buttons.
     - Interactions: Toggled by `#lpHamburgerBtn` / `#lpCloseBtn` / `Escape` key.
  4. **Centered Hero Content (`.lp-hero-content`)** (`frontend/index.html:150-161`, `frontend/landing.html:127-138`):
     - UI: Headline `h1.lp-headline` (`"Orchestrate your mall's inventory instantly and effortlessly"` with Instrument Serif italic `"and"`) and `.lp-subtext` paragraph.
  5. **Demo Booking Modal (`#lpDemoModal`)** (`frontend/index.html:165-209`, `frontend/landing.html:142-185`): `[MOCK]` `[STUB]`
     - UI: Modal form `#lpDemoForm` with Full Name (`#lpDemoName`), Work Email (`#lpDemoEmail`), Mall/Property Name (`#lpDemoMall`), `"Confirm Demo Request"` button, and `#lpDemoSuccess` confirmation block (`"Open Live Dashboard"` link to `/login`).
     - Interactions: Bound in `initLanding()` and `landing.js` to `#lpBookDemoBtn`, which does **not** exist in either `index.html` or `landing.html` (`[STUB]`). Submitting `#lpDemoForm` only hides the form and reveals `#lpDemoSuccess` locally without any API call (`[MOCK]`).
  6. **Floating AI Copilot CTA (`.lp-floating-copilot`)** (`frontend/index.html:212-222`, `frontend/landing.html:188-197`):
     - UI: Glowing bottom-right pill (`AI Copilot`).
     - Interactions: Links to `/login` (via `navigateRoute('/login', event)`) in `index.html`, and directly to `/copilot` in `landing.html`.

---

### 3.2 Login Page (`/login`, `/signin`)
- **Route & File Path:** `/login`, `/signin` → `#view-login` in `frontend/index.html:228-381`, controlled by `MallApp` methods in `frontend/main.js:6612-6831` and `frontend/src/services/auth.js:1-129`.
- **Layout & Visual Structure:** Full-page flex column (`display: flex`): top bar (`header.login-top-bar`) with brand left and navigation/theme actions right, followed by centered single-column login container (`main.login-main-container > .login-content-box`).
- **Sections (in exact render order):**
  1. **Login Top Bar (`.login-top-bar`)** (`frontend/index.html:230-269`):
     - UI: Logo link to `/` (`MallApp.navigateRoute('/', event)`), `"Back to home"` link to `/`, and `#loginThemeToggleBtn` (sun/moon icons calling `MallApp.toggleTheme()`).
  2. **Header Group (`.login-header-group`)** (`frontend/index.html:275-278`):
     - UI: `h1.login-title` (`"Welcome back to MallMatrix"`), subtitle `"Sign in to manage your stock, orders and tenants."`.
  3. **Login Card (`div.login-card`)** (`frontend/index.html:281-355`): `[MOCK]`
     - UI:
       - Hidden `#loginAlertError` error banner (`role="alert"`).
       - `#loginForm` with `#loginEmail` (email validation on input/blur), `#loginPassword` + `#loginPasswordToggleBtn`, `#loginRemember` checkbox, `"Forgot password?"` link (`MallApp.handleForgotPassword(event)`), and `#loginSubmitBtn` (`"Sign in"` + `#loginSubmitSpinner`, disabled until valid email & password ≥ 6 chars).
     - Interactions & Quirks:
       - Submitting calls `MallApp.submitLogin(e)` → `authLogin(email, password, remember)` in `auth.js`, which simulates a `400ms` delay and checks strictly against hardcoded `DEMO_CREDENTIALS` (`admin@mallmatrix.com` / `Admin@123`). On success, stores `mallmatrix_auth_session` in `localStorage` and redirects to `sessionStorage.mallmatrix_redirect_after_login` or `/dashboard`.
       - `"Forgot password?"` shows toast `'Password reset is coming soon'` (`[STUB]`).
       - *Code Quirk:* `#loginPasswordToggleBtn` calls `MallApp.togglePasswordVisibility()` with 0 arguments, which is overwritten later in the `MallApp` object literal by `togglePasswordVisibility(inputId, btn)` at `frontend/main.js:8617`, making the login password eye toggle a no-op.
  4. **Admin Notice & Dismissible Demo Hint (`#loginDemoHint`)** (`frontend/index.html:358-378`): `[MOCK]`
     - UI: `"Don't have access? Contact your administrator"`, plus a dismissible box showing `admin@mallmatrix.com / Admin@123`, `"Fill Demo"` button (`MallApp.fillDemoCredentials()`), and `×` close button (`document.getElementById('loginDemoHint').remove()`).

---

### 3.3 Dashboard (`/dashboard`)
- **Route & File Path:** `/dashboard` → `#view-dashboard` in `frontend/index.html:796-1226`, rendered/updated by `MallApp.renderMetrics()`, `MallApp.renderLiveOrchestratorCard()`, and `MallApp.runLiveOrchestratorAudit()` (`frontend/main.js:333-363, 1900-2002`).
- **Layout & Visual Structure:** Inside `#appLayout`: persistent sidebar left + header top. Page body stacks 3 vertical blocks: (1) full-width Orchestrator Summary card, (2) 2-column `.kpi-sales-layout-grid` (`1fr 1.6fr` desktop; `1fr` at `<=1200px`), and (3) 3-column `.agents-cards-grid` (`repeat(3, 1fr)` desktop; `2` cols `<=1200px`; `1` col `<=860px`).
- **Sections (in exact render order):**
  1. **Orchestrator Summary Banner (`.orchestrator-summary-card`)** (`frontend/index.html:798-846`, `frontend/main.js:333-363`):
     - UI: Status pill (`"AUTONOMOUS AGENT MESH ACTIVE"`), title `"ORCHESTRATOR SUMMARY"`, `.orch-description` paragraph (replaced dynamically by `renderLiveOrchestratorCard()` with a scrollable markdown box when `MallState.latestOrchestratorReport` exists), `"Run System Health Audit"` button (`MallApp.runLiveOrchestratorAudit()`), and 4-column `.orch-metrics-strip` (`System Synchronicity`, `Autonomous Sub-Agents`, `Stock Replenishment Triggers`, `Predicted Day Footfall`).
     - Interactions & Data Source:
       - `"Run System Health Audit"` calls `runOrchestratorAudit(undefined, MallState.activeMallId)` → `POST ${API_BASE}/api/orchestrator/run` (requires FastAPI backend `main.py`).
       - `latest_orchestrator_report` loads from Supabase `agent_reports` via `fetchMallBootstrap()`.
       - `[MOCK]`/`[PARTIAL]`: The 4 metric boxes in `.orch-metrics-strip` display hardcoded HTML values (`99.8%`, `5 Active`, `12 Auto-POs`, `38,420`), except `#orchEstimatedSpendingVal` which binds to `MallState.salesSummary.total_net_sales_inr` (fallback `₹20L+` / `$240K+`).
  2. **KPI Cards & Sales Trend Graph Section** (`frontend/index.html:849-1036`):
     - **Left Column (`.kpi-cards-column`, 3 stacked cards):**
       - *KPI Card 1 — Revenue:* `#kpiRevenueVal` (`MallState.kpiSummary.total_mtd_net_sales_inr`, fallback `getTotalGrossSales(MallState.tenants)`). Growth badge `+18.4%` and footer `"Aggregated across 48 tenant retail POS terminals"` are static HTML `[MOCK]`.
       - *KPI Card 2 — Stock-out:* `#kpiCriticalStockVal` (`MallState.inventorySummary.critical_stock_skus_count ?? getCriticalStockCount(MallState.products)`) and `#kpiLowBufferVal` (`MallState.inventorySummary.low_safety_buffer_skus_count ?? getLowStockCount(MallState.products)`). `"Action Needed"` badge and footer note are static HTML `[MOCK]`.
       - *KPI Card 3 — Rent Overdue:* `#kpiRentOverdueVal` (`MallState.kpiSummary.total_ar_overdue_inr`, fallback `14500.00`). `"2 Stores"` badge, `"Notice Sent"` pill, and footer note are static HTML `[MOCK]`.
     - **Right Column — Sales Trend Graph (`.sales-trend-card`):** `[MOCK]`
       - UI: Title `"Sales Trend graph"`, `#trendMainAmount`, static `+53.57%` badge (`Today vs 7-day baseline`), filter pills (`Hourly`, `7 Days`, `30 Days`), static inline `<svg viewBox="0 0 540 180">` wave chart with `10:00`–`22:00` ticks and `#trendTooltipAmount` (`18:00 Peak Rush`), and footer stats (`1,420 Tx`, `#trendAvgBasketVal`, `High Inflow`).
       - Interactions & Data Source: Filter pills (`Hourly`, `7 Days`, `30 Days`) have no event listeners (`[STUB]`). Values `30000` and `84.20` are hardcoded in `renderMetrics()` (`frontend/main.js:1971-1985`) and only change currency formatting (`$` vs `₹`).
  3. **Agents Cards Section (`.agents-cards-grid`, 5 clickable cards)** (`frontend/index.html:1039-1224`): `[PARTIAL]`
     - UI: 5 module cards (`Inventory`, `Sales`, `Tenants`, `Staff`, `Reorder`), each with icon, title, tagline, `"Active"` badge, 3 metric pairs, and footer CTA link.
     - Interactions & Data Source: Clicking any card triggers `MallApp.switchView('inventory' | 'sales' | 'tenants' | 'staff' | 'reorder')`. Metric numbers are hardcoded HTML placeholders (`18,450`, `94.2%`, `14`, `342/hr`, `99.8%`, `48`, `100%`, `Zara / Apple`, `24`, `6`, `8 POs`, `3 POs`, `1.4d`) except `#salesAgentGrossVal` in the Sales card which binds to `MallState.salesSummary.total_gross_sales_inr` (`frontend/main.js:1952-1959`).

---

### 3.4 Inventory Page (`/inventory`)
- **Route & File Path:** `/inventory` → `#view-inventory` in `frontend/index.html:1231-1329`, rendered by `MallApp.renderInventoryTable()` and controlled by `MallApp` inventory/drawer/modal methods (`frontend/main.js:1034-1321, 1431-1688, 2004-2456`).
- **Layout & Visual Structure:** Single-column main view containing an initially hidden top bulk-action bar (`#invBulkBar`), followed by a `.dash-card` wrapping a horizontal filter toolbar (`.inv-filter-bar`), responsive 9-column table (`table.inv-table`), and bottom pagination bar (`#invPaginationBar`). Triggers `#newProductModal` (header primary CTA `"Add SKU Product"`) and `#invRestockDrawer` (row action button).
- **Sections (in exact render order):**
  1. **Bulk Selection Action Bar (`#invBulkBar`)** (`frontend/index.html:1233-1254`, `frontend/main.js:2422-2456`):
     - UI: Selected row count badge (`#invBulkBadge`), `"rows selected"` label, `"Restock selected (N)"` button (`#invBulkRestockBtn`), and `"Clear selection"` button.
     - Interactions: Selecting ≥1 row checkboxes reveals the bar; clicking `"Restock selected"` adds `Math.max(20, p.minBuffer * 2)` units to each selected product's in-memory `stock` and re-renders (`[MOCK]` client-only stock update; does not call `saveProducts()` or Supabase).
  2. **Inventory Filter Toolbar (`.inv-filter-bar`)** (`frontend/index.html:1257-1279`, `frontend/main.js:235-247, 1034-1055`):
     - UI: `#inventorySearchInput` (searches `name`, `sku`, `tenant`, `category`), `#invCategoryFilter` (dynamically populated from unique `MallState.products` categories), and `#invLowStockToggle` (`"Low stock only"` switch filtering `p.stock <= p.minBuffer`).
  3. **Inventory Table (`table.inv-table`, `#inventoryTableBody`)** (`frontend/index.html:1281-1310`, `frontend/main.js:2004-2284`):
     - UI Columns: Checkbox (`#invSelectAll`), `Product Details` (sortable `name`, category icon, name, tenant & unit), `SKU Code` (with optional `batchLot` badge), `Tenant Store`, `Category` pill, `Stock Qty` (sortable `stock`, numeric count + status pill computed by `getProductStatus()`: `Negative Stock`, `Expired`, `Expiring Soon`, `Out of Stock`, `Critical`, `Low Buffer`, `Healthy`), `Min Buffer (units)` (sortable `minBuffer`), `Unit Price` (sortable `price`), and `Action` button (`"Restock"` when `stock <= minBuffer`, else `"+ Add Stock"`).
     - Interactions: Column sorting toggles `asc`/`desc`; clicking row action opens `#invRestockDrawer`. Displays 6 skeleton rows while `MallState.isLoading` is true, or an empty state with `"Clear filters"` when no rows match.
     - Data Source: `MallState.products` populated from Supabase `inventory_v2` via `fetchMallBootstrap()` (falling back to `localStorage` `mallmatrix_products` or `initialProducts` in `mallData.js`).
  4. **Pagination Bar (`#invPaginationBar`)** (`frontend/index.html:1313-1327`, `frontend/main.js:2286-2356`):
     - UI: `#invRowsPerPage` (`5`, `10`, `25`, `50`), `#invPageInfo`, `#invPageBtns` (Prev/Next + windowed page buttons with `…`).
  5. **Triggered Overlays (from Inventory / Header):**
     - **Create New Order / Add Product Modal (`#newProductModal`)** (`frontend/index.html:1896-1965`, `frontend/main.js:1113-1321`): `[MOCK]` Validates 7 fields (`prodName`, `prodSKU` with uniqueness check, `prodTenant`, `prodCategory`, `prodQty > 0`, `prodMinBuffer > 0`, `prodPrice > 0`). On submit, prepends to `MallState.products` and saves to `localStorage` (`mallmatrix_products`) only. *(Note: `#prodTenant` dropdown options in `index.html` are 6 hardcoded store names.)*
     - **Restock Side Drawer (`#invRestockDrawer`)** (`frontend/index.html:1968-2113`, `frontend/main.js:1431-1688`): `[MOCK]` Shows product summary card, auto-calculates suggested qty `Math.max(1, (minBuffer * 3) - stock)`, provides `-/+` stepper buttons (`#invDrawerQty`), vendor `<select>` (`#invDrawerVendor` with `data-lead` attributes), live cost card (`#invDrawerCostVal`), and `"Create PO"` button (`createPOFromDrawer()`), which creates a new `Pending` PO in `MallState.purchaseOrders` and saves to `localStorage` (`mallmatrix_purchase_orders`).

---

### 3.5 Reordering System Page (`/reordering`, `/reorder`)
- **Route & File Path:** `/reordering`, `/reorder` → `#view-reorder` in `frontend/index.html:1334-1398`, rendered/controlled by `MallApp` PO methods (`frontend/main.js:1690-1874, 2458-3123`).
- **Layout & Visual Structure:** Top 4-card metrics strip (`.reorder-metrics-strip`, `repeat(4, 1fr)` desktop; `2` cols `<=1024px`; `1` col `<=640px`), followed by a `.dash-card` containing a search/status filter bar and a 7-column Purchase Orders table. Triggers `#batchReorderModal` (from header `"Batch Reorder All Low Stock"` button), `#poDetailDrawer` (on row click), and `#poRejectModal` (on Reject click).
- **Sections (in exact render order):**
  1. **Reorder Metrics Strip (`.reorder-metrics-strip`)** (`frontend/index.html:1336-1357`, `frontend/main.js:2529-2548`):
     - UI: 4 stat cards: `Pending Approval Queue` (`#reorderPendingCount`), `Pending PO Valuation` (`#reorderPendingVal`), `Delivered This Cycle` (`#reorderDeliveredCount`), and `On-Time Logistics Rate` (`98.8%` / `Avg lead time: 2.4 days` — static HTML `[MOCK]`).
  2. **Reorder Filter Toolbar & Table Card** (`frontend/index.html:1359-1397`, `frontend/main.js:2476-2666`):
     - UI Controls: `#reorderSearchInput` (filters by `id`, `supplier`, `items`, `tenant`, `reason`, `status`), `#reorderStatusFilter` (`all`, `Pending`, `Approved`, `Shipped`, `Delivered`, `Rejected`), `#reorderTotalBadge`.
     - Table Columns (`table.reorder-table`, `#purchaseOrdersTableBody`): `PO Identifier`, `Vendor / Supplier`, `Requisition Items & Reason`, `Target Tenant`, `PO Total`, `Status` badge (`getPOStatusBadge()`), `Action`.
     - Interactions:
       - Clicking a row opens `#poDetailDrawer`.
       - Row Action Buttons by status: `Pending` → `Approve` / `Reject`; `Approved` → `Ship`; `Shipped` → `Deliver`; `Delivered`/`Rejected` → `Archive` (removes from `MallState.purchaseOrders`).
       - `[MOCK]` All status changes (`approvePO`, `shipPO`, `deliverPO`, `archivePO`, `confirmRejectPO`) persist only to `localStorage` (`mallmatrix_purchase_orders`), not Supabase.
     - Data Source: `MallState.purchaseOrders` loaded from Supabase `reordering_v2` via `fetchMallBootstrap()` (mapping `po_status` via `PO_STATUS_MAP` in `api.js` and `main.py`), falling back to `localStorage` or `initialPurchaseOrders` in `mallData.js`.
  3. **Triggered Overlays:**
     - **PO Detail Slide-Over Drawer (`#poDetailDrawer`)** (`frontend/index.html:2319-2347`, `frontend/main.js:2847-3123`): Displays automated replenishment trigger callout, rejection audit callout (if `Rejected`), 4-step fulfillment stepper (`Created` → `Approved` → `Shipped` → `Delivered`), vendor & SLA metadata grid, line items table, `"Download PO (PDF)"` (`exportSinglePOToPDF` via `jsPDF`), and context-sensitive workflow action buttons.
     - **Reject PO Modal (`#poRejectModal`)** (`frontend/index.html:2146-2184`, `frontend/main.js:2744-2844`): Displays PO summary (`#rejectModalSummary`) and mandatory `#rejectModalComment` textarea; confirms rejection into `MallState.purchaseOrders` + `localStorage`.
     - **Batch Reorder Confirmation Modal (`#batchReorderModal`)** (`frontend/index.html:2116-2143`, `frontend/main.js:1691-1874`): `[MOCK]` Scans `MallState.products` for `stock <= minBuffer`, computes `(minBuffer * 3) - stock` quantities and estimated cost table; on confirm (`confirmBatchReorder()`), increments in-memory product `stock` and creates `Pending` POs in `localStorage`.

---

### 3.6 Manage Sales Page (`/sales`)
- **Route & File Path:** `/sales` → `#view-sales` in `frontend/index.html:1403-1501`, rendered by `MallApp.renderRevenueBarChart()`, `MallApp.renderSalesLeaderboard()`, and `MallApp.setSalesDateRange()` (`frontend/main.js:3126-3492, 5106-5136`).
- **Layout & Visual Structure:** Right-aligned date range toolbar at top, followed by full-width `.sales-chart-card` (SVG bar chart), followed by full-width `.dash-card` containing the 8-column sortable store leaderboard table. Header shows Export dropdown only (no primary CTA).
- **Sections (in exact render order):**
  1. **Date Range Toolbar (`.sales-date-toolbar`)** (`frontend/index.html:1405-1426`, `frontend/main.js:3126-3180`): `[MOCK]`
     - UI: `#salesDateRangeGroup` buttons (`Today`, `7 Days`, `30 Days`, `Custom`) and hidden `#salesCustomDateBox` (`#salesDateStart`, `#salesDateEnd`, `Apply`).
     - Interactions: Sets `_salesDateMultiplier` (`1.0`, `6.8`, `28.5`, or `diffDays * 0.95` for custom) and re-renders both the chart and table. Does **not** re-query `sales_daily_v2` by date.
  2. **Revenue by Store Bar Chart (`.sales-chart-card`)** (`frontend/index.html:1429-1452`, `frontend/main.js:3224-3348`):
     - UI: Title `"Revenue by Store (Top 6 Stores)"`, range subtitle `#salesChartRangeLabel`, legend `#salesChartLegendText`, total badge `#salesChartTotalRevenue`, and `#salesBarChartContainer` rendering an inline SVG (`viewBox="0 0 800 230"`) of the top 6 stores sorted descending by `salesAmount`, with `#salesBarTooltip` on mouseover.
  3. **Sales Leaderboard Table (`table.sales-analytics-table`, `#salesLeaderboardBody`)** (`frontend/index.html:1455-1500`, `frontend/main.js:3350-3492`):
     - UI: Header `"Top 6 Stores Performance"` *(note: table actually renders all rows in `MallState.tenants`, not sliced to 6)*, 8 sortable columns (`Rank`, `Tenant Store`, `Mall Location`, `Units Sold`, `Today's Gross Sales` / period label `#salesHeaderPeriodTitle`, `7-Day Trend` with `generateSparklineSvg()` + `%` delta, `Turnover Rate` progress bar `Optimal`/`Moderate`/`Low`, and `POS Status` dot + `lastSync`).
     - Data Source: `MallState.tenants` from Supabase `dashboard_kpis_v2` (falling back to `initialStores` in `mallData.js`), scaled by `_salesDateMultiplier`. Note: when loaded from Supabase, `sparkline` (`[24, 28, 30, 27, 33, 35, 38]`), `posStatus` (`'online'`), and `lastSync` (`'Live (Supabase v2)'`) are synthesized defaults in `api.js` / `main.py` (`[MOCK]`/`[PARTIAL]`).

---

### 3.7 Staff Management Page (`/staff`)
- **Route & File Path:** `/staff` → `#view-staff` in `frontend/index.html:1506-1526`, rendered by `MallApp.renderStaffTable()` (`frontend/main.js:3494-3549`).
- **Layout & Visual Structure:** Single `.dash-card` wrapping a responsive 6-column table. Header shows Export dropdown and `"Schedule Staff"` primary button.
- **Sections (in exact render order):**
  1. **Staff Duty Roster Table (`#staffTableBody`)** (`frontend/index.html:1507-1525`, `frontend/main.js:3494-3549`): `[MOCK]`
     - UI Columns: `Staff Name & ID`, `Role`, `Assigned Mall Zone`, `Shift Status` (`pill-delivered`), `Active Audits`, `Contact` (`mailto:` link).
     - Interactions & Data Source: Powered strictly by hardcoded `initialStaff` (4 records: `STF-081`–`STF-084` in `frontend/src/data/mallData.js:2025-2062`); no Supabase table exists for staff. Header button `"Schedule Staff"` is a `[STUB]` that only displays toast `'Staff schedule dispatch active'`.

---

### 3.8 Tenant Stores Page (`/tenants`)
- **Route & File Path:** `/tenants` → `#view-tenants` in `frontend/index.html:1531-1623`, controlled by `MallApp` tenant directory methods (`frontend/main.js:3551-4906`).
- **Layout & Visual Structure:** Bottom-padded view (`padding-bottom: 96px`) stacking: (1) 4-column summary KPI strip (`#tenantSummaryStrip`), (2) search/filter/sort/view-toggle toolbar (`#tenantToolbar`), (3) Grid (`#tenantCardsGrid`, responsive `auto-fill minmax(330px, 1fr)` / `3` cols) OR List table (`#tenantListContainer`), and (4) pagination bar (`#tenantPaginationBar`). Triggers `#tenantDetailDrawer` and `#onboardTenantModal`.
- **Sections (in exact render order):**
  1. **Tenant Summary Strip (`#tenantSummaryStrip`)** (`frontend/index.html:1533-1535`, `frontend/main.js:3635-3686`):
     - UI: 4 stat cards computed from `MallState.tenants`: `Total Stores`, `POS Online`, `POS Offline`, and `Leases Expiring (90d)` (using `isLeaseExpiringSoon()` with simulated reference date `Nov 10, 2026`).
  2. **Tenant Toolbar (`#tenantToolbar`)** (`frontend/index.html:1538-1607`, `frontend/main.js:249-273, 3575-3633`):
     - UI: `#tenantSearchInput`, `#tenantFloorFilter` (dynamically populated), `#tenantCategoryFilter` (dynamically populated), `#tenantStatusFilter` (`all`, `Active`, `Offline`, `Lease Expiring`), `#tenantSortFilter` (`name-asc`, `sales-desc`, `stock-desc`, `lease-asc`), `#tenantShowingCount`, `#tenantClearFiltersBtn`, and Grid/List toggle (`#tenantViewGridBtn`, `#tenantViewListBtn`, persisted in `localStorage` `mallmatrix_tenant_view`).
  3. **Directory Main Container (`#tenantMainContainer`)** (`frontend/index.html:1610-1617`, `frontend/main.js:3820-4172`):
     - **Grid View (`#tenantCardsGrid`):** Store cards with initials pill, store name/unit, status badge (`Active`/`Offline`/`Lease Expiring`), 3-dot quick-action dropdown (`View details`, `Call manager`, `Email manager`, `Export report (CSV)`, `Export report (PDF)`), offline warning strip (if offline), active SKUs, Sales Today + mini sparkline SVG, Stock health progress bar, POS heartbeat footer & lease end date.
     - **List View (`#tenantListContainer`):** 9-column sortable `table.tenant-table` with the same quick-action menu.
     - Data Source: `MallState.tenants` from Supabase `dashboard_kpis_v2` (fallback `initialStores`). When sourced from Supabase, missing fields (`manager`, `phone`, `email`, `leaseStart`, `leaseEnd`, `sparkline`) are synthesized placeholders (`[PARTIAL]`).
  4. **Pagination Bar (`#tenantPaginationBar`)** (`frontend/index.html:1620-1622`, `frontend/main.js:4197-4266`):
     - UI: Store count indicator, page size selector (`12`, `24`, `48`; defaults to `12` in grid / `15` in list), `Previous`, page number buttons, `Next`.
  5. **Triggered Overlays:**
     - **Tenant Detail Slide-Over Drawer (`#tenantDetailDrawer`)** (`frontend/index.html:2350-2378`, `frontend/main.js:4350-4608`): 5 sections: (1) Store Management & Contact (`tel:` / `mailto:` links), (2) Lease Agreement & Billing (`rentStatus`, `monthlyRent`), (3) POS Hardware & Telemetry Health, (4) Today's Sales Performance + 7-day mini bar chart (`Mon`–`Sun`), (5) Priority Low-Stock Alerts (Top 5 matching SKUs from `MallState.products` with `"Filter in Inventory"` button). Footer has `"Download Report"` (PDF) and `"Close"`.
     - **Onboard New Tenant Modal (`#onboardTenantModal`)** (`frontend/index.html:2381-2479`, `frontend/main.js:4659-4906`): `[MOCK]` 10-field validated form (store name uniqueness check, category, floor, unit, manager, phone, email, lease start/end dates, monthly rent `>= 100`). Appends `newTenant` to `MallState.tenants` in memory only (no `localStorage` or Supabase persistence).

---

### 3.9 AI Copilot Page (`/copilot`)
- **Route & File Path:** `/copilot` → `#view-copilot` in `frontend/index.html:1628-1788`, controlled by `MallApp` Copilot methods (`frontend/main.js:276-331, 1323-1429`) and `askCopilot()` (`frontend/src/services/api.js:241-258`).
- **Layout & Visual Structure:** Centered M365 Copilot-inspired layout (`.copilot-m365-wrapper`): hero emblem & greeting on top, auto-growing prompt composer card in middle, 3-column prompt suggestion grid (`.copilot-prompt-cards-grid`), dynamic conversation message thread (`#copilotChatMessages`), and hidden `"New Topic"` reset footer (`#copilotThreadFooter`). Header omits Export and primary CTA buttons.
- **Sections (in exact render order):**
  1. **Copilot Hero (`.copilot-m365-hero`)** (`frontend/index.html:1631-1669`):
     - UI: Multi-color SVG ribbon emblem, `h1.copilot-m365-title` (`"MallMatrix AI"`), subtitle `"How can I help you today?"`.
  2. **Prompt Composer (`#copilotChatForm`)** (`frontend/index.html:1672-1722`):
     - UI: Auto-resizing `<textarea id="copilotInput">` (submits on `Enter` without `Shift`), toolbar buttons (`#copilotAddBtn`, `#copilotImgBtn`, `#copilotMicBtn`), and `#copilotSendBtn` submit button.
     - Interactions:
       - Submitting calls `MallApp.handleCopilotQuery(text)` → `askCopilot(userText, MallState.activeMallId || 'MALL-001')` → `POST https://vxskwkgznjzxtgszxpms.supabase.co/functions/v1/ai-copilot`. Renders response markdown (tables, headings, bold/italic, code, bullets) via `renderMarkdownToHTML()` and tags author header as `MallMatrix AI (Langflow)` or `MallMatrix AI (Groq Live)`.
       - `[STUB]` Toolbar buttons: `#copilotImgBtn` and `#copilotMicBtn` only trigger informational toasts. `#copilotAddBtn` has `onclick="MallApp.runLiveOrchestratorAudit('Select local file, inventory catalog, or tenant CSV to attach', 'info')"` (triggers the FastAPI orchestrator endpoint with the placeholder string as prompt and `'info'` as `mall_id`).
  3. **3 Suggestion Prompt Cards (`#copilotCardsGrid`)** (`frontend/index.html:1725-1770`):
     - UI: 3 clickable `.copilot-action-card` items calling `MallApp.askCopilotDirect(...)` for:
       1. Negative stock errors & blocked POs
       2. POs pending finance approval or on supplier credit hold
       3. Total 62-day net collected sales & negative net sales days
  4. **Conversation Thread (`#copilotChatMessages`) & Reset Footer (`#copilotThreadFooter`)** (`frontend/index.html:1773-1786`):
     - UI: Dynamically appended `.user-msg` and `.ai-msg` bubbles; `"New Topic"` button calls `resetCopilotChat()` to clear DOM thread. *(Chat history is stored in DOM only during session, not persisted to `localStorage` or DB.)*

---

### 3.10 Export Center Page (`/export`)
- **Route & File Path:** `/export` → `#view-export` in `frontend/index.html:1793-1873`, controlled by `MallApp.renderExportCenter()` (`frontend/main.js:5472-5800`) and `frontend/src/utils/exportData.js`.
- **Layout & Visual Structure:** `.export-center-wrapper` stacking: (1) top right-aligned hero actions banner, (2) toolbar card for date range & totals toggle, (3) responsive 5-card dataset grid (`#exportDatasetsGrid`), and (4) Export History card (`#exportHistoryContainer`). Header omits Export and primary CTA buttons.
- **Sections (in exact render order):**
  1. **Top Hero Actions Banner (`.export-hero-banner`)** (`frontend/index.html:1796-1818`):
     - UI: `"Full Report (PDF)"` (`exportFullReportPDF()` → generates 3-page landscape PDF via `exportFullReportToPDF` in `exportData.js`) and `"Export Everything (Excel)"` (`exportEverythingExcel()` → generates 5-sheet `.xlsx` workbook via `exportToExcel`).
  2. **Export Toolbar Card (`.export-toolbar-card`)** (`frontend/index.html:1821-1850`):
     - UI: `#exportCenterDateGroup` (`Today`, `7 Days`, `30 Days`, `Custom`), custom date inputs (`#exportDateStart`, `#exportDateEnd`, `Apply`), and `#exportIncludeTotalsSwitch` (`"Include summary row (totals)"`, saved via `setExportTotalsSetting()`).
     - Note: Date range multiplier (`_exportDateMultiplier`) applies only to the `sales` dataset export.
  3. **Datasets Grid (`#exportDatasetsGrid`, 5 cards)** (`frontend/index.html:1853-1855`, `frontend/main.js:5482-5563`):
     - UI: Cards for `Inventory Catalog`, `Purchase Orders`, `Sales & POS Analytics`, `Staff Directory`, and `Tenant Stores Directory`, each displaying live record count, last-exported timestamp (`getLastExported()`), and `CSV`, `Excel`, `PDF` download buttons (`MallApp.exportDataset(key, format)`).
  4. **Export History Box (`.export-history-box`)** (`frontend/index.html:1858-1871`, `frontend/main.js:5565-5625`):
     - UI: `"Clear history"` button (`handleClearExportHistory()`) and `#exportHistoryContainer` table (`File Name`, `Dataset / Scope`, `Format` badge, `Record Count`, `Generated Timestamp`) backed by `localStorage` (`mallmatrix_export_history`, capped at last 10 exports).

---

### 3.11 My Profile Page (`/profile` & `/profile?tab=...`)
- **Route & File Path:** `/profile` → `#view-profile` in `frontend/index.html:1876-1878`, dynamically rendered by `MallApp.renderProfileView()` (`frontend/main.js:6860-8782`) using `frontend/src/services/profile.js:1-211`.
- **Layout & Visual Structure:** `.profile-page-container > .profile-grid-layout` (`320px minmax(0, 1fr)` on desktop; `1fr` at `<=1024px`). Left column is a persistent Profile Summary `<aside>`; right column has a 6-tab `<nav role="tablist">` and active tab panel. Header shows `"Export my data"` JSON download button.
- **Sections (in exact render order):**
  1. **Left Column — Profile Summary Card (`getProfileSummaryCardHTML`)** (`frontend/main.js:6975-7057`):
     - UI: Avatar photo or initials (`AR`), `"Change photo"` (triggers hidden `#profileAvatarFileInput`, max 2MB JPG/PNG stored as base64 Data URL in `localStorage` `mallmatrix_user_avatar`) and `"Remove"` button, full name, role, `"Active"` status chip, 5 quick facts (`Employee ID`, `Department`, `Location`, `Member since`, `Last login`), and 3 stats (`Orders handled`, `POs approved`, `Reports exported`).
  2. **Right Column — Tab Navigation (`role="tablist"`)** (`frontend/main.js:6904-6963`):
     - Tabs (`setProfileTab(tabName)` updates URL query param `/profile?tab=...` with unsaved-changes confirmation guard):
       - **Tab 1: `personal` (`Personal info`)** (`lines 7062-7477`):
         - 4-card stat strip (`Orders Handled`, `POs Approved`, `Reports Exported`, `Last Login` `[MOCK]` defaults from `DEFAULT_PROFILE`).
         - Left column (`2fr`): 4 inline-editable cards (`Basic details` with validation, `Contact details` with email/phone validation, `Address`, `About me` with 200-char counter) saved to `localStorage` `mallmatrix_user_profile`.
         - Right column (`1fr`): `Profile completion` progress bar + task checklist, `Assigned zones` chips, `Recent activity` (last 5 from `DEFAULT_PROFILE.activities`), and `Quick actions` (`Change password`, `Export my data`, `System preferences`).
       - **Tab 2: `work` (`Work details`)** (`lines 7479-7624`):
         - Paired cards: Editable `Role & Organizational Details` (`role`, `department`, `reportingManager`, `shiftTiming`), read-only `Enterprise Governance` (`Employee ID`, `Joining Date`, `Employment Type`, `Access Level`), `Assigned Mall Zones & Retail Coverage` chips, and `System Permissions Checklist` (`6` modules `[MOCK]` read-only).
       - **Tab 3: `contact` (`Contact & emergency`)** (`lines 7626-7782`):
         - Paired editable cards (`Work Communication`, `Emergency Contact` with field validation) and static `Emergency Escalation Protocol & SLA` 3-tier cards.
       - **Tab 4: `security` (`Security`)** (`lines 7784-8015`): `[MOCK]`
         - `Change Password` form (`profCurrentPwd`, `profNewPwd` with 5-rule strength meter, `profConfirmPwd` match check — `handlePasswordChange()` resets form and toasts success without modifying `DEMO_CREDENTIALS`).
         - `Two-Factor Authentication` toggle (`toggleTwoFactorAuth()` flips `twoFactorEnabled` in `localStorage` only).
         - `Active Authorized Sessions` list (`terminateSession` / `terminateAllOtherSessions` filters hardcoded default array in `localStorage`).
         - `Recent Login History` table (10 hardcoded rows in `DEFAULT_PROFILE.loginHistory`).
         - `Danger Zone: Delete Account` card → opens `#deleteAccountModal` (typing `"DELETE"` and confirming only displays toast `'Contact your administrator to delete the account'`).
       - **Tab 5: `preferences` (`Preferences`)** (`lines 8017-8218`):
         - Editable `Regional & Locale Formatting` (`language`, `currency` synced to `MallApp.setCurrency()`, `timezone`, `dateFormat`), `Interface & Appearance` (`theme` synced to `MallApp.setTheme()`, `defaultLanding`), and `Notification Channels & Subscriptions` checkboxes (persisted in `localStorage` profile object).
       - **Tab 6: `activity` (`Activity`)** (`lines 8220-8296`): `[MOCK]`
         - Filterable (`All Activities`, `Procurement`, `Inventory`, `Compliance`, `Operations`, `Security`) timeline from `DEFAULT_PROFILE.activities` with `"Load more activities"` pagination (`+5` per click).

---

### 3.12 404 Not Found Page (`#view-not-found`)
- **Route & File Path:** Any unrecognized pathname/hash → `#view-not-found` in `frontend/index.html:2543-2556`, routed by `MallApp.checkRoute()` (`frontend/main.js:783, 888-897`).
- **Layout & Visual Structure:** Centered flex card (`.not-found-card`) displaying `"404"`, heading `"Page not found"`, description `"The page you are looking for doesn't exist or has been moved."`, and `"Go to dashboard"` button (`MallApp.navigateRoute('/dashboard', event)`).

---

## 4. Backend, APIs & Data Models

### 4.1 Supabase Edge Functions (`supabase/functions/`)

| Function Slug | URL & File Path | Method | Auth / JWT | Inputs | Behavior & External Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ai-copilot` | `POST https://vxskwkgznjzxtgszxpms.supabase.co/functions/v1/ai-copilot` (`supabase/functions/ai-copilot/index.ts`) | `OPTIONS`, `POST` | `verify_jwt: false` (accepts `apikey` / `Authorization` header with `VITE_SUPABASE_ANON_KEY`) | `{ prompt: string, mall_id?: string, session_id?: string }` | 1. Reads `LANGFLOW_URL`, `LANGFLOW_API_KEY`, `ORCHESTRATOR_FLOW_ID` via `Deno.env.get()`.<br>2. `POST` (45s `AbortController` timeout) to `${LANGFLOW_URL}/api/v1/run/${ORCHESTRATOR_FLOW_ID}` with `x-api-key` and `{ input_value: "[mall_id=${mall_id}] ${prompt}", input_type: "chat", output_type: "chat", session_id: "${mall_id}_copilot" }`.<br>3. Extracts `outputs[0].outputs[0].results.message.text` and returns `{ status: "completed", mall_id, source: "langflow", answer, answer_markdown, summary_markdown }`.<br>4. On error/timeout/empty text, logs error via `console.error`, queries Supabase REST (`inventory_v2`, `reordering_v2`, `sales_daily_v2`, `dashboard_kpis_v2`) via `fetchLiveTelemetry()`, and calls Groq `llama-3.3-70b-versatile` (`https://api.groq.com/openai/v1/chat/completions`, 30s timeout) returning `source: "groq"` (or HTTP `502` JSON with `langflow_error`/`groq_error` if missing/failed; never returns a hardcoded briefing). |

### 4.2 FastAPI Backend Endpoints (`main.py`)
Configured with `CORSMiddleware` (`allow_origins=["*"]`) and Supabase service client (`SUPABASE_URL`, `SUPABASE_SERVICE_KEY`).

#### v2 Multi-Tenant & AI Endpoints
| Method & Path | Inputs | Behavior |
| :--- | :--- | :--- |
| `GET /` | None | Health check returning `{"status": "MallMatrix API v2 Multi-Tenant is running!"}` |
| `POST /api/v2/ingest/{dataset}` | Path `dataset` (`sales`\|`inventory`\|`reordering`\|`dashboard_kpis`), multipart `file` (`.csv`/`.xlsx`/`.xls`), query `mall_id` | Parses CSV/Excel with Pandas, sets `mall_id` (except `dashboard_kpis`), formats datetimes to `YYYY-MM-DD`, batch upserts (250 rows/batch) into `sales_daily_v2`, `inventory_v2`, `reordering_v2`, or `dashboard_kpis_v2`. |
| `GET /api/v2/data-quality` | Query `mall_id` (default `"MALL-001"`) | Scans `sales_daily_v2`, `inventory_v2`, `reordering_v2` and returns 13 data quality metric counts + severity-tagged issue objects with sample IDs. |
| `POST /api/v2/data-cleaning` | Query `mall_id` (default `"MALL-001"`) | `[MOCK]`/`[STUB]` Returns static audit-preservation status JSON (`audit_items_preserved` returns `13` / `10` if `mall_id == "MALL-001"` else `0`); performs no database writes. |
| `GET /api/v2/inventory/summary` | Query `mall_id` (`"MALL-001"`), `store_id` (`"ALL"`) | Aggregates `inventory_v2`: row count, unique SKUs, store count, total stock value (INR), `status_counts`, anomaly counts, `multi_batch_duplicate_sku_count`, and `top_critical_items` (top 20 sorted by severity). |
| `GET /api/v2/reorder/suggestions` | Query `mall_id` (`"MALL-001"`), `store_id` (`"ALL"`) | Left-joins `reordering_v2` with aggregated `inventory_v2`; returns pipeline counts (`delayed_pos_count`, `supplier_credit_hold_count`, `pending_finance_approval_count`, `auto_blocked_count`, `price_variance_count`) and top 10 slices (`pending_finance_orders`, `credit_hold_orders`, `auto_blocked_orders`, `top_critical_orders`). |
| `GET /api/v2/sales/summary` | Query `mall_id` (`"MALL-001"`), `store_id` (`"ALL"`) | Aggregates `sales_daily_v2`: date range, row count, net collected / gross / returns INR totals, missing submissions, reconciliation gaps, negative net sales days list, and per-store breakdown sorted by net collections. |
| `GET /api/v2/kpis` | Query `mall_id` (`"MALL-001"`), `snapshot_date` (`"2026-11-20"`) | Queries `dashboard_kpis_v2`; builds `available_malls` list, mall KPI sums (`total_mtd_net_sales_inr`, `total_ar_overdue_inr`, `total_billed_rent_cam_inr`), risk/vacancy counts, and top 15 risky tenants. |
| `GET /api/frontend/bootstrap` | Query `mall_id` (`"MALL-001"`), `snapshot_date` (`"2026-11-20"`) | Aggregates `inventory_v2`, `reordering_v2`, `sales_daily_v2`, `dashboard_kpis_v2`, and latest row from `agent_reports` into the exact JSON structure consumed by `MallState` (`products`, `tenants`, `purchaseOrders`, summaries, `available_malls`, `latest_orchestrator_report`). |
| `POST /api/copilot/chat` | Body `{ prompt, mall_id = "MALL-001", session_id }` | Builds compact telemetry via `build_compact_ai_context(mall_id)`; tries Langflow `/api/v1/run/{ORCHESTRATOR_FLOW_ID}` (60s timeout, filtering canned briefing phrase), falls back to Groq `llama-3.3-70b-versatile`, or raises HTTP `502`. |
| `POST /api/orchestrator/run` | Body `{ prompt, mall_id = "MALL-001" }` | Builds `build_compact_ai_context(mall_id)`; tries Langflow (180s timeout) → Groq fallback (40s timeout) → dynamic context-grounded 4-section markdown fallback (`source: "dynamic_ground_truth"`); inserts report into Supabase `agent_reports`. |
| `POST /api/reports/save` | Body `{ agent_name, store_scope, mall_id, summary_markdown }` | Inserts a row into Supabase `agent_reports`. |
| `GET /api/reports/latest` | Query `limit = 10`, `mall_id` | Returns recent rows from `agent_reports`, optionally filtered by `mall_id`. |

#### v1 Legacy Compatibility Endpoints (`main.py:35-354`)
| Method & Path | Inputs | Behavior |
| :--- | :--- | :--- |
| `POST /api/ingest/{dataset}` | Path `dataset` (`inventory`\|`promotions`\|`purchase_orders`\|`returns`\|`sales`), multipart `file` | Reads matching Excel sheet from uploaded `.xlsx` and batch upserts (500/batch) to v1 Supabase tables. |
| `GET /api/data-quality` | None | Audits v1 `inventory_snapshot`, `purchase_orders`, `returns` for return inspection conflicts, overdue POs (`< 2026-10-31`), and usable stock formula mismatches. |
| `POST /api/data-cleaning` | None | Updates null `promotion_id` in `sales` to `'NONE'` and fixes `current_usable_stock` mismatches in `inventory_snapshot`. |
| `GET /api/inventory/summary` | Query `store_id = "ALL"` | Returns v1 `inventory_snapshot` stock value, out-of-stock, overstock (`days_of_cover > 60`), and aging (`stock_age_days >= 25`) lists. |
| `GET /api/reorder/suggestions` | Query `store_id = "ALL"`, `target_cover_days = 21` | Computes v1 reorder points, stockout risks, and suggested order quantities/costs on `inventory_snapshot`. |
| `GET /api/analytics/overview` | None | Aggregates v1 `inventory_snapshot`, `sales`, `purchase_orders`, `returns` KPIs and category sales breakdown. |

### 4.3 Langflow v2 Custom Tools (`langflow_tools_v2/`)
All 6 modules inherit `langflow.custom.Component` (with graceful stub fallback if `langflow` is not installed) and target `MALLMATRIX_API_BASE` (default `http://127.0.0.1:8000`):
1. `tool_data_quality_v2.py` (`MallMatrixDataQualityV2Tool`) → `GET /api/v2/data-quality?mall_id={mall_id}`
2. `tool_data_cleaning_v2.py` (`MallMatrixDataCleaningV2Tool`) → `POST /api/v2/data-cleaning?mall_id={mall_id}`
3. `tool_inventory_v2.py` (`MallMatrixInventoryV2Tool`) → `GET /api/v2/inventory/summary?mall_id={mall_id}&store_id={store_id}`
4. `tool_reorder_v2.py` (`MallMatrixReorderV2Tool`) → `GET /api/v2/reorder/suggestions?mall_id={mall_id}&store_id={store_id}`
5. `tool_sales_kpis_v2.py` (`MallMatrixSalesKPIsV2Tool`) → `GET /api/v2/sales/summary` & `GET /api/v2/kpis`
6. `tool_save_report_v2.py` (`MallMatrixSaveReportV2Tool`) → `POST /api/reports/save`

### 4.4 Database Schema & Data Models

#### Supabase PostgreSQL v2 Tables (`supabase_v2_schema.sql`)
1. **`sales_daily_v2`** — PK: `(mall_id, sales_record_id)`. Stores daily POS sales per store (`store_id`, `store_name`, `report_date`, `submission_status`, `pos_system`, `gross_sales_inr`, `discounts_inr`, `returns_refunds_inr`, `taxable_net_sales_inr`, `total_net_collected_inr`, `total_transactions`, `return_transactions`, `void_cancelled_bills`, `units_sold`, `footfall_count`, `reconciliation_diff_inr`, `is_manual_override`, `anomaly_flag`, `edge_case_tag`, `notes`). Loaded from `data/mallmatrix_02_sales_system.csv` (558 rows).
2. **`inventory_v2`** — PK: `(mall_id, inventory_id)`. Stores multi-batch SKU inventory (`store_id`, `store_name`, `sku_id`, `product_name`, `category`, `sub_category`, `brand`, `batch_lot_number`, `is_perishable`, `expiry_date`, `days_to_expiry`, `supplier_id`, `unit_cost_inr`, `mrp_inr`, `selling_price_inr`, `qty_on_hand`, `qty_reserved`, `qty_in_transit`, `qty_damaged`, `qty_expired`, `qty_available`, `reorder_point`, `safety_stock`, `max_stock_level`, `avg_daily_sales_units`, `days_of_supply`, `last_stocktake_date`, `last_stocktake_variance`, `stock_value_cost_inr`, `stock_status`, `edge_case_tag`, `notes`). Loaded from `data/mallmatrix_03_inventory_system_expanded.csv` (550 rows).
3. **`reordering_v2`** — PK: `(mall_id, reorder_id)`. Stores PO & replenishment records (`po_number`, `store_id`, `store_name`, `sku_id`, `product_name`, `supplier_id`, `supplier_name`, `supplier_lead_time_days`, `trigger_source`, `urgency_level`, `current_available_qty`, `reorder_point`, `safety_stock`, `avg_daily_velocity`, `days_of_stock_left`, `supplier_moq`, `suggested_qty`, `ordered_qty`, `received_qty`, `rejected_damaged_qty`, `backorder_qty`, `standard_unit_cost_inr`, `po_unit_cost_inr`, `price_variance_pct`, `subtotal_inr`, `gst_amount_inr`, `total_po_value_inr`, `payment_terms`, `po_status`, `auto_approved`, `approved_by`, `created_date`, `expected_delivery_date`, `actual_delivery_date`, `delay_days`, `ai_confidence_score`, `edge_case_tag`, `notes`). Loaded from `data/mallmatrix_04_reordering_system_expanded.csv` (528 rows).
4. **`dashboard_kpis_v2`** — PK: `(snapshot_date, mall_id, store_id)`. Stores store-level KPI snapshots across 8 malls (`period_type`, `mall_name`, `floor`, `store_name`, `brand_category`, `unit_status`, `leasable_area_sqft`, `mtd_net_sales_inr`, `sales_per_sqft_inr`, `wow_sales_change_pct`, `yoy_sales_change_pct`, `mtd_footfall`, `conversion_rate_pct`, `monthly_mg_rent_inr`, `calculated_rev_share_inr`, `active_billing_model`, `total_billed_rent_cam_inr`, `collected_amount_inr`, `ar_overdue_inr`, `occupancy_cost_ratio_pct`, `lease_expiry_days_left`, `open_tickets_total`, `sla_breached_tickets`, `compliance_status`, `inventory_health_score`, `stockout_risk_skus`, `expired_or_negative_skus`, `missing_sales_days_mtd`, `ai_risk_level`, `ai_alert_summary`, `ai_recommended_action`, `edge_case_tag`). Loaded from `data/mallmatrix_05_dashboard_kpis.csv` (550 rows).
5. **`agent_reports`** — Altered in `supabase_v2_schema.sql` (`ADD COLUMN IF NOT EXISTS mall_id TEXT DEFAULT 'MALL-001'`). Used by `main.py` (`id`, `created_at`, `agent_name`, `store_scope`, `mall_id`, `summary_markdown`) and read by `api.js`.
6. **Legacy v1 Tables (referenced in `main.py` & `upload_data.py`, DDL not in `supabase_v2_schema.sql`):** `inventory_snapshot` (`source_record_id`), `promotions` (`promotion_id`), `purchase_orders` (`po_line_id`), `returns` (`return_id`), `sales` (`sales_line_id`). Loaded from `data/*.xlsx`.

*Key Logical Relationships (application-level joins, no SQL foreign keys defined in `supabase_v2_schema.sql`):*
- All v2 tables partition data by `mall_id` and `store_id`.
- `reordering_v2` joins to `inventory_v2` on `(store_id, sku_id)` in `GET /api/v2/reorder/suggestions`.
- `dashboard_kpis_v2` provides the store directory (`tenants`) and `available_malls` list.

#### Browser Storage Models (`localStorage` / `sessionStorage`)
- `mallmatrix_auth_session`: `[MOCK]` `{ token, user, loginTime, rememberMe }`
- `mallmatrix_redirect_after_login` (`sessionStorage`): Saved route prior to `/login` redirect
- `mallmatrix_user_profile`: `[MOCK]` Full profile object (`DEFAULT_PROFILE` + user edits)
- `mallmatrix_user_avatar`: Uploaded avatar base64 data URL
- `mallmatrix_currency`: `'INR'` (default) or `'USD'`
- `mallmatrix_mall_id`: Active mall code (default `'MALL-001'`)
- `mallmatrix_sidebar_collapsed`: `'true'` | `'false'`
- `mallmatrix_tenant_view`: `'grid'` | `'list'`
- `theme`: `'dark'` | `'light'`
- `mallmatrix_products` & `mallmatrix_purchase_orders`: Client-modified SKU & PO caches
- `mallmatrix_export_history`, `mallmatrix_export_totals`, `mallmatrix_export_last_<module>`: Export Center state

### 4.5 Auth Flow & Permissions
- `frontend/src/services/auth.js`: `[MOCK]` Hardcoded `DEMO_CREDENTIALS` (`admin@mallmatrix.com` / `Admin@123`). `login()` validates credentials after 400ms timeout, generates `mock_jwt_token_<random>`, saves to `localStorage`, and returns `{ success, user, token }`. `logout()` deletes `mallmatrix_auth_session`.
- `frontend/main.js`: `checkRoute()` and `navigateRoute()` enforce `PROTECTED_VIEWS`. There is no backend session validation, JWT verification on Supabase (`ai-copilot` uses `--no-verify-jwt`), or FastAPI auth middleware.

---

## 5. Reusable Components & Utilities

### 5.1 Frontend Service & Utility Modules
- **`frontend/src/services/api.js`** — API Integration Client:
  - `fetchMallBootstrap(mallId, snapshotDate)`: Fetches from FastAPI `/api/frontend/bootstrap` if `VITE_API_BASE` is set, otherwise falls back seamlessly to `fetchMallBootstrapFromSupabase()` (parallel REST queries to `inventory_v2`, `reordering_v2`, `dashboard_kpis_v2`, `sales_daily_v2`, `agent_reports`).
  - `askCopilot(prompt, mallId, sessionId)`: `POST` to Supabase Edge Function `COPILOT_FUNCTION_URL` (`${SUPABASE_URL}/functions/v1/ai-copilot`).
  - `runOrchestratorAudit(prompt, mallId)`: `POST ${API_BASE}/api/orchestrator/run`.
  - `uploadDatasetV2(dataset, file, mallId)` (alias `uploadExcelDataset`): Multipart `POST ${API_BASE}/api/v2/ingest/${dataset}?mall_id=${mallId}`.
  - `runDataCleaningV2(mallId)`: `POST ${API_BASE}/api/v2/data-cleaning?mall_id=${mallId}` *(imported in `frontend/main.js`, not currently invoked by any UI button)*.
- **`frontend/src/utils/exportData.js`** — Client-Side Export Engine:
  - `exportToCSV()`, `exportToExcel()` (SheetJS with auto-width, frozen header row, purple `#5429FF` header styling), `exportToPDF()` (jsPDF + autoTable with header banner, optional summary row, page numbering), `exportSinglePOToPDF()` (formatted PO invoice PDF), `exportFullReportToPDF()` (3-page landscape executive report), plus `localStorage` export history & timestamp helpers.
- **`frontend/src/utils/toast.js`** — Notification System:
  - `ToastProvider` singleton & `useToast()` hook rendering `role="status"` stacked toasts in `#toastContainer` (`success`, `error`/`danger`, `warning`, `info`, 4s auto-dismiss).
- **`frontend/src/services/auth.js` & `frontend/src/services/profile.js`**:
  - Manage client-side `[MOCK]` auth session and profile state (`getProfile`, `saveProfile`, `getSavedAvatar`, `saveAvatar`, `removeAvatar`, `terminateSessionById`, `terminateOtherSessions`, `getCurrentUser`).
- **`frontend/src/data/mallData.js`**:
  - Offline/fallback fixtures (`initialStores` 48 stores, `initialProducts` 8 SKUs, `initialPurchaseOrders` 4 POs, `initialStaff` 4 staff) and helper functions (`getTotalGrossSales`, `getTotalStockValuation`, `getCriticalStockCount`, `getLowStockCount`, `getPendingPOCount`, `formatShortDate`, `formatOrdinalDate`, `formatCurrency`).

### 5.2 Shared UI Renderers & Overlays (`frontend/main.js` & `frontend/index.html`)
- **Export Dropdown Renderer (`MallApp.renderExportDropdown`, `main.js:5139-5335`):** Builds reusable `Export` menu (`CSV`, `Excel (.xlsx)`, `PDF`) with `Current view` vs `All rows` scope toggle when a view is filtered. *(Note: `renderInventoryExportButton` et al. target nonexistent `#exportBtn*Wrap` IDs; active export menus are mounted into `#headerExportBtnWrap` via `renderHeaderActions`.)*
- **Global Command Palette (`#commandPaletteModal`, `main.js:6035-6267`):** Triggered by `#headerGlobalSearchBtn` or `Ctrl+K` / `Cmd+K`. Supports keyboard navigation (`↑`/`↓`/`Enter`/`ESC`) and searches Navigation/Quick Actions (including `Toggle Currency`, `Sync Telemetry`, `Simulate Telemetry Error`), SKUs (`MallState.products`), Stores (`MallState.tenants`), POs (`MallState.purchaseOrders`), and Staff (`MallState.staff`).
- **System & Export Settings Modal (`#settingsModal`, `index.html:2187-2253`, `main.js:5803-5875`):** Toggles `USD ($)` vs `INR (₹)`, export summary totals switch, and displays static platform telemetry box (`[MOCK]`).
- **CSV / Excel Upload Modal (`#csvUploadModal`, `index.html:2256-2288`, `main.js:365-439`):** Uploads `.csv`/`.xlsx`/`.xls` files to FastAPI `/api/v2/ingest/{dataset}` for the active `MallState.activeMallId`, then triggers `syncWithBackend()`.
- **Markdown Renderer (`MallApp.renderMarkdownToHTML`, `main.js:276-331`):** HTML-escapes input and converts Markdown tables, `h1`–`h4` headings, bold/italic, inline code, bullet lists, and line breaks for Orchestrator Briefings and AI Copilot responses.
- **Sparkline & Chart Helpers (`main.js:3192-3222, 4054-4074, 4574-4594`):** `generateSparklineSvg()` (Sales table), `renderTenantSparkline()` (Tenant grid cards), and `renderTenantDrawerMiniChart()` (7-day Mon–Sun bar chart in Tenant drawer).
- **Skeleton Loaders & Inline Error Banner (`main.js:4288-4333, 5903-6030, 8301-8324`):** Shimmer skeleton rows/cards rendered while `MallState.isLoading === true`, plus `showErrorBanner()` with `"Retry"` trigger.

### 5.3 Standalone Utility & Verification Scripts (Root Directory)
- **`upload_data.py`:** Batch uploads v1 `data/*.xlsx` files into Supabase v1 tables.
- **`load_expanded_csvs.py`:** Cleans and upserts the 4 v2 CSV datasets into Supabase v2 tables (`sales_daily_v2`: 558 rows, `inventory_v2`: 550 rows, `reordering_v2`: 528 rows, `dashboard_kpis_v2`: 550 rows) and asserts exact counts + multi-batch SKU preservation (`SBX-CUP-12Z-SLEEVE-46`).
- **`test_langflow_tools_v2.py`:** Runs `py_compile` and tests all 6 `langflow_tools_v2` modules against `http://127.0.0.1:8000` for `MALL-001` and `MALL-002`.
- **`test_phase4_api.py`:** Automated assertions against FastAPI v2 endpoints and `/api/copilot/chat`.
- **`verify_v2_system.py`:** End-to-end 8-group verification covering Supabase counts, FastAPI v2 endpoints, multi-mall KPI isolation, Copilot/Orchestrator isolation, zero canned briefing scrub, and `npm run build`.

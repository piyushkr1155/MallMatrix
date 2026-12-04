import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

const corsHeaders: Record<string, string> = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers":
    "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      ...corsHeaders,
      "Content-Type": "application/json",
    },
  });
}

async function fetchLiveTelemetry(mallId: string): Promise<Record<string, unknown>> {
  const supabaseUrl = Deno.env.get("SUPABASE_URL") ?? "";
  const serviceKey =
    Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") ??
    Deno.env.get("SUPABASE_ANON_KEY") ??
    "";

  if (!supabaseUrl || !serviceKey) {
    return { mall_id: mallId, note: "Supabase env vars unavailable for telemetry." };
  }

  try {
    const supabase = createClient(supabaseUrl, serviceKey);

    const [invRes, reorderRes, salesRes, kpiRes] = await Promise.all([
      supabase
        .from("inventory_v2")
        .select("sku_id, product_name, store_name, qty_on_hand, qty_available, stock_status, stock_value_cost_inr, days_to_expiry")
        .eq("mall_id", mallId)
        .limit(250),
      supabase
        .from("reordering_v2")
        .select("po_number, store_name, product_name, supplier_name, po_status, urgency_level, ordered_qty, total_po_value_inr, delay_days")
        .eq("mall_id", mallId)
        .limit(200),
      supabase
        .from("sales_daily_v2")
        .select("report_date, store_name, submission_status, gross_sales_inr, returns_refunds_inr, total_net_collected_inr")
        .eq("mall_id", mallId)
        .limit(250),
      supabase
        .from("dashboard_kpis_v2")
        .select("snapshot_date, store_id, store_name, mtd_net_sales_inr, ar_overdue_inr, billed_rent_cam_inr, unit_status")
        .eq("mall_id", mallId)
        .limit(100),
    ]);

    const invRows = invRes.data ?? [];
    const reorderRows = reorderRes.data ?? [];
    const salesRows = salesRes.data ?? [];
    const kpiRows = kpiRes.data ?? [];

    return {
      mall_id: mallId,
      inventory_summary: {
        sampled_rows: invRows.length,
        negative_stock_items: invRows.filter((r) => (r.qty_on_hand ?? 0) < 0).slice(0, 10),
        critical_or_out_of_stock: invRows
          .filter((r) => (r.qty_available ?? 0) <= 0 || r.stock_status === "Critical" || r.stock_status === "Out of Stock")
          .slice(0, 10),
      },
      reordering_summary: {
        sampled_rows: reorderRows.length,
        delayed_pos: reorderRows.filter((r) => (r.delay_days ?? 0) > 0).slice(0, 10),
        pending_or_blocked_pos: reorderRows
          .filter((r) => (r.ordered_qty ?? 0) === 0 || (r.po_status ?? "").toLowerCase().includes("hold") || (r.po_status ?? "").toLowerCase().includes("pending"))
          .slice(0, 10),
      },
      sales_summary: {
        sampled_rows: salesRows.length,
        total_net_collected_inr: salesRows.reduce((acc, r) => acc + Number(r.total_net_collected_inr ?? 0), 0),
        negative_net_sales_days: salesRows.filter((r) => Number(r.total_net_collected_inr ?? 0) < 0).slice(0, 10),
        missing_submissions: salesRows.filter((r) => (r.submission_status ?? "").toLowerCase().includes("missing")).slice(0, 10),
      },
      kpi_summary: {
        sampled_stores: kpiRows.length,
        stores: kpiRows.slice(0, 20),
      },
    };
  } catch (err) {
    console.error("[ai-copilot] Failed to fetch live Supabase telemetry for Groq fallback:", err);
    return { mall_id: mallId, telemetry_error: String(err) };
  }
}

Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") {
    return new Response("ok", { headers: corsHeaders });
  }

  if (req.method !== "POST") {
    return jsonResponse({ error: "Method not allowed. Use POST." }, 405);
  }

  let body: { prompt?: string; mall_id?: string; session_id?: string };
  try {
    body = await req.json();
  } catch (err) {
    return jsonResponse({ error: `Invalid JSON body: ${String(err)}` }, 400);
  }

  const prompt = (body.prompt ?? "").trim();
  const mallId = (body.mall_id ?? "MALL-001").trim() || "MALL-001";

  if (!prompt) {
    return jsonResponse({ error: "Missing required field: prompt" }, 400);
  }

  // 1. Read Langflow secrets from Supabase Edge Function Secrets
  const langflowUrl = (Deno.env.get("LANGFLOW_URL") ?? "").replace(/\/+$/, "");
  const langflowApiKey = Deno.env.get("LANGFLOW_API_KEY") ?? "";
  const orchestratorFlowId = Deno.env.get("ORCHESTRATOR_FLOW_ID") ?? "";

  let langflowError: string | null = null;

  // 2. Try Langflow first
  if (!langflowUrl || !langflowApiKey || !orchestratorFlowId) {
    langflowError = `Missing Langflow secret(s): LANGFLOW_URL=${Boolean(langflowUrl)}, LANGFLOW_API_KEY=${Boolean(langflowApiKey)}, ORCHESTRATOR_FLOW_ID=${Boolean(orchestratorFlowId)}`;
    console.error(`[ai-copilot] ${langflowError}`);
  } else {
    const endpoint = `${langflowUrl}/api/v1/run/${orchestratorFlowId}`;
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 45_000);

    try {
      const lfResp = await fetch(endpoint, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "x-api-key": langflowApiKey,
        },
        body: JSON.stringify({
          input_value: `[mall_id=${mallId}] ${prompt}`,
          input_type: "chat",
          output_type: "chat",
          session_id: `${mallId}_copilot`,
        }),
        signal: controller.signal,
      });

      const rawText = await lfResp.text();
      if (!lfResp.ok) {
        langflowError = `Langflow HTTP ${lfResp.status} ${lfResp.statusText}: ${rawText}`;
        console.error(`[ai-copilot] ${langflowError}`);
      } else {
        let data: any;
        try {
          data = JSON.parse(rawText);
        } catch (parseErr) {
          langflowError = `Langflow returned non-JSON response: ${String(parseErr)} | body=${rawText.slice(0, 500)}`;
          console.error(`[ai-copilot] ${langflowError}`);
        }

        if (data) {
          const replyText =
            data?.outputs?.[0]?.outputs?.[0]?.results?.message?.text;

          if (typeof replyText === "string" && replyText.trim().length > 0) {
            return jsonResponse({
              status: "completed",
              mall_id: mallId,
              source: "langflow",
              answer: replyText,
              answer_markdown: replyText,
              summary_markdown: replyText,
            });
          } else {
            langflowError = `Langflow response missing outputs[0].outputs[0].results.message.text. Raw keys: ${JSON.stringify(Object.keys(data))}`;
            console.error(`[ai-copilot] ${langflowError}`);
          }
        }
      }
    } catch (err) {
      if (err instanceof DOMException && err.name === "AbortError") {
        langflowError = `Langflow request timed out after 45000ms (${endpoint})`;
      } else {
        langflowError = `Langflow request failed (${endpoint}): ${err instanceof Error ? `${err.name}: ${err.message}` : String(err)}`;
      }
      console.error(`[ai-copilot] ${langflowError}`, err);
    } finally {
      clearTimeout(timeoutId);
    }
  }

  // 3. Fallback to Groq (never return a hardcoded briefing)
  const groqApiKey = Deno.env.get("GROQ_API_KEY") ?? "";
  if (!groqApiKey) {
    const msg = "Langflow failed and GROQ_API_KEY is not configured in Supabase Edge Function Secrets.";
    console.error(`[ai-copilot] ${msg} | langflowError=${langflowError}`);
    return jsonResponse(
      {
        error: msg,
        langflow_error: langflowError,
      },
      502,
    );
  }

  try {
    const telemetry = await fetchLiveTelemetry(mallId);
    const systemPrompt =
      `You are MallMatrix AI Copilot for ${mallId}. Answer ONLY the user's exact question using the live JSON telemetry below. ` +
      `Always format currency in INR (₹). Be exact with counts, IDs, PO numbers, and SKU codes. ` +
      `Do NOT output a hardcoded or generic executive briefing unless the user explicitly asks for one. Never invent data not present in the JSON.\n\n` +
      `LIVE TELEMETRY:\n${JSON.stringify(telemetry)}`;

    const groqController = new AbortController();
    const groqTimeout = setTimeout(() => groqController.abort(), 30_000);

    try {
      const groqResp = await fetch("https://api.groq.com/openai/v1/chat/completions", {
        method: "POST",
        headers: {
          "Authorization": `Bearer ${groqApiKey}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          model: "llama-3.3-70b-versatile",
          temperature: 0.2,
          max_tokens: 1200,
          messages: [
            { role: "system", content: systemPrompt },
            { role: "user", content: prompt },
          ],
        }),
        signal: groqController.signal,
      });

      const groqRaw = await groqResp.text();
      if (!groqResp.ok) {
        const groqErr = `Groq HTTP ${groqResp.status} ${groqResp.statusText}: ${groqRaw}`;
        console.error(`[ai-copilot] ${groqErr}`);
        return jsonResponse(
          {
            error: "Both Langflow and Groq AI inference failed.",
            langflow_error: langflowError,
            groq_error: groqErr,
          },
          502,
        );
      }

      const groqData = JSON.parse(groqRaw);
      const groqAnswer = groqData?.choices?.[0]?.message?.content;
      if (!groqAnswer || typeof groqAnswer !== "string") {
        const groqErr = `Groq response missing choices[0].message.content: ${groqRaw.slice(0, 500)}`;
        console.error(`[ai-copilot] ${groqErr}`);
        return jsonResponse(
          {
            error: "Both Langflow and Groq returned empty responses.",
            langflow_error: langflowError,
            groq_error: groqErr,
          },
          502,
        );
      }

      return jsonResponse({
        status: "completed",
        mall_id: mallId,
        source: "groq",
        answer: groqAnswer,
        answer_markdown: groqAnswer,
        summary_markdown: groqAnswer,
      });
    } finally {
      clearTimeout(groqTimeout);
    }
  } catch (err) {
    const groqErr = err instanceof Error ? `${err.name}: ${err.message}` : String(err);
    console.error(`[ai-copilot] Groq fallback exception: ${groqErr}`, err);
    return jsonResponse(
      {
        error: "Both Langflow and Groq AI inference failed.",
        langflow_error: langflowError,
        groq_error: groqErr,
      },
      502,
    );
  }
});

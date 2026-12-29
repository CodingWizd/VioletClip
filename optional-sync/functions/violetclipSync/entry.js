// Single-owner sync. The service role is only used after the shared key check.
import { createClientFromRequest } from "npm:@base44/sdk";

const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Authorization, x-api-key",
};

function jsonResponse(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "Content-Type": "application/json", ...CORS_HEADERS, "Cache-Control": "no-store" },
  });
}

function textResponse(text, status = 200) {
  return new Response(text, {
    status,
    headers: { "Content-Type": "text/plain; charset=utf-8", ...CORS_HEADERS, "Cache-Control": "no-store" },
  });
}

async function sha256Hex(input) {
  const bytes = new TextEncoder().encode(input);
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  return Array.from(new Uint8Array(digest))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

function emptyPayload() {
  return {
    app: "VioletClip",
    schema_version: 1,
    exported_at: Date.now() / 1000,
    link_rules: {
      keep_standalone: true,
      keep_dev: true,
      keep_school_work: true,
      keep_files: true,
      keep_mailto_local: true,
      custom_domains: [],
    },
    snippets: [],
    pinned_clips: [],
  };
}

function mergePayloads(current, incoming) {
  const base = current && typeof current === "object" ? current : emptyPayload();
  const next = incoming && typeof incoming === "object" ? incoming : {};

  // 1. Merge Smart Hyperlink Rules
  const mergedRules = { ...(base.link_rules || {}), ...(next.link_rules || {}) };
  const domains = new Set([
    ...((base.link_rules && base.link_rules.custom_domains) || []),
    ...((next.link_rules && next.link_rules.custom_domains) || []),
  ]);
  mergedRules.custom_domains = Array.from(domains)
    .map((d) => String(d).trim().toLowerCase())
    .filter(Boolean)
    .sort();

  // 2. Merge Snippets by (title + category), keeping the newer updated_at
  const snipMap = new Map();
  for (const s of base.snippets || []) {
    if (s && s.title) snipMap.set(JSON.stringify([s.title, s.category || "General"]), s);
  }
  for (const s of next.snippets || []) {
    if (!s || !s.title || !s.content) continue;
    const k = JSON.stringify([s.title, s.category || "General"]);
    const prev = snipMap.get(k);
    if (!prev || Number(s.updated_at || 0) >= Number(prev.updated_at || 0)) {
      snipMap.set(k, s);
    }
  }

  // 3. Merge Pinned / Synced Clips by text and HTML (newest first, capped at 250)
  const clipMap = new Map();
  for (const c of [...(base.pinned_clips || []), ...(next.pinned_clips || [])]) {
    if (!c || (!c.content_text && !c.content_html)) continue;
    const key = JSON.stringify([c.content_text || "", c.content_html || ""]);
    const prev = clipMap.get(key);
    if (!prev || Number(c.created_at || 0) >= Number(prev.created_at || 0)) {
      clipMap.set(key, c);
    }
  }
  const mergedClips = Array.from(clipMap.values())
    .sort((a, b) => Number(b.created_at || 0) - Number(a.created_at || 0))
    .slice(0, 250);

  return {
    app: "VioletClip",
    schema_version: 1,
    exported_at: Date.now() / 1000,
    link_rules: mergedRules,
    snippets: Array.from(snipMap.values()),
    pinned_clips: mergedClips,
  };
}

function getExpectedSecret() {
  try {
    if (typeof Deno !== "undefined" && Deno.env) {
      return Deno.env.get("VIOLETCLIP_SYNC_KEY") || "";
    }
  } catch {
    // Fallback if runtime restricts Deno.env
  }
  return "";
}

export default async function handler(req) {
  // Handle CORS preflight for mobile/web clients
  if (req.method === "OPTIONS") {
    return new Response(null, { status: 204, headers: CORS_HEADERS });
  }

  // Optional iPadOS exclusion guard (allows iPhone iOS, Android, and Windows 11)
  const ua = req.headers.get("user-agent") || "";
  if (/iPad/i.test(ua)) {
    return jsonResponse({ error: "iPadOS clients are disabled by sync policy" }, 403);
  }

  // Authenticate via Bearer token or x-api-key header
  const expectedKey = getExpectedSecret();
  if (!expectedKey.trim()) return jsonResponse({ error: "Sync is not configured" }, 503);
  {
    const auth = req.headers.get("authorization") || "";
    const apiKey = req.headers.get("x-api-key") || "";
    const bearer = auth.startsWith("Bearer ") ? auth.slice(7).trim() : "";
    if (bearer !== expectedKey && apiKey !== expectedKey) {
      return jsonResponse({ error: "Unauthorized" }, 401);
    }
  }

  if (!["GET", "POST"].includes(req.method)) return jsonResponse({error:"Method not allowed"}, 405);
  const base44 = createClientFromRequest(req);
  const entity = base44.asServiceRole.entities.VioletClipSnapshot;

  // Load existing cloud snapshot
  const rows = await entity.filter({ sync_key: "primary" });
  const existingRow = rows && rows.length > 0 ? rows[0] : null;
  const currentPayload = existingRow
    ? JSON.parse(existingRow.payload_json)
    : emptyPayload();

  const url = new URL(req.url);

  // --- GET: Pull full snapshot (Windows/Android/Web) or latest clip (iPhone Shortcut) ---
  if (req.method === "GET") {
    const mode = (url.searchParams.get("mode") || "full").toLowerCase();
    const format = (url.searchParams.get("format") || "json").toLowerCase();

    if (mode === "latest") {
      const latest = (currentPayload.pinned_clips || [])[0] || null;
      const latestText = latest ? latest.content_text || "" : "";
      if (format === "text") {
        return textResponse(latestText);
      }
      return jsonResponse({
        ok: true,
        text: latestText,
        source_app: latest ? latest.source_app : "",
        board: latest ? latest.board : "General",
        created_at: latest ? latest.created_at : 0,
      });
    }

    return jsonResponse({ ok: true, payload: currentPayload });
  }

  // --- POST: Merge full VioletClip snapshot OR append a quick_clip from iPhone/Android ---
  if (req.method === "POST") {
    const body = await req.json().catch(() => null);
    if (!body || typeof body !== "object" ||
        ![body.snippets, body.pinned_clips].every(a => a === undefined || Array.isArray(a)) ||
        (body.link_rules?.custom_domains && !Array.isArray(body.link_rules.custom_domains)) ||
        !((typeof body.quick_clip === "string" && body.quick_clip.trim()) || body.snippets || body.pinned_clips || body.link_rules)) {
      return jsonResponse({error:"Expected a VioletClip snapshot or a quick clip"}, 400);
    }
    let updatedPayload;

    if (typeof body.quick_clip === "string" && body.quick_clip.trim()) {
      const clipText = body.quick_clip;
      const device = String(body.device || "Mobile").trim();
      const board = String(body.board || "General").trim() || "General";
      const chash = await sha256Hex(`${clipText}\u0000`);
      const quickItem = {
        content_hash: chash,
        item_type: /^https?:\/\/\S+$/i.test(clipText.trim()) ? "url" : "text",
        content_text: clipText,
        content_html: "",
        preview: clipText.replace(/\s+/g, " ").trim().slice(0, 180),
        source_app: device,
        board,
        pinned: 1,
        created_at: Date.now() / 1000,
      };
      updatedPayload = mergePayloads(currentPayload, { pinned_clips: [quickItem] });
    } else {
      updatedPayload = mergePayloads(currentPayload, body);
    }

    const record = {
      sync_key: "primary",
      payload_json: JSON.stringify(updatedPayload),
      updated_at: Date.now(),
    };

    if (existingRow) {
      await entity.update(existingRow.id, record);
    } else {
      await entity.create(record);
    }

    return jsonResponse({
      ok: true,
      snippets: updatedPayload.snippets.length,
      pinned_clips: updatedPayload.pinned_clips.length,
      updated_at: record.updated_at,
    });
  }

  return jsonResponse({ error: "Method not allowed" }, 405);
}

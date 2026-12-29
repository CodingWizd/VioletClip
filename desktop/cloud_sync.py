"""
VioletClip Cloud Sync Connector (Python stdlib only - zero extra dependencies).
Supports:
  1. GitHub Private Repository File Sync (Contents API)
  2. GitHub Secret Gist Sync (Gists API)
  3. Base44 Backend Function REST API Sync (POST push / GET pull)

Privacy & Safety:
- Sync credentials are stored locally in %LOCALAPPDATA%/VioletClip/sync_config.json
  and are NEVER included in exported sync payloads.
- Private Vault items are NEVER uploaded to GitHub or Base44.
"""

import base64
import hashlib
import json
import os
import time
import urllib.error
import urllib.request


DEFAULT_SYNC_CONFIG = {
    "github_mode": "gist",  # "gist" or "repo"
    "github_token": "",
    "github_repo": "",  # "username/repo-name"
    "github_branch": "main",
    "github_path": "violetclip-sync.json",
    "github_gist_id": "",
    "base44_url": "",
    "base44_auth_mode": "bearer",  # "bearer" or "x-api-key"
    "base44_api_key": "",
    "last_sync_summary": "",
}


def load_sync_config(data_dir: str) -> dict:
    cfg = dict(DEFAULT_SYNC_CONFIG)
    path = os.path.join(data_dir, "sync_config.json")
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                saved = json.load(f)
            if isinstance(saved, dict):
                cfg.update(saved)
        except Exception:
            pass
    return cfg


def save_sync_config(data_dir: str, cfg: dict) -> None:
    os.makedirs(data_dir, exist_ok=True)
    path = os.path.join(data_dir, "sync_config.json")
    merged = dict(DEFAULT_SYNC_CONFIG)
    merged.update(cfg or {})
    with open(path, "w", encoding="utf-8") as f:
        json.dump(merged, f, indent=2)


def build_sync_payload(db) -> dict:
    """
    Build a clean, portable JSON snapshot of non-sensitive VioletClip data:
    - Smart Hyperlink Filter rules
    - Snippet Vault items
    - Pinned clipboard items (text/rich/code/url/color; excludes local files & images)
    Never includes Private Vault entries or sync tokens.
    """
    snippets = []
    for r in db.list_snippets():
        snippets.append({
            "title": r["title"],
            "category": r["category"],
            "keyword": r["keyword"],
            "content": r["content"],
            "updated_at": r["updated_at"],
        })

    pinned_clips = []
    rows = db.conn.execute("""
        SELECT kind, content, html_content, content_hash, source_app, board, created_at
        FROM history WHERE pinned = 1 AND kind IN ('text','link','rich','code','color')
        ORDER BY created_at DESC LIMIT 250
    """)
    for r in rows:
        pinned_clips.append({
            "content_hash": r["content_hash"],
            "item_type": "url" if r["kind"] == "link" else r["kind"],
            "content_text": r["content"],
            "content_html": r["html_content"] or "",
            "preview": r["content"][:180],
            "source_app": r["source_app"],
            "board": r["board"],
            "pinned": 1,
            "created_at": r["created_at"],
        })

    rules = dict(db.get_link_rules())
    rules["keep_school_work"] = rules.pop("keep_school", True)
    return {
        "app": "VioletClip",
        "schema_version": 1,
        "exported_at": time.time(),
        "link_rules": rules,
        "snippets": snippets,
        "pinned_clips": pinned_clips,
    }


def merge_sync_payload(db, payload: dict) -> dict:
    """
    Safely merge a remote sync payload into the local SQLite database
    without deleting local history or touching the Private Vault.
    Returns counts of imported/updated records.
    """
    if not isinstance(payload, dict):
        raise ValueError("Sync payload must be a JSON object.")

    stats = {"snippets_added": 0, "snippets_updated": 0, "pinned_added": 0, "rules_merged": False}

    # 1. Merge Smart Hyperlink Rules
    remote_rules = payload.get("link_rules")
    if isinstance(remote_rules, dict):
        local_rules = db.get_link_rules()
        merged_rules = dict(local_rules)
        for k in ("keep_standalone", "keep_dev", "keep_school_work", "keep_files", "keep_mailto_local"):
            if k in remote_rules:
                merged_rules[k] = bool(remote_rules[k])
        if "keep_school_work" in merged_rules:
            merged_rules["keep_school"] = merged_rules.pop("keep_school_work")
        local_domains = set(local_rules.get("custom_domains") or [])
        remote_domains = set(remote_rules.get("custom_domains") or [])
        merged_rules["custom_domains"] = sorted(d.strip().lower() for d in (local_domains | remote_domains) if d.strip())
        db.save_link_rules(merged_rules)
        stats["rules_merged"] = True

    # 2. Merge Snippets by (title, category)
    existing_snips = {(r["title"], r["category"]): r for r in db.list_snippets()}
    for s in payload.get("snippets") or []:
        if not isinstance(s, dict):
            continue
        title = (s.get("title") or "").strip()
        content = s.get("content") or ""
        if not title or not content:
            continue
        category = (s.get("category") or "General").strip() or "General"
        keyword = (s.get("keyword") or "").strip()
        remote_ts = float(s.get("updated_at") or 0)
        key = (title, category)
        current = existing_snips.get(key)
        if current and remote_ts <= current["updated_at"]:
            continue
        row_id = db.upsert_snippet(title, category, keyword, content, current["id"] if current else None)
        if remote_ts > 0:
            db.conn.execute("UPDATE snippets SET updated_at = ? WHERE id = ?", (remote_ts, row_id))
        existing_snips[key] = db.conn.execute("SELECT * FROM snippets WHERE id = ?", (row_id,)).fetchone()
        stats["snippets_updated" if current else "snippets_added"] += 1

    # Match VaultDB.add_text_history so pulling twice or copying locally is idempotent.
    for c in payload.get("pinned_clips") or []:
        if not isinstance(c, dict):
            continue
        kind = c.get("item_type") or "text"
        kind = "link" if kind == "url" else kind
        if kind not in ("text", "rich", "link", "code", "color"):
            continue
        text = c.get("content_text") or ""
        html = c.get("content_html") or ""
        if not text and not html:
            continue
        digest = hashlib.sha256(f"txt:{text}|html:{html[:200]}".encode("utf-8", errors="ignore")).hexdigest()
        row = db.conn.execute("SELECT id FROM history WHERE content_hash = ?", (digest,)).fetchone()
        if row:
            db.conn.execute("UPDATE history SET pinned = 1 WHERE id = ?", (row["id"],))
        else:
            db.conn.execute("""
                INSERT INTO history
                    (content_hash, kind, content, html_content, source_app, board, pinned, created_at)
                VALUES (?, ?, ?, ?, ?, ?, 1, ?)
            """, (digest, kind, text, html, c.get("source_app") or "Cloud Sync",
                  c.get("board") or "General", float(c.get("created_at") or time.time())))
            stats["pinned_added"] += 1
    db.conn.commit()
    return stats


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _http_json(url: str, method: str = "GET", headers: dict = None, body: dict = None, timeout: int = 20):
    req_headers = {"User-Agent": "VioletClip/1.1", "Accept": "application/json"}
    if headers:
        req_headers.update(headers)
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        req_headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=data, headers=req_headers, method=method)
    try:
        with urllib.request.build_opener(_NoRedirect).open(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, (json.loads(raw) if raw.strip() else {})
    except urllib.error.HTTPError as e:
        err_body = ""
        try:
            err_body = e.read().decode("utf-8", errors="replace")
        except Exception:
            pass
        raise RuntimeError(f"HTTP {e.code} {e.reason}: {err_body[:240]}") from e
    except urllib.error.URLError as e:
        raise RuntimeError(f"Network error: {e.reason}") from e


# ---------------------------------------------------------------------------
# GitHub Sync (Secret Gist or Private Repo File)
# ---------------------------------------------------------------------------
def _gh_headers(token: str) -> dict:
    tok = (token or "").strip()
    if not tok:
        raise ValueError("GitHub Personal Access Token is required.")
    return {
        "Authorization": f"Bearer {tok}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def github_push_gist(token: str, payload: dict, gist_id: str = "", filename: str = "violetclip-sync.json") -> str:
    headers = _gh_headers(token)
    content = json.dumps(payload, indent=2, ensure_ascii=False)
    gid = (gist_id or "").strip()
    body = {
        "description": "VioletClip Sync Snapshot (Snippets, Pinboards & Link Rules)",
        "public": False,
        "files": {filename: {"content": content}},
    }
    if gid:
        _, res = _http_json(f"https://api.github.com/gists/{gid}", method="PATCH", headers=headers, body=body)
        return res.get("id") or gid
    _, res = _http_json("https://api.github.com/gists", method="POST", headers=headers, body=body)
    return res["id"]


def github_pull_gist(token: str, gist_id: str, filename: str = "violetclip-sync.json") -> dict:
    gid = (gist_id or "").strip()
    if not gid:
        raise ValueError("GitHub Gist ID is required to pull.")
    headers = _gh_headers(token)
    _, res = _http_json(f"https://api.github.com/gists/{gid}", method="GET", headers=headers)
    files = res.get("files") or {}
    file_obj = files.get(filename) or (next(iter(files.values())) if files else None)
    if not file_obj or "content" not in file_obj:
        raise RuntimeError("Sync JSON file not found in the specified Gist.")
    return json.loads(file_obj["content"])


def github_push_repo(token: str, repo: str, path: str, branch: str, payload: dict) -> str:
    repo_clean = (repo or "").strip().strip("/")
    if "/" not in repo_clean:
        raise ValueError("GitHub Repo must be in 'owner/repo' format.")
    path_clean = (path or "violetclip-sync.json").strip().lstrip("/")
    branch_clean = (branch or "main").strip()
    headers = _gh_headers(token)
    url = f"https://api.github.com/repos/{repo_clean}/contents/{path_clean}"

    # Check existing file SHA if present
    sha = None
    try:
        _, existing = _http_json(f"{url}?ref={branch_clean}", method="GET", headers=headers)
        sha = existing.get("sha")
    except RuntimeError as e:
        if "HTTP 404" not in str(e):
            raise

    encoded = base64.b64encode(json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8")).decode("ascii")
    body = {
        "message": f"VioletClip sync ({time.strftime('%Y-%m-%d %H:%M')})",
        "content": encoded,
        "branch": branch_clean,
    }
    if sha:
        body["sha"] = sha
    _, res = _http_json(url, method="PUT", headers=headers, body=body)
    return (res.get("commit") or {}).get("sha", "")[:7]


def github_pull_repo(token: str, repo: str, path: str, branch: str) -> dict:
    repo_clean = (repo or "").strip().strip("/")
    if "/" not in repo_clean:
        raise ValueError("GitHub Repo must be in 'owner/repo' format.")
    path_clean = (path or "violetclip-sync.json").strip().lstrip("/")
    branch_clean = (branch or "main").strip()
    headers = _gh_headers(token)
    url = f"https://api.github.com/repos/{repo_clean}/contents/{path_clean}?ref={branch_clean}"
    _, res = _http_json(url, method="GET", headers=headers)
    b64 = (res.get("content") or "").replace("\n", "")
    if not b64:
        raise RuntimeError("Empty content returned from GitHub repository file.")
    return json.loads(base64.b64decode(b64).decode("utf-8"))


# ---------------------------------------------------------------------------
# Base44 REST API / Webhook Sync
# ---------------------------------------------------------------------------
def _base44_headers(auth_mode: str, api_key: str) -> dict:
    key = (api_key or "").strip()
    if auth_mode not in ("x-api-key", "bearer") or not key:
        raise ValueError("Enter the VioletClip sync key first.")
    if auth_mode == "x-api-key":
        return {"x-api-key": key}
    return {"Authorization": f"Bearer {key}"}


def base44_push(url: str, auth_mode: str, api_key: str, payload: dict) -> dict:
    endpoint = (url or "").strip()
    if not endpoint.startswith("https://"):
        raise ValueError("Base44 Endpoint URL must start with https://")
    headers = _base44_headers(auth_mode, api_key)
    _, res = _http_json(endpoint, method="POST", headers=headers, body=payload)
    return res


def base44_pull(url: str, auth_mode: str, api_key: str) -> dict:
    endpoint = (url or "").strip()
    if not endpoint.startswith("https://"):
        raise ValueError("Base44 Endpoint URL must start with https://")
    headers = _base44_headers(auth_mode, api_key)
    _, res = _http_json(endpoint, method="GET", headers=headers)
    if isinstance(res, dict) and isinstance(res.get("payload"), dict):
        return res["payload"]
    return res

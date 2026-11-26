#!/usr/bin/env python3
"""
KURA MCP Server — Zero-Bloat 3D Asset Vault & Remote Repo Connector
Pure-text Three.js ESM procedural builders + on-demand connectors to 8 free/open-license 3D asset repos.
"""

from __future__ import annotations

import io
import json
import os
import re
import shutil
import time
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

KURA_ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = KURA_ROOT / "registry" / "catalog.json"
SOURCES_PATH = KURA_ROOT / "registry" / "sources.json"
PROCEDURAL_DIR = KURA_ROOT / "assets" / "procedural"
MODELS_DIR = KURA_ROOT / "assets" / "models"
CC0_CACHE_DIR = KURA_ROOT / "assets" / "cc0_cache"
INDEX_CACHE_DIR = CC0_CACHE_DIR / ".index_cache"

INDEX_TTL_SECONDS = 86400
ASSET_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{1,63}$")
ALLOWED_REMOTE_HOSTS = {
    "api.polyhaven.com",
    "dl.polyhaven.org",
    "cdn.polyhaven.org",
    "api.github.com",
    "raw.githubusercontent.com",
    "ambientcg.com",
    "cdn3.ambientcg.com",
    "acg-media.struffelproductions.com",
    "api.icosa.gallery",
    "s3.us-east-005.backblazeb2.com",
    "web.archive.org",
}

mcp = FastMCP("kura")


class _SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Ensure every HTTP redirect stays on HTTPS and within ALLOWED_REMOTE_HOSTS."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urllib.parse.urljoin(req.full_url, newurl)
        parsed = urllib.parse.urlparse(target)
        if parsed.scheme != "https" or parsed.hostname not in ALLOWED_REMOTE_HOSTS:
            raise ValueError(f"Blocked redirect host: {parsed.hostname}")
        new_req = super().redirect_request(req, fp, code, msg, headers, target)
        if new_req is not None and parsed.hostname != "api.github.com":
            new_req.remove_header("Authorization")
        return new_req


def _validate_asset_id(asset_id: str) -> str:
    clean = (asset_id or "").strip().lower()
    if not ASSET_ID_RE.match(clean):
        raise ValueError("Invalid asset_id: use 2-64 lowercase chars [a-z0-9_-] starting with [a-z0-9].")
    return clean


def _load_catalog() -> dict[str, Any]:
    if not CATALOG_PATH.exists():
        return {"vault_name": "KURA", "version": "2.0.0", "assets": [], "external_sources": {}}
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def _save_catalog(data: dict[str, Any]) -> None:
    CATALOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CATALOG_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _load_sources() -> dict[str, Any]:
    if not SOURCES_PATH.exists():
        return {}
    return json.loads(SOURCES_PATH.read_text(encoding="utf-8")).get("sources", {})


def _safe_fetch_bytes(url: str, timeout: int = 30) -> bytes:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_REMOTE_HOSTS:
        raise ValueError(f"Blocked remote URL host: {parsed.hostname}")
    headers = {"User-Agent": "Kura3DVault/2.0"}
    if parsed.hostname == "api.github.com":
        token = os.environ.get("GITHUB_TOKEN", "").strip()
        if token:
            headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    opener = urllib.request.build_opener(_SafeRedirectHandler())
    with opener.open(req, timeout=timeout) as resp:
        return resp.read()


def _safe_fetch_json(url: str, timeout: int = 30) -> Any:
    return json.loads(_safe_fetch_bytes(url, timeout=timeout).decode("utf-8"))


def _safe_extract_zip(zip_bytes: bytes, dest_dir: Path) -> list[str]:
    """Extract zip bytes into dest_dir while rejecting Zip-Slip path traversal."""
    extracted: list[str] = []
    dest_resolved = dest_dir.resolve()
    dest_resolved.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        for member in zf.infolist():
            if member.is_dir():
                continue
            target = (dest_resolved / member.filename).resolve()
            if dest_resolved not in target.parents:
                raise ValueError(f"Unsafe zip entry path: {member.filename}")
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(member, "r") as src, open(target, "wb") as dst:
                shutil.copyfileobj(src, dst)
            extracted.append(str(target.relative_to(dest_resolved)).replace("\\", "/"))
    return extracted


def _bump_semver(version: str, bump: str) -> str:
    parts = [int(x) for x in (version or "1.0.0").split(".")[:3]]
    while len(parts) < 3:
        parts.append(0)
    if bump == "major":
        return f"{parts[0] + 1}.0.0"
    if bump == "patch":
        return f"{parts[0]}.{parts[1]}.{parts[2] + 1}"
    return f"{parts[0]}.{parts[1] + 1}.0"


def _normalize_tags(tags: list[str] | str) -> list[str]:
    if isinstance(tags, str):
        return [t.strip().lower() for t in tags.split(",") if t.strip()]
    return [str(t).strip().lower() for t in tags if str(t).strip()]


def _tokenize(text: str) -> list[str]:
    return [t for t in re.split(r"[^a-z0-9]+", (text or "").lower()) if t]


def _get_source_index(source: str, force_refresh: bool = False) -> list[dict[str, Any]]:
    """Load on-demand cached index for a repo/API source (24h TTL inside gitignored assets/cc0_cache)."""
    src = source.strip().lower()
    cache_file = INDEX_CACHE_DIR / f"{src}.json"
    if not force_refresh and cache_file.exists():
        age = time.time() - cache_file.stat().st_mtime
        if age < INDEX_TTL_SECONDS:
            return json.loads(cache_file.read_text(encoding="utf-8"))

    items: list[dict[str, Any]] = []
    if src == "polyhaven":
        for ptype, singular in (("models", "model"), ("hdris", "hdri"), ("textures", "texture")):
            data = _safe_fetch_json(f"https://api.polyhaven.com/assets?t={ptype}")
            for slug, info in data.items():
                tags = list(dict.fromkeys([t.lower() for t in (info.get("tags", []) + info.get("categories", [])) if isinstance(t, str)]))[:8]
                items.append({
                    "id": f"ph_{slug}",
                    "remote_id": slug,
                    "name": info.get("name", slug),
                    "source": "polyhaven",
                    "type": singular,
                    "pack": (info.get("categories") or [""])[0],
                    "tags": tags,
                    "license": "CC0",
                })
    elif src == "khronos":
        idx = _safe_fetch_json("https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/model-index.json")
        for entry in idx:
            variants = entry.get("variants", {})
            if "glTF-Binary" in variants:
                name = entry["name"]
                glb = variants["glTF-Binary"]
                items.append({
                    "id": re.sub(r"[^a-z0-9]+", "_", f"khronos_{name}".lower()).strip("_")[:64],
                    "remote_id": f"Models/{name}/glTF-Binary/{glb}",
                    "name": entry.get("label", name),
                    "source": "khronos",
                    "type": "model",
                    "pack": "glTF-Sample-Assets",
                    "tags": list(dict.fromkeys(["khronos", "pbr"] + [t.lower() for t in entry.get("tags", [])]))[:8],
                    "license": "CC0 / Open Sample",
                })
    elif src == "quaternius":
        tree = _safe_fetch_json("https://api.github.com/repos/trebeljahr/quaternius-showcase/git/trees/main?recursive=1")
        for node in tree.get("tree", []):
            p = node.get("path", "")
            if p.startswith("public/glb/") and p.lower().endswith(".glb"):
                parts = p.split("/")
                pack = parts[2] if len(parts) > 3 else "quaternius"
                fname = Path(p).stem
                items.append({
                    "id": re.sub(r"[^a-z0-9]+", "_", f"quat_{pack}_{fname}".lower()).strip("_")[:64],
                    "remote_id": p,
                    "name": fname.replace("_", " ").replace("-", " "),
                    "source": "quaternius",
                    "type": "model",
                    "pack": pack,
                    "tags": list(dict.fromkeys(_tokenize(f"{pack} {fname}")))[:8],
                    "license": "CC0 / MIT",
                })
    elif src == "toxsam":
        tree = _safe_fetch_json("https://api.github.com/repos/ToxSam/open-source-3D-assets/git/trees/main?recursive=1")
        for node in tree.get("tree", []):
            p = node.get("path", "")
            if p.lower().endswith(".glb"):
                fname = Path(p).stem
                pack = str(Path(p).parent)
                items.append({
                    "id": re.sub(r"[^a-z0-9]+", "_", f"toxsam_{fname}".lower()).strip("_")[:64],
                    "remote_id": p,
                    "name": fname.replace("_", " ").replace("-", " "),
                    "source": "toxsam",
                    "type": "model",
                    "pack": pack,
                    "tags": list(dict.fromkeys(_tokenize(f"{pack} {fname}")))[:8],
                    "license": "CC0",
                })
    elif src == "nasa":
        tree = _safe_fetch_json("https://api.github.com/repos/nasa/NASA-3D-Resources/git/trees/master?recursive=1")
        for node in tree.get("tree", []):
            p = node.get("path", "")
            if p.lower().endswith((".glb", ".gltf")):
                fname = Path(p).stem
                pack = p.split("/")[1] if "/" in p else "nasa"
                items.append({
                    "id": re.sub(r"[^a-z0-9]+", "_", f"nasa_{fname}".lower()).strip("_")[:64],
                    "remote_id": p,
                    "name": fname.replace("_", " ").replace("-", " "),
                    "source": "nasa",
                    "type": "model",
                    "pack": pack,
                    "tags": list(dict.fromkeys(["nasa", "space"] + _tokenize(f"{pack} {fname}")))[:8],
                    "license": "Public Domain",
                })
    elif src == "kenney":
        for repo, pack_label in (
            ("KenneyNL/Starter-Kit-3D-Platformer", "Starter-Kit-3D-Platformer"),
            ("KenneyNL/Starter-Kit-City-Builder", "Starter-Kit-City-Builder"),
        ):
            tree = _safe_fetch_json(f"https://api.github.com/repos/{repo}/git/trees/main?recursive=1")
            for node in tree.get("tree", []):
                p = node.get("path", "")
                if p.lower().endswith(".glb"):
                    fname = Path(p).stem
                    items.append({
                        "id": re.sub(r"[^a-z0-9]+", "_", f"kenney_{pack_label}_{fname}".lower()).strip("_")[:64],
                        "remote_id": f"{repo}::{p}",
                        "name": fname.replace("_", " ").replace("-", " "),
                        "source": "kenney",
                        "type": "model",
                        "pack": pack_label,
                        "tags": list(dict.fromkeys(["kenney", "lowpoly"] + _tokenize(f"{pack_label} {fname}")))[:8],
                        "license": "CC0 / MIT",
                    })
    else:
        raise ValueError(f"Unknown cached-index source: {source}")

    INDEX_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(json.dumps(items, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    return items


def _search_ambientcg(query: str, asset_type: str = "", limit: int = 10) -> list[dict[str, Any]]:
    cap = max(1, min(int(limit), 25))
    q = urllib.parse.quote(query.strip())
    url = f"https://ambientcg.com/api/v2/full_json?q={q}&limit={cap}&include=downloadData"
    data = _safe_fetch_json(url)
    type_f = asset_type.strip().lower()
    hits: list[dict[str, Any]] = []
    for item in data.get("foundAssets", []):
        dtype = (item.get("dataType") or "").lower()
        if type_f and type_f not in dtype:
            continue
        zips = item.get("downloadFolders", {}).get("default", {}).get("downloadFiletypeCategories", {}).get("zip", {}).get("downloads", [])
        hits.append({
            "id": f"acg_{item.get('assetId', '').lower()}",
            "remote_id": item.get("assetId"),
            "name": item.get("assetId"),
            "source": "ambientcg",
            "type": dtype or "material",
            "pack": item.get("displayCategory", ""),
            "tags": [t.lower() for t in item.get("tags", [])[:8]],
            "license": "CC0",
            "resolutions": [d.get("attribute") for d in zips if d.get("attribute")][:6],
        })
        if len(hits) >= cap:
            break
    return hits


def _search_icosa(query: str, limit: int = 10) -> list[dict[str, Any]]:
    cap = max(1, min(int(limit), 25))
    q = urllib.parse.quote(query.strip())
    url = f"https://api.icosa.gallery/v1/assets?keywords={q}&pageSize={cap}&format=GLTF2"
    data = _safe_fetch_json(url)
    hits: list[dict[str, Any]] = []
    for item in data.get("assets", []):
        raw_name = item.get("name", "")
        slug = raw_name.split("/")[-1] if "/" in raw_name else raw_name
        lic_raw = item.get("license", "CREATIVE_COMMONS_BY")
        lic = "CC0" if "CC0" in lic_raw else "CC-BY-4.0"
        hits.append({
            "id": re.sub(r"[^a-z0-9_-]+", "_", f"icosa_{slug}".lower()).strip("_")[:64],
            "remote_id": slug,
            "name": item.get("displayName") or slug,
            "author": item.get("authorName") or "Unknown",
            "source": "icosa",
            "type": "model",
            "license": lic,
            "preview_url": (item.get("thumbnail") or {}).get("url", ""),
        })
        if len(hits) >= cap:
            break
    return hits


@mcp.tool()
def list_assets(category: str = "", format: str = "", tag: str = "") -> dict[str, Any]:
    """List local 3D assets registered in KURA's catalog, optionally filtered by category, format, or tag."""
    cat_f = category.strip().lower()
    fmt_f = format.strip().lower()
    tag_f = tag.strip().lower()
    assets = _load_catalog().get("assets", [])
    matched = []
    for a in assets:
        if cat_f and a.get("category", "").lower() != cat_f:
            continue
        if fmt_f and a.get("format", "").lower() != fmt_f:
            continue
        if tag_f and tag_f not in [t.lower() for t in a.get("tags", [])]:
            continue
        matched.append(a)
    return {"count": len(matched), "assets": matched}


@mcp.tool()
def list_sources() -> dict[str, Any]:
    """List all 8 registered free/open-license external 3D asset repositories and their local cache status."""
    sources = _load_sources()
    enriched: dict[str, Any] = {}
    for key, info in sources.items():
        cache_file = INDEX_CACHE_DIR / f"{key}.json"
        cached_count = 0
        if cache_file.exists():
            try:
                cached_count = len(json.loads(cache_file.read_text(encoding="utf-8")))
            except Exception:
                cached_count = 0
        enriched[key] = {**info, "cached_index_entries": cached_count}
    return {"count": len(enriched), "sources": enriched}


@mcp.tool()
def search_assets(query: str, include_cc0: bool = True, limit: int = 15) -> dict[str, Any]:
    """Search local KURA procedural/cached assets first, then any cached external repo indexes."""
    terms = [t for t in re.split(r"\s+", (query or "").strip().lower()) if t]
    cap = max(1, min(int(limit), 50))
    local_hits = []
    for a in _load_catalog().get("assets", []):
        hay = " ".join([
            a.get("id", ""),
            a.get("name", ""),
            a.get("category", ""),
            a.get("description", ""),
            " ".join(a.get("tags", [])),
        ]).lower()
        if all(t in hay for t in terms):
            local_hits.append(a)

    cc0_hits = []
    if include_cc0 and len(local_hits) < cap:
        rem = cap - len(local_hits)
        if not INDEX_CACHE_DIR.exists() or not any(INDEX_CACHE_DIR.glob("*.json")):
            for warm_src in ("polyhaven", "khronos"):
                try:
                    _get_source_index(warm_src)
                except Exception:
                    pass
        if INDEX_CACHE_DIR.exists():
            for cache_file in sorted(INDEX_CACHE_DIR.glob("*.json")):
                try:
                    entries = json.loads(cache_file.read_text(encoding="utf-8"))
                except Exception:
                    continue
                for item in entries:
                    hay = " ".join([
                        item.get("id", ""),
                        item.get("name", ""),
                        item.get("source", ""),
                        item.get("pack", ""),
                        " ".join(item.get("tags", [])),
                    ]).lower()
                    if all(t in hay for t in terms):
                        cc0_hits.append(item)
                        if len(cc0_hits) >= rem:
                            break
                if len(cc0_hits) >= rem:
                    break

    return {
        "query": query,
        "local_count": len(local_hits[:cap]),
        "local": local_hits[:cap],
        "cc0_count": len(cc0_hits),
        "cc0": cc0_hits,
        "hint": "Call search_online_assets(query, source='all') to search all 8 external repos (~148,500+ assets).",
    }


@mcp.tool()
def search_online_assets(query: str, source: str = "all", asset_type: str = "", limit: int = 10) -> dict[str, Any]:
    """Search live APIs (ambientCG, Icosa Gallery) and on-demand repo indexes (Poly Haven, Quaternius, ToxSam, NASA, Khronos, Kenney)."""
    src_f = source.strip().lower() or "all"
    type_f = asset_type.strip().lower()
    cap = max(1, min(int(limit), 30))
    terms = _tokenize(query)
    results: list[dict[str, Any]] = []
    warnings: list[str] = []

    live_targets = ["ambientcg", "icosa"] if src_f == "all" else ([src_f] if src_f in {"ambientcg", "icosa"} else [])
    index_targets = (
        ["khronos", "polyhaven", "quaternius", "toxsam", "nasa", "kenney"]
        if src_f == "all"
        else ([src_f] if src_f in {"polyhaven", "quaternius", "toxsam", "nasa", "khronos", "kenney"} else [])
    )
    if not live_targets and not index_targets:
        raise ValueError("source must be 'all' or one of: polyhaven, ambientcg, icosa, quaternius, toxsam, nasa, khronos, kenney")

    per_src_cap = max(2, cap // max(1, len(live_targets) + len(index_targets))) if src_f == "all" else cap

    for target in live_targets:
        try:
            if target == "ambientcg":
                results.extend(_search_ambientcg(query, asset_type=type_f, limit=per_src_cap))
            elif target == "icosa":
                if not type_f or type_f == "model":
                    results.extend(_search_icosa(query, limit=per_src_cap))
        except Exception as exc:
            warnings.append(f"{target}: {exc}")

    for target in index_targets:
        try:
            entries = _get_source_index(target)
            matched = 0
            for item in entries:
                if type_f and type_f not in item.get("type", "").lower():
                    continue
                hay = " ".join([
                    item.get("id", ""),
                    item.get("name", ""),
                    item.get("pack", ""),
                    " ".join(item.get("tags", [])),
                ]).lower()
                if all(t in hay for t in terms):
                    results.append(item)
                    matched += 1
                    if matched >= per_src_cap:
                        break
        except Exception as exc:
            warnings.append(f"{target}: {exc}")

    return {"query": query, "source": src_f, "count": len(results[:cap]), "results": results[:cap], "warnings": warnings}


@mcp.tool()
def get_asset(asset_id: str) -> dict[str, Any]:
    """Retrieve full metadata, absolute path, source code (if procedural .js), and usage snippet for a local asset."""
    cid = _validate_asset_id(asset_id)
    for a in _load_catalog().get("assets", []):
        if a.get("id") == cid:
            abs_path = (KURA_ROOT / a["path"]).resolve()
            out: dict[str, Any] = {"asset": a, "absolute_path": str(abs_path), "exists": abs_path.exists()}
            if abs_path.exists() and abs_path.suffix.lower() in {".js", ".ts", ".mjs"}:
                out["code"] = abs_path.read_text(encoding="utf-8", errors="replace")
                out["usage_snippet"] = f"import {{ buildAsset }} from './{a['path']}';\nconst obj = buildAsset(THREE);"
            elif abs_path.exists():
                out["usage_snippet"] = f"// Load '{a['path']}' via GLTFLoader or Blender bpy.ops.import_scene.gltf"
            return out
    raise ValueError(f"Asset '{cid}' not found in catalog.json")


@mcp.tool()
def save_asset(
    asset_id: str,
    name: str,
    category: str,
    format: str,
    description: str,
    tags: list[str] | str,
    code: str = "",
    source_file: str = "",
    license: str = "MIT",
    notes: str = "",
) -> dict[str, Any]:
    """Save a newly built procedural Three.js builder or 3D model file into KURA and register it in catalog.json."""
    cid = _validate_asset_id(asset_id)
    cat = _load_catalog()
    if any(a.get("id") == cid for a in cat.get("assets", [])):
        raise ValueError(f"Asset '{cid}' already exists. Use revise_asset('{cid}', ...) to update it.")

    fmt = format.strip().lower()
    if code.strip():
        PROCEDURAL_DIR.mkdir(parents=True, exist_ok=True)
        ext = ".js" if "js" in fmt or "esm" in fmt else ".py"
        rel_path = f"assets/procedural/{cid}{ext}"
        (KURA_ROOT / rel_path).write_text(code, encoding="utf-8")
    elif source_file.strip():
        src = Path(source_file).resolve()
        if not src.is_file():
            raise ValueError(f"source_file not found: {source_file}")
        MODELS_DIR.mkdir(parents=True, exist_ok=True)
        rel_path = f"assets/models/{cid}{src.suffix.lower()}"
        shutil.copy2(src, KURA_ROOT / rel_path)
    else:
        raise ValueError("Provide either 'code' or 'source_file'.")

    entry = {
        "id": cid,
        "name": name.strip(),
        "category": category.strip().lower(),
        "format": fmt,
        "path": rel_path,
        "version": "1.0.0",
        "license": license.strip(),
        "tags": _normalize_tags(tags),
        "description": description.strip(),
        "notes": notes.strip(),
        "revisions": [],
    }
    cat.setdefault("assets", []).append(entry)
    _save_catalog(cat)
    return {"status": "saved", "asset": entry}


@mcp.tool()
def revise_asset(
    asset_id: str,
    change_summary: str,
    code: str = "",
    source_file: str = "",
    bump: str = "minor",
) -> dict[str, Any]:
    """Revise an existing KURA asset when fixes are requested, bump semver, and persist revision history."""
    cid = _validate_asset_id(asset_id)
    cat = _load_catalog()
    for a in cat.get("assets", []):
        if a.get("id") == cid:
            target = KURA_ROOT / a["path"]
            target.parent.mkdir(parents=True, exist_ok=True)
            if code.strip():
                target.write_text(code, encoding="utf-8")
            elif source_file.strip():
                src = Path(source_file).resolve()
                if not src.is_file():
                    raise ValueError(f"source_file not found: {source_file}")
                shutil.copy2(src, target)
            else:
                raise ValueError("Provide updated 'code' or 'source_file'.")

            new_ver = _bump_semver(a.get("version", "1.0.0"), bump)
            a["version"] = new_ver
            a.setdefault("revisions", []).append({
                "version": new_ver,
                "date": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "summary": change_summary.strip(),
            })
            _save_catalog(cat)
            return {"status": "revised", "asset": a}
    raise ValueError(f"Asset '{cid}' not found.")


def _resolve_repo_path(source: str, remote_id: str) -> str:
    if "/" in remote_id or "::" in remote_id:
        return remote_id
    for item in _get_source_index(source):
        if item.get("id") == remote_id or item.get("remote_id") == remote_id:
            return item["remote_id"]
    raise ValueError(f"Asset '{remote_id}' not found in {source} index.")


@mcp.tool()
def fetch_cc0_asset(source: str, remote_id: str, asset_id: str = "", resolution: str = "1k") -> dict[str, Any]:
    """Download an asset from any of the 8 external KURA sources into gitignored assets/cc0_cache and register it locally."""
    src_name = source.strip().lower()
    cid = _validate_asset_id(asset_id or re.sub(r"[^a-z0-9_-]+", "_", remote_id.lower()).strip("_")[:64])
    cache_dir = CC0_CACHE_DIR / cid
    cache_dir.mkdir(parents=True, exist_ok=True)

    lic = "CC0"
    attribution = ""

    if src_name in {"quaternius", "toxsam", "nasa", "khronos", "kenney"}:
        resolved_id = _resolve_repo_path(src_name, remote_id)
        if src_name == "quaternius":
            raw_url = f"https://raw.githubusercontent.com/trebeljahr/quaternius-showcase/main/{urllib.parse.quote(resolved_id, safe='/')}"
            lic = "CC0 / MIT"
        elif src_name == "toxsam":
            raw_url = f"https://raw.githubusercontent.com/ToxSam/open-source-3D-assets/main/{urllib.parse.quote(resolved_id, safe='/')}"
            lic = "CC0"
        elif src_name == "nasa":
            raw_url = f"https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/{urllib.parse.quote(resolved_id, safe='/')}"
            lic = "Public Domain"
        elif src_name == "khronos":
            raw_url = f"https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/{urllib.parse.quote(resolved_id, safe='/')}"
            lic = "CC0 / Open Sample"
        else:  # kenney
            repo, path = resolved_id.split("::", 1)
            raw_url = f"https://raw.githubusercontent.com/{repo}/main/{urllib.parse.quote(path, safe='/')}"
            lic = "CC0 / MIT"
        ext = Path(resolved_id.split("::")[-1]).suffix.lower() or ".glb"
        out_file = cache_dir / f"{cid}{ext}"
        out_file.write_bytes(_safe_fetch_bytes(raw_url))
        rel_path = f"assets/cc0_cache/{cid}/{cid}{ext}"
        fmt = ext.lstrip(".")
        cat_name = f"external-{fmt}"
        desc = f"{lic} {fmt.upper()} from {src_name} ({resolved_id})"

    elif src_name == "polyhaven":
        files_json = _safe_fetch_json(f"https://api.polyhaven.com/files/{urllib.parse.quote(remote_id)}")
        if "gltf" in files_json:
            res_map = files_json["gltf"]
            res_key = resolution if resolution in res_map else next(iter(res_map))
            gltf_info = res_map[res_key]["gltf"]
            out_file = cache_dir / f"{cid}.gltf"
            out_file.write_bytes(_safe_fetch_bytes(gltf_info["url"]))
            for rel_dep, dep_info in gltf_info.get("include", {}).items():
                dep_path = (cache_dir / rel_dep).resolve()
                if cache_dir.resolve() not in dep_path.parents:
                    raise ValueError("Unsafe dependency path")
                dep_path.parent.mkdir(parents=True, exist_ok=True)
                dep_path.write_bytes(_safe_fetch_bytes(dep_info["url"]))
            rel_path = f"assets/cc0_cache/{cid}/{cid}.gltf"
            fmt, cat_name, desc = "gltf", "cc0-model", f"CC0 glTF ({res_key}) from Poly Haven"
        elif "hdri" in files_json:
            res_map = files_json["hdri"]
            res_key = resolution if resolution in res_map else next(iter(res_map))
            hdr_info = res_map[res_key].get("hdr") or next(iter(res_map[res_key].values()))
            out_file = cache_dir / f"{cid}.hdr"
            out_file.write_bytes(_safe_fetch_bytes(hdr_info["url"]))
            rel_path = f"assets/cc0_cache/{cid}/{cid}.hdr"
            fmt, cat_name, desc = "hdr", "hdri", f"CC0 HDRI ({res_key}) from Poly Haven"
        else:
            map_key = next(iter(files_json))
            res_map = files_json[map_key]
            res_key = resolution if resolution in res_map else next(iter(res_map))
            fmt_key = next(iter(res_map[res_key]))
            info = res_map[res_key][fmt_key]
            ext = f".{fmt_key}" if not fmt_key.startswith(".") else fmt_key
            out_file = cache_dir / f"{cid}_{map_key}{ext}"
            out_file.write_bytes(_safe_fetch_bytes(info["url"]))
            rel_path = f"assets/cc0_cache/{cid}/{out_file.name}"
            fmt, cat_name, desc = fmt_key, "cc0-texture", f"CC0 texture ({map_key}, {res_key}) from Poly Haven"

    elif src_name == "ambientcg":
        data = _safe_fetch_json(f"https://ambientcg.com/api/v2/full_json?id={urllib.parse.quote(remote_id)}&include=downloadData")
        assets = data.get("foundAssets", [])
        if not assets:
            raise ValueError(f"ambientCG asset '{remote_id}' not found")
        zips = assets[0].get("downloadFolders", {}).get("default", {}).get("downloadFiletypeCategories", {}).get("zip", {}).get("downloads", [])
        if not zips:
            raise ValueError(f"No zip downloads available for ambientCG '{remote_id}'")
        res_upper = resolution.upper()
        chosen = next((z for z in zips if res_upper in (z.get("attribute") or "").upper()), zips[0])
        extracted = _safe_extract_zip(_safe_fetch_bytes(chosen["downloadLink"], timeout=60), cache_dir)
        primary = next((f for f in extracted if f.lower().endswith((".glb", ".gltf", ".hdr", ".exr", ".png", ".jpg"))), extracted[0])
        rel_path = f"assets/cc0_cache/{cid}/{primary}"
        fmt = Path(primary).suffix.lstrip(".").lower() or "zip"
        cat_name = "cc0-material"
        desc = f"CC0 {assets[0].get('dataType', 'material')} ({chosen.get('attribute', '')}) from ambientCG"

    elif src_name == "icosa":
        slug = remote_id.split("/")[-1]
        info = _safe_fetch_json(f"https://api.icosa.gallery/v1/assets/{urllib.parse.quote(slug)}")
        author = info.get("authorName") or "Unknown"
        lic_raw = info.get("license", "CREATIVE_COMMONS_BY")
        lic = "CC0" if "CC0" in lic_raw else "CC-BY-4.0"
        attribution = f"Author: {author} via Icosa Gallery"
        formats = info.get("formats", [])
        chosen_fmt = next((f for f in formats if f.get("formatType") in {"GLTF2", "GLB"}), formats[0] if formats else None)
        if not chosen_fmt or not chosen_fmt.get("root", {}).get("url"):
            raise ValueError(f"No GLTF2/GLB format available for Icosa asset '{slug}'")
        root_url = chosen_fmt["root"]["url"]
        ext = Path(urllib.parse.urlparse(root_url).path).suffix.lower() or ".gltf"
        out_file = cache_dir / f"{cid}{ext}"
        out_file.write_bytes(_safe_fetch_bytes(root_url, timeout=60))
        for res_item in chosen_fmt.get("resources", []):
            rpath = res_item.get("relativePath") or Path(urllib.parse.urlparse(res_item["url"]).path).name
            dep_path = (cache_dir / rpath).resolve()
            if cache_dir.resolve() not in dep_path.parents:
                raise ValueError("Unsafe Icosa resource path")
            dep_path.parent.mkdir(parents=True, exist_ok=True)
            dep_path.write_bytes(_safe_fetch_bytes(res_item["url"], timeout=60))
        rel_path = f"assets/cc0_cache/{cid}/{cid}{ext}"
        fmt = ext.lstrip(".")
        cat_name = "external-model"
        desc = f"{lic} {fmt.upper()} '{info.get('displayName', slug)}' ({attribution})"

    else:
        raise ValueError("source must be one of: polyhaven, ambientcg, icosa, quaternius, toxsam, nasa, khronos, kenney")

    cat = _load_catalog()
    cat["assets"] = [a for a in cat.get("assets", []) if a.get("id") != cid]
    entry: dict[str, Any] = {
        "id": cid,
        "name": remote_id,
        "category": cat_name,
        "format": fmt,
        "path": rel_path,
        "version": "1.0.0",
        "license": lic,
        "tags": [src_name, fmt],
        "description": desc,
        "revisions": [],
    }
    if attribution:
        entry["attribution"] = attribution
    cat["assets"].append(entry)
    _save_catalog(cat)
    return {"status": "fetched", "asset": entry}


@mcp.tool()
def delete_asset(asset_id: str) -> dict[str, Any]:
    """Remove an asset from KURA catalog.json and delete its file from disk."""
    cid = _validate_asset_id(asset_id)
    cat = _load_catalog()
    kept, removed = [], None
    for a in cat.get("assets", []):
        if a.get("id") == cid:
            removed = a
        else:
            kept.append(a)
    if removed is None:
        raise ValueError(f"Asset '{cid}' not found.")
    target = (KURA_ROOT / removed["path"]).resolve()
    if target.exists() and target.is_file():
        target.unlink()
        if CC0_CACHE_DIR.resolve() in target.parents:
            parent = target.parent
            if parent != CC0_CACHE_DIR.resolve() and parent.exists() and not any(parent.iterdir()):
                parent.rmdir()
    cat["assets"] = kept
    _save_catalog(cat)
    return {"status": "deleted", "asset_id": cid}


@mcp.tool()
def vault_stats() -> dict[str, Any]:
    """Return local vault counts, pure-text procedural KB, registered external repos, and path health."""
    cat = _load_catalog()
    assets = cat.get("assets", [])
    missing = [a["id"] for a in assets if not (KURA_ROOT / a["path"]).exists()]
    proc_bytes = sum(p.stat().st_size for p in PROCEDURAL_DIR.glob("*") if p.is_file()) if PROCEDURAL_DIR.exists() else 0
    sources = _load_sources()
    cached_entries = 0
    if INDEX_CACHE_DIR.exists():
        for cf in INDEX_CACHE_DIR.glob("*.json"):
            try:
                cached_entries += len(json.loads(cf.read_text(encoding="utf-8")))
            except Exception:
                pass
    return {
        "vault": "KURA",
        "version": cat.get("version", "2.0.0"),
        "local_assets": len(assets),
        "procedural_text_kb": round(proc_bytes / 1024.0, 2),
        "external_sources_count": len(sources),
        "external_sources": list(sources.keys()),
        "cached_index_entries": cached_entries,
        "missing_files": missing,
        "healthy": len(missing) == 0,
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")

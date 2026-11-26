#!/usr/bin/env python3
"""
KURA MCP Server — 3D Asset Vault & CC0 Indexer
Tools for picking, searching, saving, revising, and caching 3D assets for Three.js/Remotion/Blender.
"""

from __future__ import annotations

import json
import re
import shutil
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

KURA_ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = KURA_ROOT / "registry" / "catalog.json"
CC0_INDEX_PATH = KURA_ROOT / "registry" / "cc0_index.json"
PROCEDURAL_DIR = KURA_ROOT / "assets" / "procedural"
MODELS_DIR = KURA_ROOT / "assets" / "models"
CC0_CACHE_DIR = KURA_ROOT / "assets" / "cc0_cache"

ASSET_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{1,63}$")
ALLOWED_REMOTE_HOSTS = {"api.polyhaven.com", "dl.polyhaven.org", "raw.githubusercontent.com"}

mcp = FastMCP("kura")


def _validate_asset_id(asset_id: str) -> str:
    clean = (asset_id or "").strip().lower()
    if not ASSET_ID_RE.match(clean):
        raise ValueError("Invalid asset_id: use 2-64 lowercase chars [a-z0-9_-] starting with [a-z0-9].")
    return clean


def _load_catalog() -> dict[str, Any]:
    if not CATALOG_PATH.exists():
        return {"vault_name": "KURA", "version": "1.0.0", "assets": [], "external_sources": {}}
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def _save_catalog(data: dict[str, Any]) -> None:
    CATALOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CATALOG_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _load_cc0_index() -> list[dict[str, Any]]:
    if not CC0_INDEX_PATH.exists():
        return []
    data = json.loads(CC0_INDEX_PATH.read_text(encoding="utf-8"))
    return data.get("items", [])


def _safe_fetch_bytes(url: str, timeout: int = 30) -> bytes:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_REMOTE_HOSTS:
        raise ValueError(f"Blocked remote URL host: {parsed.hostname}")
    req = urllib.request.Request(url, headers={"User-Agent": "Kura3DVault/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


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
def search_assets(query: str, include_cc0: bool = True, limit: int = 15) -> dict[str, Any]:
    """Search local KURA assets first, then optionally search the 2,500+ CC0 Poly Haven & ToxSam index."""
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
        for item in _load_cc0_index():
            hay = " ".join([
                item.get("id", ""),
                item.get("name", ""),
                item.get("project", ""),
                " ".join(item.get("categories", [])),
                " ".join(item.get("tags", [])),
            ]).lower()
            if all(t in hay for t in terms):
                cc0_hits.append(item)
                if len(cc0_hits) >= rem:
                    break

    return {"query": query, "local_count": len(local_hits[:cap]), "local": local_hits[:cap], "cc0_count": len(cc0_hits), "cc0": cc0_hits}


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


@mcp.tool()
def fetch_cc0_asset(source: str, remote_id: str, asset_id: str = "", resolution: str = "1k") -> dict[str, Any]:
    """Download a verified CC0 model/HDRI from Poly Haven or ToxSam into assets/cc0_cache and register it locally."""
    src_name = source.strip().lower()
    cid = _validate_asset_id(asset_id or re.sub(r"[^a-z0-9_-]+", "_", remote_id.lower()).strip("_"))
    cache_dir = CC0_CACHE_DIR / cid
    cache_dir.mkdir(parents=True, exist_ok=True)

    if src_name == "toxsam":
        matches = [x for x in _load_cc0_index() if x.get("source") == "toxsam" and x.get("id") == remote_id]
        if not matches:
            raise ValueError(f"ToxSam CC0 asset '{remote_id}' not found in cc0_index.json")
        item = matches[0]
        if item.get("license") != "CC0":
            raise ValueError("Only CC0 assets may be fetched.")
        data = _safe_fetch_bytes(item["url"])
        out_file = cache_dir / f"{cid}.glb"
        out_file.write_bytes(data)
        rel_path = f"assets/cc0_cache/{cid}/{cid}.glb"
        fmt, cat_name, desc = "glb", "cc0-model", f"CC0 GLB from ToxSam ({item.get('project', '')})"
    elif src_name == "polyhaven":
        files_json = json.loads(_safe_fetch_bytes(f"https://api.polyhaven.com/files/{urllib.parse.quote(remote_id)}").decode("utf-8"))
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
            raise ValueError(f"Unsupported Poly Haven asset formats for '{remote_id}'")
    else:
        raise ValueError("source must be 'toxsam' or 'polyhaven'")

    cat = _load_catalog()
    cat["assets"] = [a for a in cat.get("assets", []) if a.get("id") != cid]
    entry = {
        "id": cid,
        "name": remote_id,
        "category": cat_name,
        "format": fmt,
        "path": rel_path,
        "version": "1.0.0",
        "license": "CC0",
        "tags": ["cc0", src_name, fmt],
        "description": desc,
        "revisions": [],
    }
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
    cat["assets"] = kept
    _save_catalog(cat)
    return {"status": "deleted", "asset_id": cid}


@mcp.tool()
def vault_stats() -> dict[str, Any]:
    """Return local vault counts, CC0 index count, and verify all registered local paths exist."""
    assets = _load_catalog().get("assets", [])
    missing = [a["id"] for a in assets if not (KURA_ROOT / a["path"]).exists()]
    return {
        "vault": "KURA",
        "local_assets": len(assets),
        "cc0_indexed": len(_load_cc0_index()),
        "missing_files": missing,
        "healthy": len(missing) == 0,
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")

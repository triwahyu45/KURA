import io
import sys
import tempfile
import zipfile
from pathlib import Path

KURA_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KURA_ROOT / "mcp"))

import server  # noqa: E402


def main():
    stats = server.vault_stats()
    print("vault_stats:", stats)
    assert stats["healthy"], f"Missing files: {stats['missing_files']}"
    assert stats["local_assets"] >= 8
    assert stats["external_sources_count"] == 8
    assert stats["procedural_text_kb"] < 100

    sources = server.list_sources()
    assert sources["count"] == 8
    for expected_src in ["polyhaven", "ambientcg", "icosa", "quaternius", "toxsam", "nasa", "khronos", "kenney"]:
        assert expected_src in sources["sources"], f"Missing source: {expected_src}"

    listed = server.list_assets(category="robotics")
    assert listed["count"] >= 2

    res_local = server.search_assets("workbench", include_cc0=False)
    assert res_local["local_count"] >= 1

    got = server.get_asset("imu_pcb_module")
    assert got["exists"] and "buildAsset" in got["code"]

    # Live search checks across ambientCG, Icosa Gallery, and Khronos
    acg = server.search_online_assets("wood", source="ambientcg", limit=3)
    assert acg["count"] >= 1, f"ambientCG returned 0: {acg}"

    icosa = server.search_online_assets("robot", source="icosa", limit=3)
    assert icosa["count"] >= 1, f"Icosa returned 0: {icosa}"

    khronos = server.search_online_assets("helmet", source="khronos", limit=3)
    assert khronos["count"] >= 1, f"Khronos returned 0: {khronos}"

    # Host-allowlist & HTTPS-only security checks
    for bad_url in ("https://evil.example.com/x.glb", "http://api.polyhaven.com/assets"):
        try:
            server._safe_fetch_bytes(bad_url)
            raise AssertionError(f"Should have blocked URL: {bad_url}")
        except ValueError:
            pass

    # Zip-Slip guard check
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("../escape.txt", "pwned")
    with tempfile.TemporaryDirectory() as td:
        try:
            server._safe_extract_zip(buf.getvalue(), Path(td))
            raise AssertionError("Should have rejected Zip-Slip archive")
        except ValueError:
            pass

    # Roundtrip save -> revise -> delete
    tid = "test_temp_cube"
    try:
        server.delete_asset(tid)
    except Exception:
        pass

    saved = server.save_asset(
        asset_id=tid,
        name="Test Temp Cube",
        category="test",
        format="threejs-esm",
        description="Temp test asset",
        tags="test,cube",
        code="export function buildAsset(THREE){ return new THREE.Group(); }\n",
    )
    assert saved["asset"]["version"] == "1.0.0"

    revised = server.revise_asset(
        asset_id=tid,
        change_summary="Add mesh color",
        code="export function buildAsset(THREE){ const g = new THREE.Group(); return g; }\n",
    )
    assert revised["asset"]["version"] == "1.1.0"
    assert len(revised["asset"]["revisions"]) == 1

    deleted = server.delete_asset(tid)
    assert deleted["status"] == "deleted"

    # Verify all 10 FastMCP tools are registered
    tools = [t.name for t in server.mcp._tool_manager.list_tools()]
    for expected in [
        "list_assets",
        "list_sources",
        "search_assets",
        "search_online_assets",
        "get_asset",
        "save_asset",
        "revise_asset",
        "fetch_cc0_asset",
        "delete_asset",
        "vault_stats",
    ]:
        assert expected in tools, f"Missing MCP tool: {expected}"

    print("ALL KURA v2.0 MCP TESTS PASSED! Tools:", tools)


if __name__ == "__main__":
    main()

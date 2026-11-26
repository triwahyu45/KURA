import sys
from pathlib import Path

KURA_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KURA_ROOT / "mcp"))

import server  # noqa: E402


def main():
    stats = server.vault_stats()
    print("vault_stats:", stats)
    assert stats["healthy"], f"Missing files: {stats['missing_files']}"
    assert stats["local_assets"] >= 8
    assert stats["cc0_indexed"] > 1500

    listed = server.list_assets(category="robotics")
    assert listed["count"] >= 2

    res_local = server.search_assets("workbench", include_cc0=False)
    assert res_local["local_count"] >= 1

    res_cc0 = server.search_assets("chair", include_cc0=True, limit=5)
    assert res_cc0["cc0_count"] >= 1

    got = server.get_asset("imu_pcb_module")
    assert got["exists"] and "buildAsset" in got["code"]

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

    # Verify FastMCP tool registration
    tools = [t.name for t in server.mcp._tool_manager.list_tools()]
    for expected in ["list_assets", "search_assets", "get_asset", "save_asset", "revise_asset", "fetch_cc0_asset", "delete_asset", "vault_stats"]:
        assert expected in tools, f"Missing MCP tool: {expected}"

    print("ALL KURA MCP TESTS PASSED! Tools:", tools)


if __name__ == "__main__":
    main()

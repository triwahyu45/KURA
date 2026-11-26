# KURA — 3D Asset Vault & MCP Server

AI Agent Skill & local MCP server for **Antigravity**, **Claude Code**, and **OpenAI Codex**. Provides reusable Three.js ESM procedural 3D builders, a searchable 2,500+ CC0 3D model/HDRI index (Poly Haven + ToxSam), and automatic versioned persistence (`save_asset` / `revise_asset`).

---

## Quick Install (Claude Code / Codex / Antigravity)

Clone this skill into your agent's global or project skills directory:

| Agent | Global Install Path | Project-Local Path |
| :--- | :--- | :--- |
| **Antigravity** | Global Antigravity skills dir | `.agents/skills/KURA` |
| **Claude Code** | `~/.claude/skills/KURA` | `.claude/skills/KURA` |
| **OpenAI Codex** | `~/.codex/skills/KURA` | `.agents/skills/KURA` |

```bash
# Example (Antigravity / Claude Code / Codex — pick your path):
git clone https://github.com/triwahyu45/KURA.git ~/.claude/skills/KURA
```

---

## Requirements & Dependencies (For Agents)

- **Runtime / Tools**: **Python 3.10+** with `mcp` (`FastMCP`)
- **MCP Server**: `kura` (`python mcp/server.py`, stdio transport)
- **Related Skills**: Pairs with [`STUDIO`](https://github.com/triwahyu45/STUDIO) (Three.js/Remotion), [`ATELIER`](https://github.com/triwahyu45/ATELIER) (Blender PBR), [`FORGE`](https://github.com/triwahyu45/FORGE) (CAD), & [`TITAN`](https://github.com/triwahyu45/TITAN)
- **API Keys / Secrets**: None (100% local + free CC0 Poly Haven / GitHub raw URLs)

```json
{
  "mcpServers": {
    "kura": {
      "command": "python",
      "args": ["<path-to-KURA>/mcp/server.py"]
    }
  }
}
```

---

## Included Files

- `SKILL.md` — Pick → Build-if-Missing → Revise-and-Persist workflow
- `mcp/server.py` — `FastMCP("kura")` server (`list_assets`, `search_assets`, `get_asset`, `save_asset`, `revise_asset`, `fetch_cc0_asset`, `delete_asset`, `vault_stats`)
- `registry/catalog.json` — Local versioned 3D asset manifest
- `registry/cc0_index.json` — Searchable 2,500+ CC0 Poly Haven & ToxSam 3D/HDRI index
- `assets/procedural/` — 8 built-in MIT Three.js ESM 3D builders
- `tests/test_kura_mcp.py` — End-to-end MCP tool & catalog test suite

## When to Trigger / Search Keywords

`kura`, `3d assets`, `threejs models`, `glb`, `gltf`, `cc0`, `polyhaven`, `procedural 3d`, `asset vault`, `mcp`

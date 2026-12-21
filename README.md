# KURA — Zero-Bloat 3D Asset Vault & MCP Server

![KURA preview](social-preview.jpg)

AI Agent Skill & local MCP server (`kura`) for **Antigravity**, **Claude Code**, and **OpenAI Codex**. Stores **pure-text Three.js ESM procedural builders** (~1–3 KB each) and connects on demand to **8 verified free/open-license 3D asset repositories** (~148,500+ models, HDRIs, and PBR materials) without bloating the repository.

---

## Quick Install (Claude Code / Codex / Antigravity)

| Agent | Global Install Path | Project-Local Path |
| :--- | :--- | :--- |
| **Antigravity** | Global Antigravity skills dir | `.agents/skills/KURA` |
| **Claude Code** | `~/.claude/skills/KURA` | `.claude/skills/KURA` |
| **OpenAI Codex** | `~/.codex/skills/KURA` | `.agents/skills/KURA` |

```bash
git clone https://github.com/triwahyu45/KURA.git ~/.claude/skills/KURA
```

---

## Requirements & Dependencies

- **Runtime**: **Python 3.10+** with `mcp` (`FastMCP`)
- **MCP Server**: `kura` (`python mcp/server.py`, stdio transport)
- **Related Skills**: Pairs with [`STUDIO`](https://github.com/triwahyu45/STUDIO) (Three.js/Remotion), [`ATELIER`](https://github.com/triwahyu45/ATELIER) (Blender PBR), [`FORGE`](https://github.com/triwahyu45/FORGE) (CAD), & [`TITAN`](https://github.com/triwahyu45/TITAN)
- **API Keys / Secrets**: None (100% zero-key public APIs & GitHub raw URLs; downloaded binaries stay in gitignored `assets/cc0_cache/`)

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

- `SKILL.md` — Pick → Build-if-Missing → Revise-and-Persist workflow & 8-repo table
- `mcp/server.py` — `FastMCP("kura")` server (`list_assets`, `list_sources`, `search_assets`, `search_online_assets`, `get_asset`, `save_asset`, `revise_asset`, `fetch_cc0_asset`, `delete_asset`, `vault_stats`)
- `registry/catalog.json` — Local versioned 3D asset manifest
- `registry/sources.json` — Registry of 8 external 3D repos/APIs (`polyhaven`, `ambientcg`, `icosa`, `quaternius`, `toxsam`, `nasa`, `khronos`, `kenney`)
- `assets/procedural/` — 8 built-in MIT pure-text Three.js ESM 3D builders (~15 KB total)
- `tests/test_kura_mcp.py` — End-to-end MCP tool, security allowlist, Zip-Slip, & catalog test suite

## Optional support

ARSENAL skills are free and open source under the MIT License. If you'd like to support maintenance, use [Trakteer](https://trakteer.id/triwahyu45) or [Saweria](https://saweria.co/triwahyu45).

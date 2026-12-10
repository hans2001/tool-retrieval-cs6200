"""Convert the raw MCP-Zero MCP-tools dump into a small corpus file plus an embedding matrix.

Input:  data/raw/mcp_tools_with_embedding.json  (308 servers, 2,797 tools, 333 MB)
Output: data/corpus.jsonl          one tool per line, no embeddings
        data/tool_embeddings.npy   float32 [n_tools, 3072], row i = line i of corpus.jsonl
"""
import json
import pathlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "mcp_tools_with_embedding.json"
CORPUS = ROOT / "data" / "corpus.jsonl"
EMB = ROOT / "data" / "tool_embeddings.npy"


def main():
    servers = json.loads(RAW.read_text(encoding="utf-8"))
    rows, vecs = [], []
    for si, server in enumerate(servers):
        for ti, tool in enumerate(server.get("tools") or []):
            desc = (tool.get("description") or "").strip()
            rows.append({
                # stable id: tool names repeat across servers (e.g. 12 tools named "search")
                "id": f"s{si:03d}_t{ti:02d}",
                "server": server["name"],
                "server_summary": (server.get("summary") or "").strip(),
                "tool": tool["name"],
                "description": desc,
                "parameters": tool.get("parameter") or {},
                # tool descriptions are short (median 7 words) and ambiguous without
                # the server name, so the indexed text includes it
                "text": f"{server['name']}: {tool['name']}. {desc}",
            })
            vecs.append(tool["description_embedding"])

    with CORPUS.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    np.save(EMB, np.asarray(vecs, dtype=np.float32))
    print(f"{len(servers)} servers, {len(rows)} tools -> {CORPUS.name}, {EMB.name} {np.shape(vecs)}")


if __name__ == "__main__":
    main()

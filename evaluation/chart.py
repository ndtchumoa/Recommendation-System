"""Render a GitHub-compatible SVG from saved metrics."""
import json
from pathlib import Path

root = Path(__file__).resolve().parent
report = json.loads((root / "results.json").read_text(encoding="utf8"))
rows = sorted((r for r in report["results"] if r["split"] == "test"),
              key=lambda r: -r["ndcg"])
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="262" viewBox="0 0 900 262">',
       '<rect width="900" height="262" rx="14" fill="#112238"/>',
       '<g fill="#f1f5f9" font-family="Arial, sans-serif" font-size="17">',
       '<text x="26" y="38" font-size="22" font-weight="bold">NDCG@10 trên tập kiểm tra</text>',
       f'<text x="874" y="38" text-anchor="end" fill="#adc3d9">{report["data"]["evaluated_users"]:,} người dùng</text>']
for j, row in enumerate(rows):
    y = 79 + j*55
    length = 544 * row["ndcg"] / rows[0]["ndcg"] if rows[0]["ndcg"] else 0
    color = "#56dbbf" if row["model"] == "Item-based CF" else "#91baff"
    svg += [f'<text x="26" y="{y+17}">{row["model"]}</text>',
            f'<rect x="192" y="{y}" width="{length:.2f}" height="21" rx="4" fill="{color}"/>',
            f'<text x="874" y="{y+17}" text-anchor="end">{row["ndcg"]:.6f}</text>']
svg += ['<text x="26" y="242" font-size="14" fill="#adc3d9">Dữ liệu mô phỏng · Điểm càng cao, sản phẩm đã mua càng gần đầu danh sách.</text>',
        '</g></svg>']
(root / "ranking.svg").write_text("\n".join(svg) + "\n", encoding="utf8")

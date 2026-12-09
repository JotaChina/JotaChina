import json
from collections import Counter
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape

USER = "JotaChina"
BASE = "https://api.github.com"
OUT = Path("assets")
EXCLUDED = {"Rich Text Format", "Markdown", "Text", "TeX", "BibTeX", "reStructuredText", "AsciiDoc", "CSV", "JSON", "YAML", "XML", "SVG"}
COLORS = ["#f2a7c3", "#cf83a3", "#ad6585", "#85465f", "#70465a", "#583849"]

def get(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "JotaChina-profile-stats"}
    with urlopen(Request(BASE + path, headers=headers), timeout=30) as response:
        return json.load(response)

def main():
    repos = []
    page = 1
    while True:
        batch = get(f"/users/{USER}/repos?type=owner&per_page=100&page={page}")
        repos.extend(r for r in batch if not r["fork"] and not r["private"])
        if len(batch) < 100:
            break
        page += 1
    langs = Counter()
    for repo in repos:
        langs.update({name: size for name, size in get(f"/repos/{USER}/{quote(repo['name'], safe='')}/languages").items() if name not in EXCLUDED and size > 0})
    total = sum(langs.values())
    rows = langs.most_common(5)
    other = total - sum(size for _, size in rows)
    if other:
        rows.append(("Outras", other))
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 260" width="600" height="260" role="img" aria-labelledby="title">', '<title id="title">Linguagens utilizadas</title>', '<rect x=".5" y=".5" width="599" height="259" rx="12" fill="#0d0d0d" stroke="#553b47"/>', '<g font-family="system-ui,sans-serif"><text x="24" y="32" fill="#f2a7c3" font-size="19" font-weight="bold">Linguagens utilizadas</text>']
    if total:
        x = 24
        for i, (name, size) in enumerate(rows):
            width = 552 * size / total
            parts.append(f'<rect x="{x:.3f}" y="49" width="{width:.3f}" height="12" fill="{COLORS[i]}"/>')
            x += width
            y = 84 + i * 24
            parts.append(f'<circle cx="30" cy="{y-4}" r="5" fill="{COLORS[i]}"/><text x="44" y="{y}" font-size="14" fill="#eeeeee">{escape(name)}</text><text x="576" y="{y}" text-anchor="end" font-size="14" fill="#f2a7c3">{size/total:.1%}</text>')
    else:
        parts.append('<text x="24" y="84" fill="#eeeeee">Sem dados públicos</text>')
    parts.append('<text x="24" y="244" font-size="11" fill="#b3b3b3">Bytes nos repositórios públicos próprios · documentação excluída</text></g></svg>')
    OUT.mkdir(exist_ok=True)
    (OUT / "languages.svg").write_text("\n".join(parts) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()

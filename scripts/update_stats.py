import json
import os
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape
from datetime import datetime, timezone

USER = "JotaChina"
BASE = "https://api.github.com"
OUT = Path("assets")
OUT.mkdir(exist_ok=True)

def get(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "JotaChina-profile-stats"}
    with urlopen(Request(BASE + path, headers=headers), timeout=30) as response:
        return json.load(response)

def card(title, rows, footer):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 240" width="420" height="240" role="img">', '<rect width="419" height="239" x=".5" y=".5" rx="12" fill="#0d0d0d" stroke="#363636"/>', '<g font-family="system-ui, sans-serif">', f'<title>{escape(title)}</title><text x="22" y="34" fill="#f2a7c3" font-size="19" font-weight="bold">{escape(title)}</text>']
    for i, (label, value) in enumerate(rows):
        y = 65 + i * 28
        parts.append(f'<text x="22" y="{y}" fill="#eeeeee" font-size="14">{escape(str(label))}</text><text x="398" y="{y}" text-anchor="end" fill="#f2a7c3" font-size="14" font-weight="bold">{escape(str(value))}</text>')
    parts.append(f'<text x="22" y="223" fill="#aaaaaa" font-size="11">{escape(footer)}</text></g></svg>')
    return "\n".join(parts) + "\n"

def main():
    profile = get(f"/users/{USER}")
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
        langs.update(get(f"/repos/{USER}/{repo['name']}/languages"))
    total = sum(langs.values())
    date = datetime.now(timezone.utc).strftime("%d/%m/%Y")
    stats = card("GitHub — atividade pública", [("Repositórios públicos próprios", len(repos)), ("Estrelas recebidas", sum(r["stargazers_count"] for r in repos)), ("Forks recebidos", sum(r["forks_count"] for r in repos)), ("Seguidores", profile["followers"])], "Atualizado em " + date + " (UTC)")
    languages = card("Linguagens", [(name, f"{size / total:.1%}") for name, size in langs.most_common(5)] if total else [("Sem dados", "—")], "Bytes de código nos repositórios públicos próprios")
    (OUT / "stats.svg").write_text(stats, encoding="utf-8")
    (OUT / "languages.svg").write_text(languages, encoding="utf-8")

if __name__ == "__main__":
    main()

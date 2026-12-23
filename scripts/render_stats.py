"""Generate self-contained GitHub cards from public merged-PR search results."""
import collections
import datetime
import html
import json
import os
import pathlib
import sys
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
QUERY = "is:pr is:public is:merged author:birnayt"

def query():
    results = []
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN required for API-backed refresh")
    for page in range(1, 11):
        params = urllib.parse.urlencode({"q": QUERY, "per_page": 100, "page": page})
        req = urllib.request.Request("https://api.github.com/search/issues?" + params, headers={
            "Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "birnayt-profile",
        })
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = json.load(resp)
        if body.get("incomplete_results") or body["total_count"] > 1000:
            raise RuntimeError("GitHub search incomplete; preserving last verified snapshot")
        results.extend({"repo": item["repository_url"].split("/repos/",1)[1], "url": item["html_url"]} for item in body["items"])
        if len(results) >= body["total_count"]:
            if len({x["url"] for x in results}) != body["total_count"]:
                raise RuntimeError("Inconsistent pagination; refusing to publish")
            return results
    raise RuntimeError("Search pagination exceeded")

def escaped(x):
    return html.escape(str(x), quote=True)

PALETTES = {
    "dark": ("#0c1826", "#101f30", "#27415d", "#e7f0ff", "#9eb5cf", "#78b8ff", "#233b55"),
    "light": ("#f5f9ff", "#ffffff", "#d0deef", "#15314d", "#51677f", "#245a98", "#e4edf7"),
}

def text(x, y, value, size, color, weight=400, mono=False):
    family = "ui-monospace, SFMono-Regular, Consolas, monospace" if mono else "system-ui, -apple-system, Segoe UI, sans-serif"
    return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" fill="{color}" font-weight="{weight}">{escaped(value)}</text>'

def svg(height, palette, contents, title):
    bg, card, border, fg, muted, accent, track = palette
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{height}" viewBox="0 0 760 {height}" role="img" aria-label="{escaped(title)}">'
            f'<rect x="1" y="1" width="758" height="{height-2}" rx="14" fill="{bg}" stroke="{border}"/>' + "".join(contents) + "</svg>\n")

def render(rows):
    counts = collections.Counter(x["repo"] for x in rows)
    top = sorted(counts.items(), key=lambda p:(-p[1], p[0]))[:5]
    date = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    for mode, palette in PALETTES.items():
        bg, card, border, fg, muted, accent, track = palette
        content = [text(24,30,"PUBLIC CONTRIBUTIONS",15,accent,650,True),
                   text(24,53,"Merged pull requests across open-source repositories",15,muted)]
        metrics = [(len(rows),"Merged PRs"),(len(counts),"Repositories"),(sum(v for k,v in counts.items() if k.startswith("openevidence/")),"OpenEvidence PRs")]
        for i,(n,label) in enumerate(metrics):
            x=24+i*240
            content.append(f'<rect x="{x}" y="73" width="232" height="90" rx="9" fill="{card}" stroke="{border}"/>')
            content.extend([text(x+15,112,n,33,fg,650),text(x+15,141,label,15,muted,500)])
        content.append(text(24,187,"SOURCE: GITHUB PUBLIC MERGED PR SEARCH  /  "+date,11,muted,400,True))
        (ASSETS/f"activity-{mode}.svg").write_text(svg(204,palette,content,f"{len(rows)} public merged PRs in {len(counts)} repositories"), encoding="utf-8")
        content = [text(24,31,"TOP CONTRIBUTIONS",15,accent,650,True),text(24,53,"Repositories ranked by public merged pull requests",15,muted)]
        maximum = max((v for k,v in top),default=1)
        for i,(repo,n) in enumerate(top):
            y=84+i*42
            content.extend([text(24,y+4,repo,16,fg,500),f'<rect x="347" y="{y-11}" width="338" height="14" rx="7" fill="{track}"/>',
                            f'<rect x="347" y="{y-11}" width="{338*n/maximum:.1f}" height="14" rx="7" fill="{accent}"/>',text(702,y+4,n,16,fg,650)])
        content.append(text(24,300,"MERGED PUBLIC PRS  /  "+date,11,muted,400,True))
        (ASSETS/f"contributions-{mode}.svg").write_text(svg(318,palette,content,"Top repositories by merged public pull requests"),encoding="utf-8")

if __name__ == "__main__":
    data = [json.loads(line) for line in pathlib.Path(sys.argv[1]).read_text().splitlines()] if len(sys.argv)>1 else query()
    if not data:
        raise RuntimeError("No matching PRs; preserving previous snapshot")
    render(data)

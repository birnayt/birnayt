"""Automatically sync GitHub profile cards, dynamic top contributions, recent PRs, writing, and JSON feed."""
from __future__ import annotations

import collections
import datetime
import email.utils
import html
import json
import os
import pathlib
import re
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
DATA_DIR = ROOT / "data"
README_PATH = ROOT / "README.md"

GITHUB_USER = "birnayt"
QUERY = f"is:pr is:public is:merged author:{GITHUB_USER} -user:{GITHUB_USER}"
FEED_EN_URL = "https://birnayt.com/en/feed.xml"
TOP_CONTRIBS_COUNT = 3
# Deliberate editorial selection. Each card is backed by an actual public merged PR.
FEATURED = (
    ("Lokathor/wide", 417, "Correct subnormal logarithms across six SIMD backends."),
    ("bitshifter/glam-rs", 928, "Prevent overflow and underflow in vector angle calculations."),
    ("openevidence/isocline", 6, "Exclude saturated rows from residual kurtosis and its reference."),
)
RECENT_PRS_COUNT = 6
MAX_POSTS = 6

PALETTES = {
    "dark": ("#101a29", "#17273a", "#293e58", "#e7f0ff", "#adc1d8", "#80baff", "#263a52"),
    "light": ("#f7faff", "#ffffff", "#dce7f3", "#182d45", "#50657d", "#28629e", "#e1ebf6"),
}
COLORS = {
    "Python": "#3477b5",
    "C++": "#73a8df",
    "C": "#97b6d2",
    "TypeScript": "#446dc9",
    "Rust": "#d39058",
    "JavaScript": "#d3ad53",
    "Swift": "#e07b42",
    "Go": "#2d9bb8",
    "Other": "#8796a7",
}


def make_ssl_context() -> ssl.SSLContext:
    ca = "/etc/ssl/cert.pem"
    if os.path.exists(ca):
        return ssl.create_default_context(cafile=ca)
    return ssl.create_default_context()


SSL_CTX = make_ssl_context()


def http_get(url: str, headers: dict[str, str] | None = None, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "birnayt-profile"})
    with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as resp:
        return resp.read()


def gh_get(path: str, params: dict | None = None) -> dict:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN required for API-backed refresh")
    url = "https://api.github.com" + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    raw = http_get(
        url,
        headers={
            "Authorization": "Bearer " + token,
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "birnayt-profile",
        },
        timeout=30,
    )
    return json.loads(raw.decode("utf-8"))


def query_merged_prs() -> list[dict]:
    results = []
    for page in range(1, 11):
        body = gh_get(
            "/search/issues",
            {"q": QUERY, "sort": "updated", "order": "desc", "per_page": 100, "page": page},
        )
        if body.get("incomplete_results") or body["total_count"] > 1000:
            raise RuntimeError("GitHub search incomplete; preserving last verified snapshot")
        for x in body["items"]:
            repo = x["repository_url"].split("/repos/", 1)[1]
            merged_at = (x.get("pull_request") or {}).get("merged_at") or x.get("closed_at") or x.get("updated_at") or ""
            results.append(
                {
                    "repo": repo,
                    "number": x["number"],
                    "title": (x.get("title") or "").strip(),
                    "url": x["html_url"],
                    "merged_at": merged_at,
                }
            )
        if len(results) >= body["total_count"]:
            if len({x["url"] for x in results}) != body["total_count"]:
                raise RuntimeError("Inconsistent pagination; refusing to publish")
            return results
    raise RuntimeError("Search pagination exceeded")


def fetch_repo_metadata(rows: list[dict]) -> dict[str, dict]:
    out = {}
    for repo in sorted({x["repo"] for x in rows}):
        body = gh_get("/repos/" + repo)
        out[repo] = {
            "repo": repo,
            "language": body.get("language"),
            "stars": body.get("stargazers_count", 0),
            "forks": body.get("forks_count", 0),
            "description": (body.get("description") or "").strip(),
            "archived": bool(body.get("archived", False)),
            "html_url": body.get("html_url") or f"https://github.com/{repo}",
        }
    return out


def esc(x: object) -> str:
    return html.escape(str(x), quote=True)


def truncate(text: str, limit: int) -> str:
    cleaned = re.sub(r"\s+", " ", (text or "").strip())
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[: limit - 1].rstrip(" ,;:-") + "…"


def compact(n: int) -> str:
    if n >= 1000:
        return f"{n / 1000:.1f}k"
    return str(n)


def txt(x: int | float, y: int | float, value: object, size: int, color: str, weight: int = 400, mono: bool = False) -> str:
    family = (
        "ui-monospace, SFMono-Regular, Consolas, monospace"
        if mono
        else "system-ui, -apple-system, Segoe UI, sans-serif"
    )
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
        f'fill="{color}" font-weight="{weight}">{esc(value)}</text>'
    )


def svg(w: int, h: int, p: tuple, content: list[str], title: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">'
        f"<title>{esc(title)}</title>"
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="{p[0]}" stroke="{p[2]}"/>'
        + "".join(content)
        + "</svg>\n"
    )


def select_top_repos(rows: list[dict], meta: dict[str, dict], limit: int = TOP_CONTRIBS_COUNT) -> list[dict]:
    by_repo: dict[str, list[dict]] = collections.defaultdict(list)
    for r in rows:
        by_repo[r["repo"]].append(r)

    ranked = []
    for repo, number, description in FEATURED:
        prs = by_repo.get(repo, [])
        selected = next((pr for pr in prs if pr["number"] == number), None)
        if selected is None or repo not in meta:
            raise RuntimeError(f"Featured public merged PR missing from snapshot: {repo} #{number}")
        m = meta[repo]
        latest = max(prs, key=lambda x: (x["merged_at"], x["number"]))
        ranked.append({
            "repo": repo,
            "stars": m["stars"],
            "forks": m["forks"],
            "language": m.get("language") or "Other",
            "description": description,
            "merged_pr_count": len(prs),
            "latest_merged_at": latest["merged_at"],
            "latest_pr_url": latest["url"],
            "latest_pr_number": latest["number"],
            "latest_pr_title": latest["title"],
            "featured_pr_number": number,
            "featured_pr_url": selected["url"],
            "featured_pr_title": selected["title"],
            "prs_url": f"https://github.com/{repo}/pulls?q=is%3Apr+author%3A{GITHUB_USER}+is%3Amerged",
        })
    return ranked[:limit]


def select_featured_prs(rows: list[dict], meta: dict[str, dict], limit: int = RECENT_PRS_COUNT) -> list[dict]:
    """Most recently merged public PR per repository, ordered by exact merge time."""
    by_repo: dict[str, list[dict]] = collections.defaultdict(list)
    for r in rows:
        by_repo[r["repo"]].append(r)
    recent = []
    for repo, prs in by_repo.items():
        latest = max(prs, key=lambda x: (x["merged_at"], x["number"]))
        recent.append({
            **latest,
            "short_repo": repo.split("/", 1)[1],
            "stars": meta[repo]["stars"],
            "repo_prs": len(prs),
        })
    return sorted(recent, key=lambda x: (x["merged_at"], x["repo"], x["number"]), reverse=True)[:limit]


def fetch_recent_posts() -> list[dict] | None:
    try:
        raw = http_get(FEED_EN_URL, timeout=15)
        root = ET.fromstring(raw)
        posts = []
        for item in root.findall("./channel/item"):
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            pub = (item.findtext("pubDate") or "").strip()
            date_str = ""
            if pub:
                try:
                    dt = email.utils.parsedate_to_datetime(pub)
                    date_str = dt.date().isoformat()
                except Exception:
                    date_str = pub[:10]
            if title and link:
                posts.append({"date": date_str, "title": title, "url": link})
            if len(posts) >= MAX_POSTS:
                break
        return posts
    except Exception as exc:
        print(f"Warning: could not fetch RSS feed ({exc}); keeping existing writing block.", file=sys.stderr)
        return None


def replace_block(content: str, marker: str, replacement: str) -> str:
    start = f"<!-- {marker}:START -->"
    end = f"<!-- {marker}:END -->"
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.DOTALL)
    if not pattern.search(content):
        raise RuntimeError(f"Missing {start} ... {end} markers in README.md")
    return pattern.sub(f"{start}\n{replacement}\n{end}", content, count=1)


def featured_asset(item: dict, mode: str) -> str:
    # Stable PR-specific URL, separate from legacy ranked images in GitHub's image cache.
    slug = item["repo"].lower().replace("/", "-")
    return f"featured-{slug}-{item['featured_pr_number']}-v2-{mode}.svg"


def render_svgs(rows: list[dict], meta: dict[str, dict], top_repos: list[dict], date: str) -> dict:
    ASSETS.mkdir(parents=True, exist_ok=True)
    counts = collections.Counter(x["repo"] for x in rows)
    langs = collections.Counter((meta[x["repo"]].get("language") or "Other") for x in rows)
    if not rows or len(meta) != len(counts):
        raise RuntimeError("Incomplete metadata, refusing to publish")

    upstream_stars = sum(m["stars"] for m in meta.values())

    for mode, p in PALETTES.items():
        bg, card, border, fg, muted, accent, track = p
        left = [txt(22, 31, "Open source activity", 19, accent, 650)]
        metrics = [
            ("Merged public PRs", str(len(rows))),
            ("External repositories", str(len(counts))),
            ("Stars of upstream repos", compact(upstream_stars)),
        ]
        for idx, (label, val) in enumerate(metrics):
            y = 65 + idx * 34
            left.extend(
                [
                    f'<circle cx="27" cy="{y - 5}" r="4" fill="{accent}"/>',
                    txt(42, y, label, 15, fg, 500),
                    txt(272, y, val, 16, accent, 650),
                ]
            )
        left.append(txt(22, 179, "Upstream stars, not personal • " + date, 10, muted, 400, True))
        (ASSETS / f"stats-blue-{mode}.svg").write_text(
            svg(354, 192, p, left, f"{len(rows)} merged public PRs across {len(counts)} external repositories"),
            encoding="utf-8",
        )

        right = [
            txt(22, 31, "Upstream repo languages", 19, accent, 650),
            txt(22, 54, "PR counts by repo primary language", 12, muted),
        ]
        cats = langs.most_common()
        if len(cats) > 6:
            cats = [(name, count) for name, count in cats if name != "Other"]
            cats = cats[:5] + [("Other", len(rows) - sum(v for _, v in cats[:5]))]
        total = len(rows)
        x = 22.0
        for lang, n in cats:
            w = 310.0 * n / total
            right.append(
                f'<rect x="{x:.2f}" y="67" width="{w:.2f}" height="12" fill="{COLORS.get(lang, COLORS["Other"])}" rx="2"/>'
            )
            x += w
        for idx, (lang, n) in enumerate(cats):
            lx = 22 + (idx % 2) * 166
            ly = 107 + (idx // 2) * 25
            right.extend(
                [
                    f'<circle cx="{lx + 5}" cy="{ly - 5}" r="5" fill="{COLORS.get(lang, COLORS["Other"])}"/>',
                    txt(lx + 16, ly, lang, 13, fg, 500),
                    txt(lx + 106, ly, f"{100 * n / len(rows):.0f}%", 12, muted, 450),
                ]
            )
        right.append(txt(22, 179, "PR count, external repos only", 11, muted, 400, True))
        (ASSETS / f"languages-{mode}.svg").write_text(
            svg(354, 192, p, right, "Primary languages of external repositories with merged public pull requests"),
            encoding="utf-8",
        )

        for idx, item in enumerate(top_repos, 1):
            lang = item["language"]
            desc = truncate(item["description"], 84)
            pr_label = f"{item['merged_pr_count']} merged PR" + ("s" if item["merged_pr_count"] != 1 else "")
            body = [
                f'<rect x="22" y="21" width="21" height="24" rx="3" fill="none" stroke="{accent}" stroke-width="1.5"/>'
                f'<path d="M29 22v18m-6-3h19" stroke="{accent}" stroke-width="1.1"/>',
                txt(54, 39, f"{item['repo']} #{item['featured_pr_number']}", 18, accent, 650),
                txt(22, 67, desc, 14, fg, 400),
                f'<circle cx="29" cy="93" r="6" fill="{COLORS.get(lang, COLORS["Other"])}"/>',
                txt(42, 98, lang, 13, muted, 500),
                txt(150, 98, "Merged fix", 13, accent, 650),
                txt(252, 98, pr_label + " in repo", 13, muted, 500),
            ]
            (ASSETS / featured_asset(item, mode)).write_text(
                svg(738, 118, p, body, f"{item['repo']} #{item['featured_pr_number']}: {item['description']}"),
                encoding="utf-8",
            )

    return {
        "updated_at": date,
        "merged_pr_count": len(rows),
        "repo_count": len(counts),
        "upstream_stars": upstream_stars,
        "languages": [{"name": k, "prs": v} for k, v in langs.most_common(6)],
    }


def update_readme(top_repos: list[dict], featured_prs: list[dict], posts: list[dict] | None) -> None:
    content = README_PATH.read_text(encoding="utf-8")

    contrib_lines = []
    for idx, item in enumerate(top_repos, 1):
        alt = esc(f"{item['repo']} #{item['featured_pr_number']}: {item['description']}")
        contrib_lines.append(
            f'<p align="left"><a href="{item["featured_pr_url"]}">'
            f'<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/{featured_asset(item, "dark")}">'
            f'<img width="640" align="center" alt="{alt}" src="./assets/{featured_asset(item, "light")}"></picture></a></p>'
        )
    content = replace_block(content, "CONTRIBUTIONS", "\n".join(contrib_lines))

    pr_lines = ["| Project | Pull request | Merged (UTC) |", "| :--- | :--- | :--- |"]
    for pr in featured_prs:
        title = truncate(pr["title"], 88).replace("|", "\\|").replace("—", ":").replace("–", "-").replace(";", ",")
        pr_lines.append(f'| [{pr["short_repo"]} #{pr["number"]}]({pr["url"]}) | {title} | {pr["merged_at"][:10]} |')
    content = replace_block(content, "RECENT_PRS", "\n".join(pr_lines))

    if posts:
        writing_lines = [
            f'- <samp>{p["date"]}</samp> · [{p["title"]}]({p["url"]})'
            for p in posts
        ]
        content = replace_block(content, "WRITING", "\n".join(writing_lines))

    README_PATH.write_text(content, encoding="utf-8")


def main() -> None:
    if len(sys.argv) == 3:
        rows = [json.loads(i) for i in pathlib.Path(sys.argv[1]).read_text().splitlines() if i.strip()]
        meta = {i["repo"]: i for i in map(json.loads, pathlib.Path(sys.argv[2]).read_text().splitlines()) if i}
    else:
        rows = query_merged_prs()
        meta = fetch_repo_metadata(rows)

    date = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    top_repos = select_top_repos(rows, meta, TOP_CONTRIBS_COUNT)
    featured_prs = select_featured_prs(rows, meta, RECENT_PRS_COUNT)
    summary = render_svgs(rows, meta, top_repos, date)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        **summary,
        "top_repos": select_top_repos(rows, meta, 6),
        "featured_prs": featured_prs,
        "recent_prs": featured_prs,
    }
    (DATA_DIR / "contributions.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    posts = fetch_recent_posts()
    update_readme(top_repos, featured_prs, posts)
    print(
        f"Synced {summary['merged_pr_count']} external merged PRs across "
        f"{summary['repo_count']} repos ({summary['upstream_stars']} upstream stars)."
    )


if __name__ == "__main__":
    main()

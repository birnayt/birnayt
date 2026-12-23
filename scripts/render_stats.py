"""Refresh compact, theme-aware public contribution cards using verified GitHub data."""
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
FEATURED = [
    ("bitshifter/glam-rs", "Linear algebra • stable angle calculations across floating-point scales."),
    ("Lokathor/wide", "SIMD • fixed premature sinh/cosh overflow across six vector types."),
    ("openevidence/septum", "Spatial transcriptomics • reduced peak RSS by 59% on a 1.04M-transcript workload."),
]
PALETTES = {
    "dark": ("#101a29", "#17273a", "#293e58", "#e7f0ff", "#adc1d8", "#80baff", "#263a52"),
    "light": ("#f7faff", "#ffffff", "#dce7f3", "#182d45", "#50657d", "#28629e", "#e1ebf6"),
}
COLORS = {"Python":"#3477b5","C++":"#73a8df","C":"#97b6d2","TypeScript":"#446dc9","Rust":"#d39058","JavaScript":"#d3ad53","Other":"#8796a7"}

def get(path, params=None):
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN required for API-backed refresh")
    url="https://api.github.com"+path
    if params: url += "?" + urllib.parse.urlencode(params)
    req=urllib.request.Request(url, headers={"Authorization":"Bearer "+token,
        "Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"birnayt-profile"})
    with urllib.request.urlopen(req,timeout=30) as resp:
        return json.load(resp)

def query():
    results=[]
    for page in range(1,11):
        body=get("/search/issues",{"q":QUERY,"per_page":100,"page":page})
        if body.get("incomplete_results") or body["total_count"]>1000:
            raise RuntimeError("GitHub search incomplete; preserving last verified snapshot")
        results.extend({"repo":x["repository_url"].split("/repos/",1)[1],"url":x["html_url"]} for x in body["items"])
        if len(results)>=body["total_count"]:
            if len({x["url"] for x in results})!=body["total_count"]:
                raise RuntimeError("Inconsistent pagination; refusing to publish")
            return results
    raise RuntimeError("Search pagination exceeded")

def metadata(rows):
    out={}
    for repo in sorted({x["repo"] for x in rows}):
        body=get("/repos/"+repo)
        out[repo]={"repo":repo,"language":body.get("language"),"stars":body["stargazers_count"],"forks":body["forks_count"]}
    return out

def esc(x):
    return html.escape(str(x),quote=True)

def txt(x,y,value,size,color,weight=400,mono=False):
    family="ui-monospace, SFMono-Regular, Consolas, monospace" if mono else "system-ui, -apple-system, Segoe UI, sans-serif"
    return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" fill="{color}" font-weight="{weight}">{esc(value)}</text>'

def svg(w,h,p,content,title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">'
            f'<title>{esc(title)}</title><rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{p[0]}" stroke="{p[2]}"/>'+ "".join(content)+"</svg>\n")

def compact(n):
    return f"{n/1000:.1f}k" if n>=1000 else str(n)

def render(rows,meta):
    counts=collections.Counter(x["repo"] for x in rows)
    langs=collections.Counter((meta[x["repo"]].get("language") or "Other") for x in rows)
    if not rows or len(meta)!=len(counts):
        raise RuntimeError("Incomplete metadata, refusing to publish")
    date=datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    for mode,p in PALETTES.items():
        bg,card,border,fg,muted,accent,track=p
        left=[txt(22,31,"GitHub activity",19,accent,650)]
        metrics=[("Merged public PRs",len(rows)),("Repositories",len(counts)),("OpenEvidence PRs",sum(v for k,v in counts.items() if k.startswith("openevidence/")))]
        for idx,(label,n) in enumerate(metrics):
            y=65+idx*34
            left.extend([f'<circle cx="27" cy="{y-5}" r="4" fill="{accent}"/>',txt(42,y,label,15,fg,500),txt(280,y,n,16,accent,650)])
        left.append(txt(22,179,"Public search • "+date,11,muted,400,True))
        (ASSETS/f"stats-blue-{mode}.svg").write_text(svg(354,192,p,left,f"{len(rows)} public merged PRs across {len(counts)} repositories"),encoding="utf-8")
        right=[txt(22,31,"Contribution languages",19,accent,650),txt(22,54,"Primary languages of merged PR repositories",12,muted)]
        cats=langs.most_common(6)
        total=sum(v for _,v in cats)
        x=22
        for lang,n in cats:
            w=310*n/total
            right.append(f'<rect x="{x:.2f}" y="67" width="{w:.2f}" height="12" fill="{COLORS.get(lang,COLORS["Other"])}" rx="2"/>')
            x+=w
        for idx,(lang,n) in enumerate(cats):
            x=22+(idx%2)*166; y=107+(idx//2)*25
            right.extend([f'<circle cx="{x+5}" cy="{y-5}" r="5" fill="{COLORS.get(lang,COLORS["Other"])}"/>',txt(x+16,y,lang,13,fg,500),txt(x+106,y,f"{100*n/len(rows):.0f}%",12,muted,450)])
        right.append(txt(22,179,"PR count, not lines of code",11,muted,400,True))
        (ASSETS/f"languages-{mode}.svg").write_text(svg(354,192,p,right,"Primary languages of repositories with merged public pull requests"),encoding="utf-8")
        for idx,(repo,description) in enumerate(FEATURED,1):
            m=meta[repo]; lang=m.get("language") or "Other"
            body=[f'<rect x="22" y="21" width="21" height="24" rx="3" fill="none" stroke="{accent}" stroke-width="1.5"/><path d="M29 22v18m-6-3h19" stroke="{accent}" stroke-width="1.1"/>',
                  txt(54,39,repo,18,accent,650),
                  txt(22,67,description,14,fg,400),
                  f'<circle cx="29" cy="93" r="6" fill="{COLORS.get(lang,COLORS["Other"])}"/>',
                  txt(42,98,lang,13,muted,500),txt(150,98,"★ "+compact(m["stars"]),13,muted,500),
                  txt(252,98,"Forks "+compact(m["forks"]),13,muted,500),
                  txt(391,98,f"{counts[repo]} merged PR"+("s" if counts[repo]!=1 else ""),13,accent,650)]
            (ASSETS/f"contrib-{idx}-{mode}.svg").write_text(svg(738,118,p,body,f"{repo}: {counts[repo]} merged PR"+("s" if counts[repo]!=1 else "")),encoding="utf-8")

if __name__=="__main__":
    if len(sys.argv)==3:
        rows=[json.loads(i) for i in pathlib.Path(sys.argv[1]).read_text().splitlines()]
        meta={i["repo"]:i for i in map(json.loads,pathlib.Path(sys.argv[2]).read_text().splitlines())}
    else:
        rows=query(); meta=metadata(rows)
    render(rows,meta)

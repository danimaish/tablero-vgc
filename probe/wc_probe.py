"""Descarga páginas de worldcupvgc.com y vrpastes.com para ver su estructura."""
import pathlib, re, requests
OUT = pathlib.Path(__file__).parent / "out"; OUT.mkdir(exist_ok=True)
UA = {"User-Agent": "tablero-vgc/1.0 (+https://github.com/danimaish/tablero-vgc)"}
rep = []
def get(name, url, **kw):
    try:
        r = requests.get(url, headers={**UA, **kw.get("h", {})}, timeout=60)
    except Exception as e:
        rep.append(f"- {url} -> ERROR {e}"); return ""
    rep.append(f"- {url} -> {r.status_code} {r.headers.get('content-type')} {len(r.text)}B")
    (OUT / f"wc_{name}").write_text(r.text)
    return r.text
get("robots.txt", "https://worldcupvgc.com/robots.txt")
get("sitemap.xml", "https://worldcupvgc.com/sitemap.xml")
m = get("matches.html", "https://worldcupvgc.com/matches")
rep.append(f"  match links: {len(set(re.findall(r'/matches/[a-z0-9-]+', m)))} sample {sorted(set(re.findall(r'/matches/[a-z0-9-]+', m)))[:5]}")
rep.append(f"  next_data: {'__NEXT_DATA__' in m}  rsc: {'self.__next_f' in m}")
mp = get("match.html", "https://worldcupvgc.com/matches/group-stage-brazil-united-states")
get("match.rsc", "https://worldcupvgc.com/matches/group-stage-brazil-united-states", h={"RSC": "1"})
pastes = sorted(set(re.findall(r'https://www\.vrpastes\.com/[A-Za-z0-9_-]+', mp)))
rep.append(f"  pastes: {pastes[:3]}")
if pastes:
    get("paste.html", pastes[0])
    for suf in ("/raw", "/json", ".json"):
        get("paste" + suf.replace("/", "_"), pastes[0] + suf)
get("stats.html", "https://worldcupvgc.com/stats")
for js in sorted(set(re.findall(r'/_next/static/chunks/[^"\']+\.js', m)))[:0]:
    pass
(OUT / "wc_report.md").write_text("\n".join(rep)); print("\n".join(rep))

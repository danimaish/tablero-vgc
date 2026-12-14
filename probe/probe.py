"""Prueba qué datos ofrece cada fuente. Escribe probe/out/report.md y muestras JSON."""
import json, re, traceback, pathlib, datetime
import requests

OUT = pathlib.Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)
UA = {"User-Agent": "tablero-vgc-probe/0.1 (+github.com/danimaish/tablero-vgc)"}
report = [f"# Prueba de fuentes ({datetime.datetime.utcnow():%Y-%m-%d %H:%M} UTC)\n"]


def save(name, data):
    (OUT / name).write_text(json.dumps(data, indent=2, ensure_ascii=False)[:200_000])


def section(title, fn):
    report.append(f"\n## {title}\n")
    try:
        fn()
    except Exception:
        report.append("```\n" + traceback.format_exc()[-3000:] + "\n```")


def get(url, **kw):
    r = requests.get(url, headers=UA, timeout=60, **kw)
    report.append(f"- GET {url} -> {r.status_code}")
    return r


# ---------- Limitless ----------
def limitless():
    base = "https://play.limitlesstcg.com/api"
    games = get(f"{base}/games").json()
    save("limitless_games.json", games)
    report.append("- juegos: " + ", ".join(f"{g.get('id')} ({g.get('name')})" for g in games if isinstance(g, dict)))
    vgc_ids = [g["id"] for g in games if isinstance(g, dict) and re.search(r"vgc|champ", f"{g.get('id')} {g.get('name')}", re.I)]
    report.append(f"- ids VGC/Champions: {vgc_ids}")
    for gid in vgc_ids or ["VGC"]:
        ts = get(f"{base}/tournaments", params={"game": gid, "limit": 100}).json()
        save(f"limitless_tournaments_{gid}.json", ts)
        big = [t for t in ts if (t.get("players") or 0) >= 100]
        formats = sorted({str(t.get("format")) for t in ts})
        report.append(f"- {gid}: {len(ts)} torneos recientes, {len(big)} con 100+ jugadores; formatos: {formats}")
        if not big:
            continue
        t = big[0]
        report.append(f"- muestra: {t.get('name')} ({t.get('date')}, {t.get('players')} jugadores, formato {t.get('format')})")
        tid = t["id"]
        d = get(f"{base}/tournaments/{tid}/details").json()
        s = get(f"{base}/tournaments/{tid}/standings").json()
        p = get(f"{base}/tournaments/{tid}/pairings").json()
        save(f"limitless_{gid}_details.json", d)
        save(f"limitless_{gid}_standings_sample.json", s[:3])
        save(f"limitless_{gid}_pairings_sample.json", p[:5])
        report.append(f"- standings: {len(s)} jugadores; pairings: {len(p)} partidas")
        report.append("- standings[0]:\n```json\n" + json.dumps(s[0], indent=1, ensure_ascii=False)[:4000] + "\n```")
        report.append("- pairings[0]:\n```json\n" + json.dumps(p[0], indent=1, ensure_ascii=False)[:1500] + "\n```")


# ---------- Smogon ----------
def smogon():
    idx = get("https://www.smogon.com/stats/").text
    months = sorted(set(re.findall(r'href="(\d{4}-\d{2}(?:-DLC\d)?)/"', idx)))
    last = months[-1]
    report.append(f"- último mes: {last}")
    chaos = get(f"https://www.smogon.com/stats/{last}/chaos/").text
    files = sorted(set(f for f in re.findall(r'href="([^"]+\.json)"', chaos) if re.search(r"vgc|champions", f)))
    report.append("- archivos VGC/Champions: " + ", ".join(files))
    pick = next((f for f in files if "champions" in f and "vgc" in f and f.endswith("-1760.json")), files[0] if files else None)
    if pick:
        data = get(f"https://www.smogon.com/stats/{last}/chaos/{pick}").json()
        info = data.get("info")
        top = sorted(data["data"].items(), key=lambda kv: -kv[1].get("usage", 0))[0]
        report.append(f"- {pick}: info={info}")
        report.append(f"- claves por Pokémon ({top[0]}): {list(top[1].keys())}")


# ---------- Páginas con JavaScript ----------
def browse(url, tag, link_filter=None):
    from playwright.sync_api import sync_playwright
    captured = []
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        page = b.new_page(user_agent=UA["User-Agent"])

        def on_resp(resp):
            ct = resp.headers.get("content-type", "")
            if "json" in ct or resp.url.endswith(".json"):
                try:
                    body = resp.text()
                except Exception:
                    body = ""
                captured.append({"url": resp.url, "status": resp.status, "len": len(body), "head": body[:1500]})

        page.on("response", on_resp)
        page.goto(url, wait_until="networkidle", timeout=90_000)
        page.wait_for_timeout(3000)
        text = page.inner_text("body")[:3000]
        links = page.eval_on_selector_all("a[href]", "els => els.map(e => e.href)")
        b.close()
    links = sorted(set(links))
    if link_filter:
        links = [l for l in links if re.search(link_filter, l)]
    save(f"{tag}_json_responses.json", captured)
    save(f"{tag}_links.json", links)
    report.append(f"- texto visible (inicio):\n```\n{text[:1500]}\n```")
    report.append(f"- respuestas JSON capturadas: {len(captured)}")
    for c in captured[:15]:
        report.append(f"  - {c['status']} {c['url']} ({c['len']} bytes)")
    report.append(f"- enlaces ({len(links)}), primeros 40:")
    report += [f"  - {l}" for l in links[:40]]
    return links


def pokedata():
    links = browse("https://pokedata.ovh/standings2/1000080", "pokedata")
    sub = [l for l in links if "pokedata" in l and l.rstrip("/") != "https://pokedata.ovh/standings2/1000080"]
    for l in sub[:2]:
        report.append(f"\n### Subpágina {l}")
        browse(l, "pokedata_sub" + str(sub.index(l)))


def pokestats():
    links = browse("https://pokestats.top/championships/", "pokestats")
    sub = [l for l in links if "pokestats.top" in l and "championships/" in l and not l.rstrip("/").endswith("championships")]
    if sub:
        report.append(f"\n### Subpágina {sub[0]}")
        browse(sub[0], "pokestats_sub")


def rk9():
    links = browse("https://rk9.gg/events/pokemon", "rk9", r"rk9\.gg/(event|tournament|pairings|roster)")
    pair = [l for l in links if "/pairings/" in l or "/roster/" in l]
    for l in pair[:2]:
        report.append(f"\n### Subpágina {l}")
        browse(l, "rk9_sub" + str(pair.index(l)))


for title, fn in [("Limitless (API)", limitless), ("Smogon (ladder)", smogon),
                  ("pokedata.ovh", pokedata), ("pokestats.top", pokestats), ("RK9", rk9)]:
    section(title, fn)

(OUT / "report.md").write_text("\n".join(report))
print("\n".join(report))

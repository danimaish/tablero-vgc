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
def browse(url, tag, link_filter=None, action=None):
    from playwright.sync_api import sync_playwright
    captured = []
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        page = b.new_page(user_agent=UA["User-Agent"])

        def on_resp(resp):
            ct = resp.headers.get("content-type", "")
            if "json" in ct or resp.url.endswith(".json") or resp.request.resource_type in ("xhr", "fetch"):
                try:
                    body = resp.text()
                except Exception:
                    body = ""
                captured.append({"url": resp.url, "status": resp.status, "len": len(body), "head": body[:6000]})

        page.on("response", on_resp)
        page.goto(url, wait_until="networkidle", timeout=90_000)
        page.wait_for_timeout(3000)
        if action:
            try:
                action(page)
                page.wait_for_load_state("networkidle", timeout=60_000)
                page.wait_for_timeout(3000)
                report.append(f"- tras la acción, URL: {page.url}")
            except Exception as e:
                report.append(f"- la acción falló: {e!r}"[:500])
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
    report.extend(f"  - {l}" for l in links[:40])
    return links


def pokedata():
    r = requests.post("https://pokedata.ovh/standings2/1000080", data={"id": "1000080", "division": "Masters"}, headers=UA, timeout=60)
    report.append(f"- POST Masters -> {r.status_code}, {len(r.text)} bytes")
    (OUT / "pokedata_masters.html").write_text(r.text[:400_000])
    links = sorted(set(re.findall(r'(?:href|action)="([^"]+)"', r.text)))
    report.append(f"- enlaces/forms: {links[:30]}")
    report.append(f"- html (fragmento central): {r.text[3000:6000]!r}")


def pokestats():
    def act(page):
        page.select_option("select", "Champions Reg.M-C")
        page.wait_for_timeout(4000)
        page.get_by_text("2027 Stuttgart Regional Championship").first.click()
        page.wait_for_timeout(6000)
    browse("https://pokestats.top/championships/", "pokestats", action=act)


def rk9():
    url = "https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux"
    r = get(url)
    (OUT / "rk9_pairings.html").write_text(r.text[:600_000])
    report.append(f"- pairings html: {len(r.text)} bytes; ¿todas las rondas en el HTML? P2R16 presente: {'P2R16' in r.text}")
    i = r.text.find('class="row row-cols')
    report.append(f"- fragmento de una partida: {r.text[i:i+2500]!r}" if i >= 0 else f"- fragmento: {r.text[20000:23000]!r}")
    r = get("https://www.rk9.gg/roster/GD002-0AEzTp3tRJXkux")
    (OUT / "rk9_roster.html").write_text(r.text[:600_000])
    tl = sorted(set(re.findall(r'href="([^"]*teamlist[^"]*)"', r.text)))
    report.append(f"- roster html: {len(r.text)} bytes; enlaces a teamlist: {len(tl)}; ejemplos: {tl[:3]}")
    if tl:
        u = tl[0] if tl[0].startswith("http") else "https://www.rk9.gg" + tl[0]
        t = get(u)
        (OUT / "rk9_teamlist.html").write_text(t.text[:200_000])
        txt = re.sub(r"<[^>]+>", " ", t.text)
        txt = re.sub(r"\s+", " ", txt)
        report.append(f"- teamlist texto: {txt[:3000]}")


for title, fn in [("pokedata.ovh", pokedata), ("pokestats.top", pokestats), ("RK9", rk9)]:
    section(title, fn)

(OUT / "report.md").write_text("\n".join(report))
print("\n".join(report))

"use strict";
const $ = s => document.querySelector(s);
const state = { scope: "torneos", view: "pokemon", reg: null, q: "", sort: { key: "teams", asc: false }, shown: 100, selected: null, src: "", minG: 0 };
let index, ladder, summary, shardCache = {};

const slug = s => s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
// Nombres de sprite de Showdown: especie sin signos + "-" + forma (ninetales-alola, kommoo, floette-eternal)
const NO_FORME = ["Kommo-o", "Hakamo-o", "Jangmo-o", "Ho-Oh", "Porygon-Z", "Wo-Chien", "Chien-Pao", "Ting-Lu", "Chi-Yu", "Mr. Mime", "Mr. Rime", "Mime Jr.", "Type: Null"];
// sprites que Showdown no tiene: se sirven desde la propia página (site/sprites/)
const LOCAL_SPRITES = { "Floette-Eternal": "sprites/floette-eternal.png" };
const SPRITE_ALIAS = {};
const toId = s => s.toLowerCase().replace(/[^a-z0-9]/g, "");
function spriteId(n) {
  if (SPRITE_ALIAS[n]) return SPRITE_ALIAS[n];
  if (NO_FORME.includes(n) || !n.includes("-")) return toId(n);
  const i = n.indexOf("-");
  return toId(n.slice(0, i)) + "-" + toId(n.slice(i + 1));
}
const SPRITE_DIRS = ["home-centered", "gen5", "dex"];
function spriteFallback(img) {
  const step = +(img.dataset.step || 0) + 1;
  if (step >= SPRITE_DIRS.length) { img.style.visibility = "hidden"; return; }
  img.dataset.step = step;
  img.src = `https://play.pokemonshowdown.com/sprites/${SPRITE_DIRS[step]}/${img.dataset.id}.png`;
}
const fmt = n => n == null ? "–" : n.toLocaleString("es-ES");
const pct = n => n == null ? "–" : n.toLocaleString("es-ES", { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + " %";
const wrClass = w => w == null ? "" : w >= 53 ? "good" : w <= 47 ? "bad" : "";

function mon(n) {
  const id = spriteId(n);
  if (LOCAL_SPRITES[n]) return `<span class="mon"><img loading="lazy" alt="" src="${LOCAL_SPRITES[n]}">${n}</span>`;
  return `<span class="mon"><img loading="lazy" alt="" data-id="${id}" src="https://play.pokemonshowdown.com/sprites/${SPRITE_DIRS[0]}/${id}.png" onerror="spriteFallback(this)">${n}</span>`;
}
const mons = list => `<span class="mons">${list.map(mon).join("")}</span>`;
function icon(n) {
  const src = LOCAL_SPRITES[n] || `https://play.pokemonshowdown.com/sprites/${SPRITE_DIRS[0]}/${spriteId(n)}.png`;
  return `<span class="mon ico" data-name="${n}"><img loading="lazy" alt="${n}" data-id="${spriteId(n)}" src="${src}"${LOCAL_SPRITES[n] ? "" : ' onerror="spriteFallback(this)"'}></span>`;
}
const icons = list => `<span class="mons">${list.map(icon).join("")}</span>`;
function setupTip() {
  const tip = document.createElement("div"); tip.id = "tip"; tip.hidden = true; document.body.appendChild(tip);
  document.addEventListener("mouseover", e => {
    const el = e.target.closest("[data-name]");
    if (!el) { tip.hidden = true; return; }
    tip.textContent = el.dataset.name; tip.hidden = false;
    const r = el.getBoundingClientRect();
    tip.style.left = (r.left + r.width / 2) + "px"; tip.style.top = (r.bottom + 6) + "px";
  });
  addEventListener("scroll", () => tip.hidden = true, true);
}

const MOBILE = matchMedia("(max-width: 760px)");
const isMobile = () => MOBILE.matches;
const deltaTxt = d => d == null ? "–" : (d > 0 ? "▲ +" : d < 0 ? "▼ " : "") + d.toLocaleString("es-ES", { maximumFractionDigits: 2 });

// ----- móvil: hojas inferiores (ficha y ordenar/filtrar) -----
function openSheet(id) { closeSheets(); $(id).classList.add("up"); $("#backdrop").hidden = false; document.body.classList.add("sheet-open"); }
function closeSheets() {
  document.querySelectorAll(".sheet.up").forEach(s => { s.classList.remove("up"); s.style.transform = ""; });
  $("#backdrop").hidden = true; document.body.classList.remove("sheet-open");
}
function swipeToClose(sheet) {
  let y0 = null, dy = 0;
  sheet.addEventListener("touchstart", e => {
    if (!isMobile()) return;
    const onGrab = e.target.closest(".grab");
    y0 = (onGrab || sheet.scrollTop <= 0) ? e.touches[0].clientY : null; dy = 0;
  }, { passive: true });
  sheet.addEventListener("touchmove", e => {
    if (y0 == null) return;
    dy = e.touches[0].clientY - y0;
    if (dy > 0) { sheet.style.transition = "none"; sheet.style.transform = `translateY(${dy}px)`; }
  }, { passive: true });
  sheet.addEventListener("touchend", () => {
    if (y0 == null) return;
    sheet.style.transition = ""; sheet.style.transform = "";
    if (dy > 90) closeSheets();
    y0 = null;
  });
}
const TEAM_SORTS = [["wins", false, "Más torneos ganados"], ["top8", false, "Más top 8"]];
const sortsFor = () => state.view === "teams6" ? [SORTS[0], ...TEAM_SORTS, ...SORTS.slice(1)] : SORTS;
const SORTS = [["teams", false, "Más equipos"], ["usage", false, "Más uso"], ["winrate", false, "Mayor % de victoria"], ["winrate", true, "Menor % de victoria"],
  ["games", false, "Más partidas"], ["delta", false, "▲ Lo que más sube"], ["delta", true, "▼ Lo que más baja"], ["sd", false, "Más variación"]];
function setupMobile() {
  swipeToClose($("#detail-card")); swipeToClose($("#sortsheet"));
  $("#backdrop").onclick = closeSheets;
  document.querySelectorAll(".sheet .x").forEach(b => b.onclick = closeSheets);
  $("#sortbtn").onclick = () => { paintSort(); openSheet("#sortsheet"); };
  $("#q2").oninput = e => { $("#q").value = e.target.value; state.q = e.target.value.trim().toLowerCase(); state.shown = 100; render(); };
  document.querySelectorAll("#bottombar button").forEach(b => b.onclick = () => {
    const v = b.dataset.v;
    if (v === "ladder") { if (state.scope !== "ladder") { state.scope = "ladder"; state.reg = null; load(); } return; }
    if (state.scope === "ladder") { state.scope = "torneos"; state.view = v; state.reg = null; load(); scrollTo(0, 0); return; }
    state.view = v; state.shown = 100; state.selected = null; state.sort = { key: "teams", asc: false }; render(); scrollTo(0, 0);
  });
  // cabecera fija en móvil: se reserva su altura completa para que encoger no mueva la página,
  // y se usan dos umbrales distintos para que no parpadee
  const head = $("header");
  const reserve = () => {
    if (!isMobile()) { document.body.style.paddingTop = ""; return; }
    const was = document.body.classList.contains("compact");
    document.body.classList.remove("compact");
    document.body.style.paddingTop = head.offsetHeight + "px";
    if (was) document.body.classList.add("compact");
  };
  reserve(); addEventListener("resize", reserve); MOBILE.addEventListener("change", reserve);
  addEventListener("scroll", () => {
    const c = document.body.classList.contains("compact");
    if (!c && scrollY > 80) document.body.classList.add("compact");
    else if (c && scrollY < 10) document.body.classList.remove("compact");
  }, { passive: true });
}
// fuentes con datos para la regulación actual (las da index.json)
const sources = () => ((index.regulations || []).find(r => r.regulation === state.reg) || {}).sources || [];
const dataDir = () => `data/${slug(state.reg)}/` + (state.src ? `src-${state.src}/` : "");
function setSrc(id) { if (id === state.src) return; state.src = id; state.selected = null; state.open = null; load(true); }
function paintSrc() {
  const opts = [["", "Todas"], ...sources().map(x => [x.id, x.label])];
  const html = opts.map(([id, l]) => `<button data-src="${id}" class="${state.src === id ? "on" : ""}">${l}</button>`).join("");
  $("#src").innerHTML = html; $("#srcopts").innerHTML = html;
  $("#src").hidden = state.scope === "ladder" || opts.length < 2;
  $("#srcbox").hidden = $("#src").hidden;
  document.querySelectorAll("#src button, #srcopts button").forEach(b => b.onclick = () => { setSrc(b.dataset.src); closeSheets(); });
}
function paintSort() {
  const opts = state.scope === "ladder" ? [["usage", false, "Más uso"], ["usage", true, "Menos uso"]] : sortsFor();
  $("#sortopts").innerHTML = opts.map(([k, a, l], i) =>
    `<button data-i="${i}" class="${state.sort.key === k && !!state.sort.asc === a ? "on" : ""}">${l}</button>`).join("");
  $("#sortopts").querySelectorAll("button").forEach(b => b.onclick = () => {
    const [k, a] = opts[+b.dataset.i]; state.sort = { key: k, asc: a }; state.shown = 100; render(); closeSheets(); scrollTo(0, 0);
  });
  $("#q2").value = $("#q").value;
}

async function getJSON(url) { const r = await fetch(url, { cache: "no-cache" }); if (!r.ok) throw new Error(url); return r.json(); }

function setupTheme() {
  const btn = $("#theme");
  const paint = () => btn.innerHTML = document.documentElement.dataset.theme === "dark" ? '☀<span class="lbl"> Modo claro</span>' : '☾<span class="lbl"> Modo oscuro</span>';
  btn.onclick = () => {
    const t = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = t;
    localStorage.setItem("tema", t);
    paint();
  };
  paint();
}

async function init() {
  setupTheme();
  setupTip();
  setupMobile();
  [index, ladder] = await Promise.all([getJSON("data/index.json"), getJSON("data/ladder.json").catch(() => ({}))]);
  $("#updated").textContent = "actualizado " + index.updated;
  const p = new URLSearchParams(location.hash.slice(1));
  state.scope = p.get("s") || "torneos";
  state.view = p.get("v") || "pokemon";
  state.reg = p.get("r");
  state.src = p.get("f") || "";
  state.minG = Math.max(0, parseInt(p.get("g")) || 0);
  const setMin = v => { state.minG = Math.max(0, parseInt(v) || 0); $("#ming").value = $("#ming2").value = state.minG || ""; state.shown = 100; render(); };
  $("#ming").value = $("#ming2").value = state.minG || "";
  $("#ming").oninput = e => setMin(e.target.value);
  $("#ming2").oninput = e => setMin(e.target.value);
  document.querySelectorAll("#scope button").forEach(b => b.onclick = () => { state.scope = b.dataset.scope; state.reg = null; state.view = "pokemon"; load(); });
  document.querySelectorAll("#view button").forEach(b => b.onclick = () => { if (b.disabled) return; state.view = b.dataset.view; state.shown = 100; state.selected = null; state.sort = { key: "teams", asc: false }; render(); });
  $("#q").oninput = e => { $("#q2").value = e.target.value; state.q = e.target.value.trim().toLowerCase(); state.shown = 100; render(); };
  $("#more").onclick = () => { state.shown += 200; render(); };
  document.querySelectorAll("[data-trend]").forEach(b => b.onclick = () => {
    state.sort = { key: "delta", asc: b.dataset.trend === "down" }; state.shown = 100; render();
  });
  load();
}

function regsForScope() { return ["M-D"]; }

async function load(keepView) {
  const regs = regsForScope();
  if (!state.reg || !regs.includes(state.reg)) state.reg = regs.includes(index.default) ? index.default : regs[0];
  document.querySelectorAll("#scope button").forEach(b => b.classList.toggle("on", b.dataset.scope === state.scope));
  state.selected = null; state.shown = 100;
  if (state.scope === "torneos") {
    if (state.src && !sources().some(x => x.id === state.src)) state.src = "";
    summary = await getJSON(dataDir() + "summary.json");
  } else {
    state.view = "pokemon";
  }
  state.open = null;
  state.sort = { key: state.scope === "ladder" ? "usage" : "teams", asc: false };
  render();
}

function rowsForView() {
  if (state.scope === "ladder") return (ladder[state.reg] || { pokemon: [] }).pokemon.map(p => ({ core: [p.name], usage: p.usage, teammates: p.teammates, items: p.items }));
  return summary[state.view];
}

function columns() {
  if (state.scope === "ladder") return [
    { key: "rank", label: "#", n: true }, { key: "core", label: "Pokémon" }, { key: "usage", label: "Uso", n: true },
    { key: "teammates", label: "Compañeros más comunes" }, { key: "items", label: "Objetos" }];
  const team = state.view === "teams6";
  const c = [{ key: "rank", label: "#", n: true }, { key: "core", label: state.view === "pokemon" ? "Pokémon" : team ? "Equipo" : "Core" },
    { key: "teams", label: team ? "Usado" : "Equipos", n: true }, { key: "usage", label: "Uso", n: true },
    { key: "games", label: "Partidas", n: true }, { key: "winrate", label: "% victoria", n: true },
    ...(team ? [{ key: "wins", label: "🏆 Ganados", n: true }, { key: "top8", label: "Top 8", n: true }] : []),
    ...(team ? [] : [{ key: "trend", label: "Uso por semana" }]), { key: "delta", label: "Δ uso", n: true },
    ...(team ? [] : [{ key: "sd", label: "Variación", n: true }])];
  return c;
}

function render() {
  document.querySelectorAll("#view button").forEach(b => {
    b.classList.toggle("on", b.dataset.view === state.view);
    b.disabled = state.scope === "ladder" && b.dataset.view !== "pokemon";
    b.style.opacity = b.disabled ? .35 : 1;
  });
  location.hash = new URLSearchParams({ s: state.scope, r: state.reg, v: state.view, ...(state.src ? { f: state.src } : {}), ...(state.minG ? { g: state.minG } : {}) }).toString();
  paintSrc();
  renderKpis();
  const cols = columns();
  let rows = rowsForView().map(r => ({ ...r, games: (r.w || 0) + (r.l || 0) + (r.t || 0) }));
  // ranking por uso para la columna #
  [...rows].sort((a, b) => (b.teams ?? b.usage) - (a.teams ?? a.usage)).forEach((r, i) => r.rank = i + 1);
  if (state.q) {
    const terms = state.q.split(/[\s,+]+/).filter(Boolean);
    rows = rows.filter(r => terms.every(t => r.core.some(m => m.toLowerCase().includes(t))));
  }
  if (state.minG && state.scope !== "ladder") rows = rows.filter(r => r.games >= state.minG);
  const { key, asc } = state.sort;
  rows.sort((a, b) => {
    const va = key === "core" ? a.core.join() : a[key], vb = key === "core" ? b.core.join() : b[key];
    if (va == null) return 1; if (vb == null) return -1;
    return (va < vb ? -1 : va > vb ? 1 : 0) * (asc ? 1 : -1);
  });
  const maxUsage = Math.max(...rows.map(r => r.usage || 0), 1);
  $("#tbl thead").innerHTML = "<tr>" + cols.map(c => `<th data-k="${c.key}" class="${c.n ? "n" : ""} ${key === c.key ? "sorted" + (asc ? " asc" : "") : ""}">${c.label}</th>`).join("") + "</tr>";
  $("#tbl thead").querySelectorAll("th").forEach(th => th.onclick = () => {
    const k = th.dataset.k; if (k === "teammates" || k === "items" || k === "trend") return;
    state.sort = { key: k, asc: state.sort.key === k ? !state.sort.asc : k === "core" || k === "rank" };
    render();
  });
  const body = rows.slice(0, state.shown).map(r => {
    const k = r.core.join(" + ");
    const cells = cols.map(c => {
      switch (c.key) {
        case "rank": return `<td class="n">${r.rank}</td>`;
        case "core": return `<td>${state.view === "pokemon" && state.scope === "torneos" ? '<span class="caret">▸</span>' : ""}${r.core.length > 1 ? icons(r.core) : mons(r.core)}</td>`;
        case "teams": return `<td class="n">${fmt(r.teams)}</td>`;
        case "usage": return `<td class="n">${pct(r.usage)}<span class="bar"><i style="width:${100 * r.usage / maxUsage}%"></i></span></td>`;
        case "games": return `<td class="n">${fmt(r.games)}</td>`;
        case "wins": return `<td class="n">${r.wins ? `<b class="trophy">🏆 ${r.wins}</b>` : "–"}</td>`;
        case "top8": return `<td class="n">${r.top8 || "–"}</td>`;
        case "winrate": return `<td class="n wr ${wrClass(r.winrate)}">${pct(r.winrate)}</td>`;
        case "items": return `<td class="items">${(r.items || []).slice(0, 3).map(i => i[0]).join(", ")}</td>`;
        case "trend": return `<td>${spark(r.weekly)}</td>`;
        case "delta": return `<td class="n delta ${r.delta > 0 ? "up" : r.delta < 0 ? "down" : ""}">${r.delta == null ? "–" : (r.delta > 0 ? "▲ +" : r.delta < 0 ? "▼ " : "") + r.delta.toLocaleString("es-ES", { maximumFractionDigits: 2 })}</td>`;
        case "sd": return `<td class="n">${r.sd == null ? "–" : r.sd.toLocaleString("es-ES", { maximumFractionDigits: 2 })}</td>`;
        case "teammates": return `<td>${icons((r.teammates || []).slice(0, 5).map(t => t[0]))}</td>`;
      }
    }).join("");
    const open = state.open === k && state.view === "pokemon" && state.scope === "torneos";
    return `<tr data-k="${k}" class="${state.selected === k ? "sel" : ""} ${open ? "open" : ""}">${cells}</tr>` +
      (open ? `<tr class="expand"><td colspan="${cols.length}">${setsHTML(r)}</td></tr>` : "");
  }).join("");
  $("#cards").innerHTML = rows.slice(0, state.shown).map(r => cardHTML(r, maxUsage)).join("") || `<p class="hint">Sin resultados.</p>`;
  $("#cards").querySelectorAll(".mcard").forEach(c => c.onclick = () => {
    const k = c.dataset.k;
    select(k, rows.find(r => r.core.join(" + ") === k));
  });
  const lab = (state.scope === "ladder" ? [["usage", false, "Más uso"], ["usage", true, "Menos uso"]] : sortsFor()).find(([k, a]) => k === state.sort.key && a === !!state.sort.asc);
  const srcLab = state.scope !== "ladder" && state.src ? (sources().find(x => x.id === state.src) || {}).label : "";
  $("#sortlbl").textContent = (lab ? lab[2] : "Ordenar") + (srcLab ? ` · ${srcLab}` : "") + (state.q ? ` · "${state.q}"` : "") + (state.minG && state.scope !== "ladder" ? ` · ${state.minG}+ partidas` : "");
  document.querySelectorAll("#bottombar button").forEach(b => b.classList.toggle("on", state.scope === "ladder" ? b.dataset.v === "ladder" : b.dataset.v === state.view));
  $("#tbl tbody").innerHTML = body || `<tr><td colspan="${cols.length}" class="hint">Sin resultados.</td></tr>`;
  $("#more").hidden = rows.length <= state.shown;
  $("#more").textContent = `Ver más (${fmt(rows.length - state.shown)} restantes)`;
  $("#tbl tbody").querySelectorAll("tr[data-k]").forEach(tr => tr.onclick = () => {
    const k = tr.dataset.k;
    if (state.view === "pokemon" && state.scope === "torneos") { state.open = state.open === k ? null : k; state.selected = k; render(); }
    select(k, rows.find(r => r.core.join(" + ") === k));
  });
  renderEvents();
  if (!state.selected) $("#detail").innerHTML = state.scope === "ladder"
    ? `<p class="hint">El ladder solo da uso y compañeros. El % de victoria y los matchups salen de los torneos.</p>`
    : `<p class="hint">Pulsa una fila para ver contra qué gana y contra qué pierde.</p>`;
}

function cardHTML(r, maxUsage) {
  const k = r.core.join(" + ");
  const multi = r.core.length > 1;
  const top = `<div class="mc-top"><span class="rk">${r.rank}</span>${multi ? icons(r.core) : mons(r.core)}</div>` +
    (multi ? `<div class="mc-names">${r.core.join(" · ")}</div>` : "");
  if (state.scope === "ladder") return `<div class="mcard" data-k="${k}">${top}<div class="mc-stats"><div><b>${pct(r.usage)}</b><span>uso</span></div>` +
    `<div class="mc-wide">${icons((r.teammates || []).slice(0, 5).map(t => t[0]))}<span>compañeros</span></div></div></div>`;
  return `<div class="mcard ${state.selected === k ? "sel" : ""}" data-k="${k}">${top}<div class="mc-stats">` +
    `<div><b>${pct(r.usage)}</b><span>uso · ${fmt(r.teams)} eq.</span><i class="bar"><i style="width:${100 * r.usage / maxUsage}%"></i></i></div>` +
    `<div><b class="wr ${wrClass(r.winrate)}">${pct(r.winrate)}</b><span>victoria · ${fmt(r.games)} part.</span></div>` +
    (state.view === "teams6" ? `<div><b>${r.wins ? "🏆 " + r.wins : "–"}</b><span>torneos ganados · ${r.top8 || 0} top 8</span></div>` : "") +
    `<div class="mc-trend">${spark(r.weekly)}<b class="delta ${r.delta > 0 ? "up" : r.delta < 0 ? "down" : ""}">${deltaTxt(r.delta)}</b></div>` +
    `</div></div>`;
}

function spark(series) {
  if (!series || series.length < 2) return "";
  const W = 90, H = 26, us = series.map(s => s[0]), lo = Math.min(...us), hi = Math.max(...us), span = hi - lo || 1;
  const y = u => hi === lo ? H / 2 : H - 3 - (H - 6) * (u - lo) / span;
  const pts = us.map((u, i) => `${(i * W / (us.length - 1)).toFixed(1)},${y(u).toFixed(1)}`).join(" ");
  const last = pts.split(" ").pop().split(",");
  return `<svg class="spark" width="${W}" height="${H}" viewBox="0 -2 ${W} ${H + 2}"><polyline points="${pts}"/><circle cx="${last[0]}" cy="${last[1]}" r="2.5"/></svg>`;
}

function weeklyHTML(r) {
  if (!r.weekly || !summary.weeks) return "";
  const lab = w => new Date(w + "T00:00:00").toLocaleDateString("es-ES", { day: "numeric", month: "short" });
  return `<div><h4>Por semana</h4><table class="wk"><thead><tr><th>Semana del</th><th class="n">Uso</th><th class="n">% victoria</th><th class="n">Equipos totales</th></tr></thead><tbody>` +
    summary.weeks.map((w, i) => `<tr><td>${lab(w)}</td><td class="n">${pct(r.weekly[i][0])}</td><td class="n wr ${wrClass(r.weekly[i][1])}">${pct(r.weekly[i][1])}</td><td class="n">${fmt(summary.week_teams[i])}</td></tr>`).join("") +
    `</tbody></table></div>`;
}

function setsHTML(r) {
  const list = (title, arr) => `<div><h4>${title}</h4>${(arr || []).filter(([, p]) => p >= 0.5).map(([x, p]) =>
    `<div class="sl"><b>${x}</b><span class="bar"><i style="width:${p}%"></i></span><span>${pct(p)}</span></div>`).join("") || '<p class="hint">Sin datos</p>'}</div>`;
  return `<div class="sets">${list("Objetos", r.items)}${list("Movimientos", r.moves)}${list("Habilidades", r.abilities)}</div>`;
}

function renderKpis() {
  const n = $("#notice");
  if (state.scope === "ladder") {
    const l = ladder[state.reg];
    if (!l) {
      $("#kpis").innerHTML = "";
      n.hidden = false;
      n.textContent = "Smogon todavía no ha publicado estadísticas de ladder de M-D. Suelen salir a principios de cada mes; en cuanto aparezcan, se mostrarán aquí.";
      return;
    }
    $("#kpis").innerHTML = kpi(l.month, "mes de las estadísticas") + kpi(fmt(l.battles), "partidas de ladder") + kpi("1760+", "rating mínimo");
    n.hidden = !!ladder[index.default];
    n.textContent = `Todavía no hay estadísticas de ladder de ${index.default}. Se muestran las de ${state.reg}.`;
    return;
  }
  const s = summary;
  $("#kpis").innerHTML = kpi(fmt(s.events.length), "torneos") + kpi(fmt(s.teams), "equipos") + kpi(fmt(s.matches), "partidas con rival conocido") + kpi(fmt(s.pokemon.length), "Pokémon distintos") + kpi(fmt((s.weeks || []).length), "semanas con datos");
  if (s.matches === 0) {
    n.hidden = false;
    n.textContent = `De ${s.regulation} todavía hay pocos datos y ningún torneo con rondas. El % de victoria sale del récord final de cada equipo, y los matchups aparecerán cuando haya torneos con rondas (por ejemplo, Birmingham).`;
  } else n.hidden = true;
}
const kpi = (b, s) => `<div class="kpi"><b>${b}</b><span>${s}</span></div>`;

function renderEvents() {
  const card = $("#events-card");
  if (state.scope === "ladder") { card.hidden = true; return; }
  card.hidden = false;
  $("#events tbody").innerHTML = summary.events.map(e => `<tr><td>${e.date}</td><td><a href="${e.url}" target="_blank" rel="noopener">${e.name}</a></td><td class="n">${fmt(e.players)}</td><td>${e.source}</td><td>${e.rounds ? "sí" : "no"}</td></tr>`).join("");
}

async function select(k, row) {
  if (state.scope === "ladder") {
    state.selected = k;
    $("#detail").innerHTML = `<h3>${mons(row.core)}</h3><p class="meta">Uso en ladder: ${pct(row.usage)}</p><h4>Compañeros más comunes</h4>` +
      `<table><tbody>${row.teammates.map(t => `<tr><td>${mon(t[0])}</td></tr>`).join("")}</tbody></table>`;
    render(); if (isMobile()) openSheet("#detail-card"); return;
  }
  state.selected = k;
  if (isMobile()) { document.querySelectorAll(".mcard").forEach(c => c.classList.toggle("sel", c.dataset.k === k)); openSheet("#detail-card"); }
  document.querySelectorAll("#tbl tbody tr").forEach(tr => tr.classList.toggle("sel", tr.dataset.k === k));
  const url = `${dataDir()}m/${shardOf(k, summary.shards || 256)}.json`;
  $("#detail").innerHTML = `<p class="hint">Cargando…</p>`;
  try { shardCache[url] = shardCache[url] || await getJSON(url); } catch { shardCache[url] = {}; }
  const m = shardCache[url][k];
  let html = `<h3>${mons(row.core)}</h3><p class="meta">${fmt(row.teams)} equipos · ${pct(row.usage)} de uso · ${pct(row.winrate)} de victorias en ${fmt(row.w + row.l + row.t)} partidas</p>` + weeklyHTML(row).replace("<div>", '<div class="wkbox">');
  if (isMobile() && state.view === "pokemon") html += `<details class="setsbox"><summary><h4>Objetos, movimientos y habilidades</h4></summary>${setsHTML(row)}</details>`;
  if (state.view === "teams6") html += resultsHTML(row);
  if (m && m.fill) html += fillHTML(m);
  if (!m || !m.vs_pokemon) {
    const few = row.teams < (summary.min_teams_mu || 5);
    $("#detail").innerHTML = html + `<p class="hint">${few
      ? `Este core lo llevan solo ${row.teams} equipo(s). Los matchups se calculan a partir de ${summary.min_teams_mu || 5} equipos, porque con menos no hay partidas suficientes.`
      : "No hay partidas con rival conocido para este core todavía."}</p>`;
    return;
  }
  const blocks = [["Contra Pokémon rivales", m.vs_pokemon, x => mon(x), 20],
                  ["Contra parejas rivales", m.vs_pairs, x => mons(x.split(" + ")), 15],
                  ["Contra tríos rivales", m.vs_trios, x => mons(x.split(" + ")), 10],
                  ["Contra cuartetos rivales", m.vs_quads, x => mons(x.split(" + ")), 10]];
  html += blocks.filter(b => b[1] && b[1].length).map(b => matchupBlock(b[0], b[1], b[2], b[3], false)).join("");
  $("#detail").innerHTML = html;
  $("#detail").querySelectorAll("table.mu").forEach(t => {
    t.querySelectorAll("th").forEach(th => th.onclick = () => sortMu(t, th.dataset.i));
  });
}

function fillHTML(m) {
  const line = (label, p) => `<tr><td>${label}</td><td class="n">${pct(p)}</td><td class="barcell"><span class="bar"><i style="width:${p}%"></i></span></td></tr>`;
  return `<div class="fill"><h4>Quién completa el equipo</h4><p class="meta">En los ${fmt(m.fill_n)} equipos de 6 que llevan este cuarteto, con qué frecuencia aparece cada Pokémon en los 2 huecos libres.</p>` +
    `<table><tbody>${m.fill.map(([x, p]) => line(mon(x), p)).join("")}</tbody></table>` +
    `<h4>Parejas que lo completan</h4><table><tbody>${m.fill_pairs.map(([x, p]) => line(icons(x.split(" + ")), p)).join("")}</tbody></table></div>`;
}

function resultsHTML(row) {
  const res = row.results || [];
  let h = `<div class="results"><h4>Resultados en torneos</h4><p class="meta">${row.wins ? `Ha ganado ${row.wins} torneo${row.wins > 1 ? "s" : ""}` : "No ha ganado ningún torneo"} y ha entrado ${row.top8 || 0} ${row.top8 === 1 ? "vez" : "veces"} en el top 8. Aparece en ${fmt(row.events)} torneo${row.events === 1 ? "" : "s"} o jornadas.</p>`;
  if (res.length) h += `<table><thead><tr><th class="n">Puesto</th><th>Jugador</th><th>Torneo</th></tr></thead><tbody>` +
    res.map(([p, who, ev, date, url]) => `<tr><td class="n">${p === 1 ? "🏆 1" : p}</td><td>${esc(who)}</td><td><a href="${url}" target="_blank" rel="noopener">${esc(ev)}</a><div class="meta">${date}</div></td></tr>`).join("") + `</tbody></table>`;
  return h + `</div>`;
}
const esc = x => String(x).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

// mismo hash que collector/stats.py (FNV-1a 32 bits sobre UTF-8)
function shardOf(k, n) {
  let h = 0x811c9dc5;
  for (const b of new TextEncoder().encode(k)) { h ^= b; h = Math.imul(h, 0x01000193) >>> 0; }
  return h % n;
}

function matchupBlock(title, list, label, MIN, open) {
  const rated = list.map(([o, g, w, t]) => ({ o, g, wr: 100 * (w + t / 2) / g }));
  const solid = rated.filter(x => x.g >= MIN);
  const best = [...solid].sort((a, b) => b.wr - a.wr).slice(0, 3);
  const worst = [...solid].sort((a, b) => a.wr - b.wr).slice(0, 3);
  const line = (x) => `<tr><td>${label(x.o)}</td><td class="n">${fmt(x.g)}</td><td class="n wr ${wrClass(x.wr)}">${pct(x.wr)}</td></tr>`;
  let h = `<details ${open ? "open" : ""}><summary><h4>${title}</h4></summary>`;
  if (solid.length >= 4) {
    h += `<table><tbody><tr><td colspan="3" class="meta">Mejores (rivales con ${MIN}+ partidas)</td></tr>${best.map(line).join("")}` +
         `<tr><td colspan="3" class="meta">Peores</td></tr>${worst.map(line).join("")}</tbody></table>`;
  }
  h += `<table class="mu"><thead><tr><th data-i="0">Rival</th><th data-i="1" class="n sorted">Partidas</th><th data-i="2" class="n">% victoria</th></tr></thead><tbody>` +
       rated.map(x => `<tr data-g="${x.g}" data-wr="${x.wr}" data-o="${x.o}">${line(x).slice(4, -5)}</tr>`).join("") + `</tbody></table></details>`;
  return h;
}

function sortMu(table, i) {
  const tb = table.tBodies[0], rows = [...tb.rows];
  const th = table.tHead.rows[0].cells[i];
  const asc = th.classList.contains("sorted") && !th.classList.contains("asc");
  [...table.tHead.rows[0].cells].forEach(c => c.classList.remove("sorted", "asc"));
  th.classList.add("sorted"); if (asc) th.classList.add("asc");
  const get = r => i == 0 ? r.dataset.o : i == 1 ? +r.dataset.g : +r.dataset.wr;
  rows.sort((a, b) => (get(a) < get(b) ? -1 : get(a) > get(b) ? 1 : 0) * (asc ? 1 : -1));
  rows.forEach(r => tb.appendChild(r));
}

init().catch(e => { document.body.insertAdjacentHTML("beforeend", `<p class="notice">No se pudieron cargar los datos: ${e.message}</p>`); });

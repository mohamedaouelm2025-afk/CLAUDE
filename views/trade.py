import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from lib.config import APP_NAME
from lib.events_fr import COUNTRIES_FR, EVENTS_FR
from lib.i18n import lang
from lib.theme import BAR, PALETTE, style

ROOT = Path(__file__).resolve().parent.parent
EXPLORER = ROOT / "assets" / "trade" / "index.html"


def tx(en: str, fr: str) -> str:
    return fr if lang() == "fr" else en


# ---- header (language switch first, so everything below uses the new language) ----
head, lang_col = st.columns([5, 1], vertical_alignment="center")
with lang_col:
    sel = st.segmented_control(
        "Language / Langue", ["EN", "FR"], default="FR" if lang() == "fr" else "EN",
        label_visibility="collapsed", key="language_switch",
    )
    new_lang = "fr" if sel == "FR" else "en" if sel == "EN" else lang()
    if new_lang != st.session_state.get("lang", "en"):
        st.session_state["lang"] = new_lang
with head:
    st.title(APP_NAME, anchor=False)
    st.markdown(f"<div class='subtitle'>{tx('International economics 2026', 'Économie internationale 2026')}</div>", unsafe_allow_html=True)

st.markdown("<div class='hdr-rule'><span></span></div>", unsafe_allow_html=True)


@st.cache_data
def load_trade() -> dict:
    return json.loads((ROOT / "data" / "trade.json").read_text(encoding="utf-8"))


def name_map(data: dict) -> dict:
    names = {c["id"]: c["name"] for c in data["countries"]}
    if lang() == "fr":
        names = {i: COUNTRIES_FR.get(n, n) for i, n in names.items()}
    return names


def event_text(e: dict) -> tuple[str, str]:
    if lang() == "fr" and e["id"] in EVENTS_FR:
        return EVENTS_FR[e["id"]]["date"], EVENTS_FR[e["id"]]["title"]
    return e["date"], e["title"]


def show_explorer(height: int = 2300) -> None:
    try:
        html = EXPLORER.read_text(encoding="utf-8")
    except OSError as exc:
        st.error(tx("The interactive map could not be loaded.", "La carte interactive n’a pas pu être chargée."))
        st.exception(exc)
        return
    html = html.replace("__MAP_LANG__", lang())
    html = html.replace('<html lang="en" data-theme="light">', f'<html lang="{lang()}" data-theme="light">', 1)
    if hasattr(st, "iframe"):
        st.iframe(html, height=height)
    else:  # older Streamlit
        import streamlit.components.v1 as components

        components.html(html, height=height, scrolling=False)


tab_map, tab_data, tab_sanc = st.tabs([
    f":material/public: {tx('Interactive map', 'Carte interactive')}",
    f":material/query_stats: {tx('Data explorer', 'Explorateur de données')}",
    f":material/gavel: {tx('Events & sanctions', 'Événements et sanctions')}",
])

with tab_map:
    show_explorer()

# ------------------------------------------------------------------ shared helpers
GROUP = {"North America": "am", "South America": "am", "Europe": "eu", "Europe & Central Asia": "eu",
         "East Asia": "as", "South Asia": "as", "Southeast Asia": "as", "Middle East": "me", "Africa": "me", "Oceania": "oc"}
GROUP_COLOR = {"am": "#1B4A7A", "eu": "#2F9468", "as": "#E0932E", "me": "#D04F4F", "oc": "#8F73B0"}


def group_label(g: str) -> str:
    return {"am": tx("Americas", "Amériques"), "eu": tx("Europe", "Europe"), "as": tx("Asia", "Asie"),
            "me": tx("Middle East & Africa", "Moyen-Orient et Afrique"), "oc": tx("Oceania", "Océanie")}[g]


def spark(vals, color, w=130, h=36):
    v = [x for x in vals if x == x]
    if len(v) < 2:
        return ""
    lo, hi = min(v), max(v)
    pts = " ".join(f"{k * w / (len(v) - 1):.1f},{h - 3 - (x - lo) / ((hi - lo) or 1) * (h - 6):.1f}" for k, x in enumerate(v))
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}"><polyline points="{pts}" fill="none" '
            f'stroke="{color}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/></svg>')


def kpi_card(name, year, value, unit, delta, color, series):
    cls = "up" if delta >= 0 else "down"
    arrow = "▲" if delta >= 0 else "▼"
    return (f'<div class="kpi" style="--c:{color}"><div class="kpi-n">{name} · {year}</div>'
            f'<div class="kpi-v">{value:,.0f} <small>{unit}</small></div>'
            f'<div class="kpi-row"><span class="pill {cls}">{arrow} {delta:+.1%}</span>{spark(series, color)}</div></div>')


def race_fig(data, names, ind, label, top=10):
    ids = [c["id"] for c in data["countries"]]
    grp = {c["id"]: GROUP[c["region"]] for c in data["countries"]}
    frames, mx = [], 0
    for yi, y in enumerate(data["years"]):
        rows = sorted(((i, data["ind"][i][ind][yi]) for i in ids if data["ind"][i][ind][yi] is not None),
                      key=lambda r: -r[1])[:top]
        if not rows:
            continue
        mx = max(mx, rows[0][1])
        frames.append(go.Frame(name=str(y), data=[go.Bar(
            x=[r[1] for r in rows], y=list(range(len(rows))), orientation="h",
            text=[f"{names[r[0]]} · {r[1]:,.0f}" for r in rows], textposition="inside", insidetextanchor="start",
            textfont=dict(color="#ffffff", size=14), marker_color=[GROUP_COLOR[grp[r[0]]] for r in rows],
            hoverinfo="skip")]))
    if not frames:
        return go.Figure()
    fig = go.Figure(data=frames[0].data, frames=frames)
    steps = [dict(method="animate", label=f.name, args=[[f.name], dict(mode="immediate",
             frame=dict(duration=380, redraw=True), transition=dict(duration=300, easing="cubic-in-out"))]) for f in frames]
    fig.update_layout(
        template="plotly_white", height=470, margin=dict(l=10, r=10, t=10, b=10), showlegend=False,
        font=dict(family="Public Sans, Arial, sans-serif", color="#273444"),
        xaxis=dict(range=[0, mx * 1.08], showgrid=True, gridcolor="#EDF1F5", title=label),
        yaxis=dict(range=[top - 0.5, -0.5], showticklabels=False, showgrid=False),
        updatemenus=[dict(type="buttons", direction="left", x=0.0, y=-0.02, xanchor="left", yanchor="top", showactive=False,
                          buttons=[dict(label="▶  " + tx("Play", "Lecture"), method="animate",
                                        args=[None, dict(frame=dict(duration=380, redraw=True), fromcurrent=True,
                                                         transition=dict(duration=300, easing="cubic-in-out"))]),
                                   dict(label="❚❚  " + tx("Pause", "Pause"), method="animate",
                                        args=[[None], dict(mode="immediate", frame=dict(duration=0, redraw=False),
                                                           transition=dict(duration=0))])])],
        sliders=[dict(active=0, x=0.16, len=0.84, y=-0.02, yanchor="top", steps=steps,
                      currentvalue=dict(prefix=tx("Year: ", "Année : "), font=dict(size=16)),
                      pad=dict(t=6, b=0), tickcolor="#B8C5D3", font=dict(size=10))],
    )
    return fig


# ------------------------------------------------------------------ data explorer
with tab_data:
    data = load_trade()
    years = data["years"]
    names = name_map(data)
    ids = list(names)
    IND = {"gdp": tx("GDP", "PIB"), "x": tx("Exports", "Exportations"), "m": tx("Imports", "Importations")}
    MODES = {"lvl": tx("Level", "Niveau"), "idx": "1990 = 100", "gr": tx("Growth %", "Croissance %")}
    PRESETS = {"G7": ["USA", "JPN", "DEU", "GBR", "FRA", "ITA", "CAN"], "BRICS": ["BRA", "RUS", "IND", "CHN", "ZAF"],
               "Asia": ["CHN", "JPN", "KOR", "IND", "IDN"], "Europe": ["DEU", "FRA", "GBR", "ITA", "ESP", "NLD"],
               "Gulf": ["SAU", "ARE", "QAT"], "Top 4": ["USA", "CHN", "DEU", "JPN"]}
    PRESET_LABEL = {"G7": "G7", "BRICS": "BRICS", "Asia": tx("Asia", "Asie"), "Europe": "Europe", "Gulf": tx("Gulf", "Golfe"),
                    "Top 4": tx("Top 4", "Top 4")}

    def apply_preset():
        k = st.session_state.get("preset")
        if k:
            st.session_state["countries"] = [i for i in PRESETS[k] if i in names]

    st.pills(tx("Quick groups", "Groupes rapides"), list(PRESETS), format_func=PRESET_LABEL.get, key="preset",
             on_change=apply_preset)
    c1, c2, c3 = st.columns([3, 2, 2])
    chosen = c1.multiselect(
        tx("Countries", "Pays"), ids, default=[i for i in PRESETS["Top 4"] if i in names],
        format_func=lambda i: names[i], key="countries",
    )
    ind = c2.selectbox(tx("Indicator", "Indicateur"), list(IND), format_func=IND.get, key="ind")
    mode = c3.segmented_control(tx("View", "Affichage"), list(MODES), format_func=MODES.get, default="lvl", key="mode") or "lvl"
    o1, o2, _ = st.columns([1, 1, 3])
    logy = o1.toggle(tx("Log scale", "Échelle log"), key="logy", disabled=mode != "lvl")
    show_ev = o2.toggle(tx("Show events", "Afficher les événements"), key="show_ev")

    if not chosen:
        st.info(tx("Choose at least one country.", "Choisissez au moins un pays."))
    else:
        color_of = {i: PALETTE[n % len(PALETTE)] for n, i in enumerate(chosen)}
        lvl = pd.DataFrame({names[i]: data["ind"][i][ind] for i in chosen}, index=years).astype(float)

        cards = []
        for i in chosen[:4]:
            s_ = lvl[names[i]].dropna()
            if len(s_) >= 2:
                cards.append(kpi_card(names[i], s_.index[-1], s_.iloc[-1], tx("bn US$", "Md US$"),
                                      s_.iloc[-1] / s_.iloc[-2] - 1, color_of[i], list(s_.values)))
        if cards:
            st.markdown(f"<div class='kpi-grid'>{''.join(cards)}</div>", unsafe_allow_html=True)

        if mode == "idx":
            view = lvl.div(lvl.apply(lambda c: c.dropna().iloc[0] if c.notna().any() else float("nan"))) * 100
            ytitle = f"{IND[ind]} (1990 = 100)"
        elif mode == "gr":
            view = lvl.pct_change() * 100
            ytitle = f"{IND[ind]} — {tx('annual growth %', 'croissance annuelle %')}"
        else:
            view, ytitle = lvl, f"{IND[ind]} ({tx('US$ bn', 'milliards US$')})"

        long = view.reset_index(names="year").melt("year", var_name="country", value_name="v").dropna()
        cmap = {names[i]: color_of[i] for i in chosen}
        fig = px.line(long, x="year", y="v", color="country", color_discrete_map=cmap)
        fig.update_traces(line=dict(width=3), hovertemplate="%{y:,.1f}")
        fig = style(fig, legend=True)
        fig.update_layout(hovermode="x unified", legend_title_text="", xaxis_title=None, yaxis_title=ytitle,
                          xaxis_rangeslider_visible=True, height=520, legend=dict(orientation="h", y=1.08, x=0))
        if logy and mode == "lvl":
            fig.update_yaxes(type="log")
        if show_ev:
            for e in data["events"]:
                fig.add_vline(x=e["year"], line_width=1, line_dash="dot", line_color="#B8C5D3",
                              annotation_text=event_text(e)[1][:28], annotation_textangle=-90,
                              annotation_font_size=9, annotation_position="top")
        st.plotly_chart(fig, width="stretch")
        if data.get("prelim"):
            st.caption(tx(f"{data['prelim']} figures are preliminary. Taiwan values are approximate.",
                          f"Les chiffres de {data['prelim']} sont provisoires. Les valeurs de Taïwan sont approximatives."))

    st.markdown("<div class='sect'>" + tx("Race of the economies", "La course des économies") + "</div>", unsafe_allow_html=True)
    st.caption(tx("Top 10 by the selected indicator, 1990 to 2025. Press play or drag the year.",
                  "Top 10 selon l’indicateur choisi, de 1990 à 2025. Lancez la lecture ou faites glisser l’année."))
    st.plotly_chart(race_fig(data, names, ind, f"{IND[ind]} ({tx('US$ bn', 'milliards US$')})"), width="stretch", key=f"race_{ind}_{lang()}")
    st.markdown("<div class='legend-chips'>" + "".join(
        f"<span><i style='background:{GROUP_COLOR[g]}'></i>{group_label(g)}</span>" for g in GROUP_COLOR) + "</div>",
        unsafe_allow_html=True)

    st.markdown("<div class='sect'>" + tx("Top trading partners", "Principaux partenaires commerciaux") + "</div>", unsafe_allow_html=True)
    p1, p2, p3 = st.columns(3)
    focus = p1.selectbox(tx("Country", "Pays"), ids, index=ids.index("USA") if "USA" in ids else 0,
                         format_func=lambda i: names[i], key="partner_country")
    year = p2.select_slider(tx("Year", "Année"), options=years, value=years[-1], key="partner_year")
    direction = p3.segmented_control(tx("Direction", "Sens"), ["x", "m"], default="x", key="direction",
                                     format_func={"x": tx("Exports to", "Exportations vers"),
                                                  "m": tx("Imports from", "Importations depuis")}.get) or "x"
    yi = years.index(year)
    rows = []
    for f in data["flows"]:
        v = f["v"][yi] if yi < len(f["v"]) else None
        if v is None:
            continue
        if direction == "x" and f["e"] == focus:
            rows.append({"p": names.get(f["i"], f["i"]), "v": v})
        elif direction == "m" and f["i"] == focus:
            rows.append({"p": names.get(f["e"], f["e"]), "v": v})
    if rows:
        top = pd.DataFrame(rows).nlargest(10, "v").sort_values("v")
        bar = px.bar(top, x="v", y="p", orientation="h", color="v", text_auto=".1f",
                     color_continuous_scale=["#B5C9DD", BAR])
        bar = style(bar)
        bar.update_layout(coloraxis_showscale=False, xaxis_title=tx("US$ bn", "milliards US$"), yaxis_title=None, height=420)
        st.plotly_chart(bar, width="stretch")
    else:
        st.info(tx(f"No flow data for {names[focus]} in {year}.", f"Pas de données de flux pour {names[focus]} en {year}."))

# ------------------------------------------------------------------ events
with tab_sanc:
    data = load_trade()
    years = data["years"]
    nm = name_map(data)
    flows = {f"{f['e']}>{f['i']}": f["v"] for f in data["flows"]}
    TYPES = {"tariff": tx("Tariffs", "Droits de douane"), "sanctions": tx("Sanctions & conflict", "Sanctions et conflits"),
             "agreement": tx("Agreements", "Accords"), "shock": tx("Shocks", "Chocs")}
    COLORS = {"tariff": "#E0932E", "sanctions": "#D04F4F", "agreement": "#2F9468", "shock": "#8F73B0"}

    picked = st.pills(tx("Event type", "Type d’événement"), list(TYPES), selection_mode="multi",
                      default=list(TYPES), format_func=TYPES.get, key="evtypes")
    events = sorted((e for e in data["events"] if e["type"] in (picked or [])), key=lambda e: e["year"])
    if not events:
        st.info(tx("Pick at least one event type.", "Choisissez au moins un type d’événement."))
    else:
        order = [e["id"] for e in events]
        if st.session_state.get("ev_pick") not in order:
            st.session_state["ev_pick"] = order[0]
        pick = st.session_state["ev_pick"]

        st.caption(tx("Click an event on the timeline, or use the arrows.", "Cliquez sur un événement de la frise, ou utilisez les flèches."))
        fig = go.Figure(go.Scatter(
            x=[e["year"] for e in events], y=[TYPES[e["type"]] for e in events], mode="markers",
            marker=dict(size=[34 if e["id"] == pick else 20 for e in events], color=[COLORS[e["type"]] for e in events],
                        line=dict(width=[4 if e["id"] == pick else 2 for e in events],
                                  color=["#1B4A7A" if e["id"] == pick else "#ffffff" for e in events])),
            customdata=[[e["id"]] for e in events],
            text=[event_text(e)[1] for e in events],
            hovertemplate="<b>%{text}</b><br>%{x}<extra></extra>"))
        fig.update_traces(unselected=dict(marker=dict(opacity=1)), selected=dict(marker=dict(opacity=1)))
        fig = style(fig)
        fig.update_layout(height=250, xaxis_title=None, yaxis_title=None, clickmode="event+select", dragmode=False)
        fig.update_xaxes(range=[1989, 2026])
        fig.update_yaxes(categoryorder="array", categoryarray=[TYPES[k] for k in reversed(list(TYPES))])
        evt = st.plotly_chart(fig, width="stretch", on_select="rerun", selection_mode="points", key="evtl")
        sel = (evt.selection.points if evt and evt.selection else [])
        if sel:
            sid = sel[0]["customdata"][0]
            if sid != st.session_state.get("ev_lastsel"):
                st.session_state["ev_lastsel"] = sid
                if sid in order:
                    st.session_state["ev_pick"] = sid
                    st.rerun()

        def go_to(step):
            cur = order.index(st.session_state["ev_pick"])
            st.session_state["ev_pick"] = order[(cur + step) % len(order)]

        b1, b2, _ = st.columns([1, 1, 6])
        b1.button("", icon=":material/chevron_left:", on_click=go_to, args=(-1,), key="ev_prev", width="stretch")
        b2.button("", icon=":material/chevron_right:", on_click=go_to, args=(1,), key="ev_next", width="stretch")

        e = next(x for x in events if x["id"] == st.session_state["ev_pick"])
        date, title = event_text(e)
        st.markdown(
            f"<div class='evcard' style='--c:{COLORS[e['type']]}'><span class='evtag'>{TYPES[e['type']]}</span>"
            f"<div class='evdate'>{date}</div><h2>{title}</h2><p>{e['text']}</p></div>", unsafe_allow_html=True)

        yb, ya = e["before"], e["after"]
        rows = []
        for key in e.get("corridors", []):
            v = flows.get(key)
            if not v or yb not in years or ya not in years:
                continue
            b, a = v[years.index(yb)], v[years.index(ya)]
            if b is None or a is None:
                continue
            src, dst = key.split(">")
            rows.append({"route": f"{nm.get(src, src)} → {nm.get(dst, dst)}", "b": round(b, 1), "a": round(a, 1)})
        if rows:
            st.markdown("<div class='sect'>" + tx(f"Affected corridors, {yb} → {ya}", f"Corridors concernés, {yb} → {ya}") + "</div>",
                        unsafe_allow_html=True)
            cols = st.columns(min(len(rows), 4))
            for col, r in zip(cols, rows):
                col.metric(r["route"], f"{r['a']:,.0f} {tx('bn US$', 'Md US$')}",
                           f"{(r['a'] - r['b']) / r['b']:+.0%}" if r["b"] else None)
            df = pd.DataFrame(rows)
            cb = go.Figure([go.Bar(name=str(yb), x=df["route"], y=df["b"], marker_color="#B5C9DD", text=df["b"], texttemplate="%{text:.0f}"),
                            go.Bar(name=str(ya), x=df["route"], y=df["a"], marker_color=COLORS[e["type"]], text=df["a"], texttemplate="%{text:.0f}")])
            cb = style(cb, legend=True)
            cb.update_layout(barmode="group", height=320, yaxis_title=tx("US$ bn", "milliards US$"), legend_title_text="")
            st.plotly_chart(cb, width="stretch", key=f"ev_{e['id']}_{lang()}")

        wx = data["world"]["x"]
        wf = go.Figure(go.Scatter(x=years, y=wx, mode="lines", fill="tozeroy", line=dict(color="#1B4A7A", width=2.5),
                                  fillcolor="rgba(27,74,122,.12)", hovertemplate="%{x}: %{y:,.0f}<extra></extra>"))
        wf.add_vrect(x0=yb, x1=ya, fillcolor=COLORS[e["type"]], opacity=0.16, line_width=0)
        wf.add_vline(x=e["year"], line_color=COLORS[e["type"]], line_width=2, line_dash="dot")
        wf = style(wf)
        wf.update_layout(height=230, yaxis_title=tx("World exports, US$ bn", "Exportations mondiales, Md US$"), xaxis_title=None)
        st.markdown("<div class='sect'>" + tx("World trade around the event", "Le commerce mondial autour de l’événement") + "</div>",
                    unsafe_allow_html=True)
        st.plotly_chart(wf, width="stretch", key=f"wd_{e['id']}_{lang()}")

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Great+Vibes&display=swap');
      .sig { text-align: center; padding: 28px 0 8px; }
      .sig .rule { width: 90px; height: 2px; background: #1B4A7A; border-radius: 2px; margin: 0 auto 6px; }
      .sig .mark { font-family: 'Great Vibes', 'Brush Script MT', cursive; font-size: 54px; line-height: 1;
        color: #1B4A7A; letter-spacing: 2px; }
    </style>
    <div class="sig"><div class="rule"></div><div class="mark">MA</div></div>
    """,
    unsafe_allow_html=True,
)

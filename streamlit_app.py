from pathlib import Path
import os

import streamlit as st

# Resolve all project files from the repository root, regardless of the
# directory from which Streamlit Cloud starts the process.
ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)

st.set_page_config(
    page_title="World Trade Currents",
    page_icon=":material/public:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
      :root { color-scheme: light; }
      html, body, [data-testid="stAppViewContainer"], .stApp {
        background: #ffffff !important;
        color: #273444 !important;
      }
      [data-testid="stHeader"] { display: none !important; }
      [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
      footer, [data-testid="stToolbar"] { display: none !important; }
      .block-container { max-width: 1500px; padding: 1.2rem 2rem 2rem !important; }
            [data-baseweb="tab-list"] { gap: 8px; }
      [data-baseweb="tab-highlight"], [data-baseweb="tab-border"] { display: none !important; }
      button[data-baseweb="tab"] { background: #F1F5F9; border-radius: 999px; padding: 8px 18px;
        font-weight: 600; transition: all .2s ease; height: auto; }
      button[data-baseweb="tab"]:hover { background: #E3ECF5; transform: translateY(-1px); }
      button[data-baseweb="tab"][aria-selected="true"] { background: #1B4A7A; box-shadow: 0 4px 12px rgba(27,74,122,.25); }
      button[data-baseweb="tab"][aria-selected="true"] p, button[data-baseweb="tab"][aria-selected="true"] span { color: #fff !important; }
      [data-testid="stTabPanel"] { animation: fadeup .4s ease; padding-top: 1rem; }
      @keyframes fadeup { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
      [data-testid="stMetric"] { transition: transform .2s, box-shadow .2s; }
      [data-testid="stMetric"]:hover { transform: translateY(-2px); box-shadow: 0 6px 16px rgba(27,74,122,.12); }
      .hdr-rule { height: 1px; background: #DCE2E8; margin: .9rem 0 1.4rem; position: relative; }
      .hdr-rule span { position: absolute; left: 0; top: -1px; width: 96px; height: 3px; background: #1B4A7A; border-radius: 3px; }
      [data-baseweb="tab-list"] { border-bottom: 1px solid #DCE2E8; padding-bottom: 12px; margin-bottom: .6rem; }
      h1 { padding-bottom: .2rem !important; }
      .subtitle { color: #526171; font-size: 1.15rem; font-weight: 500; margin-top: -.4rem; letter-spacing: .01em; }
      .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px; margin: 6px 0 10px; }
      .kpi { border: 1px solid #DCE2E8; border-top: 5px solid var(--c); border-radius: 12px; padding: 14px 16px 10px;
        background: linear-gradient(180deg, #fff, #F4F8FC); transition: transform .2s, box-shadow .2s; }
      .kpi:hover { transform: translateY(-3px); box-shadow: 0 10px 22px rgba(27,74,122,.14); }
      .kpi-n { color: #526171; font-weight: 600; font-size: .9rem; }
      .kpi-v { font-size: 2rem; font-weight: 800; color: #1B2A3D; line-height: 1.15; margin: 2px 0 6px; }
      .kpi-v small { font-size: .8rem; font-weight: 600; color: #778392; }
      .kpi-row { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
      .pill { border-radius: 999px; padding: 2px 10px; font-weight: 700; font-size: .85rem; }
      .pill.up { background: #E3F3EA; color: #1E7A52; } .pill.down { background: #FBE6E6; color: #B03A3A; }
      .sect { font-size: 1.35rem; font-weight: 800; color: #1B2A3D; margin: 1.6rem 0 .3rem; padding-left: 12px; border-left: 5px solid #1B4A7A; }
      .legend-chips { display: flex; gap: 16px; flex-wrap: wrap; font-size: .85rem; color: #526171; margin-top: -6px; }
      .legend-chips i { display: inline-block; width: 11px; height: 11px; border-radius: 3px; margin-right: 6px; }
      .evcard { border: 1px solid #DCE2E8; border-left: 8px solid var(--c); border-radius: 14px; padding: 18px 24px;
        background: linear-gradient(135deg, #fff 60%, #F4F8FC); margin: 8px 0 6px; animation: fadeup .4s ease; }
      .evcard h2 { margin: 2px 0 8px; font-size: 1.9rem; color: #1B2A3D; padding: 0; }
      .evcard p { font-size: 1.05rem; color: #3A4A5E; margin: 0; max-width: 90ch; }
      .evdate { color: #778392; font-weight: 600; }
      .evtag { background: var(--c); color: #fff; border-radius: 999px; padding: 3px 12px; font-size: .8rem; font-weight: 700; }
      details { transition: box-shadow .2s; } details:hover { box-shadow: 0 4px 14px rgba(27,74,122,.10); }
      [data-testid="stMetric"] { background: #fff; border: 1px solid #dce2e8;
        border-radius: 8px; padding: 14px 16px; }
      div[data-testid="stVerticalBlockBorderWrapper"] {
        border-color: #dce2e8 !important; border-radius: 8px !important;
      }

      /* let the animated canvas (z-index -1) show through */
      html { background: #ffffff !important; }
      body, [data-testid="stAppViewContainer"], .stApp, [data-testid="stMain"], .main { background: transparent !important; }
      iframe { background: #ffffff; }
      /* The helper frame that runs the background animation must never take up space.
         It is matched by its own script id (newer Streamlit versions no longer put a
         height="0" attribute on it), and taken out of the layout flow so that it adds
         neither height nor a flex gap above the title. */
      [data-testid="stElementContainer"]:has(iframe[srcdoc*="wtc-bg-js"]),
      [data-testid="stElementContainer"]:has(iframe[height="0"]) {
        position: absolute !important; width: 0 !important; height: 0 !important; min-height: 0 !important;
        flex: 0 0 0 !important; margin: 0 !important; padding: 0 !important; overflow: hidden !important;
        visibility: hidden !important; pointer-events: none !important;
      }
      iframe[srcdoc*="wtc-bg-js"], iframe[height="0"] { position: absolute; width: 0; height: 0; border: 0; }
    </style>
    """,
    unsafe_allow_html=True,
)

# Set to False to turn the animated background off.
ANIMATED_BG = True

BG_JS = """
<script>
(function () {
  var P = window.parent, D = P.document;
  if (D.getElementById('wtc-bg-js')) return;
  if (P.matchMedia && P.matchMedia('(max-width: 900px), (pointer: coarse)').matches) return; // no animation on phones
  // The animation code is injected into the PARENT page so it keeps running
  // after Streamlit replaces this small helper frame on every rerun.
  var code = '(' + function () {
    var D = document, P = window;
    var cv = D.createElement('canvas'); cv.id = 'wtc-bg';
    cv.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;z-index:-1;pointer-events:none;';
    D.body.appendChild(cv);
    var ctx = cv.getContext('2d'), dpr = Math.min(P.devicePixelRatio || 1, 2);
    var W, H, pts = [], mouse = { x: -9999, y: -9999 }, RGB = '27,74,122';
    function resize() {
      W = P.innerWidth; H = P.innerHeight;
      cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var n = Math.max(45, Math.min(120, Math.round(W * H / 16000)));
      while (pts.length < n) pts.push({ x: Math.random() * W, y: Math.random() * H,
        vx: (Math.random() - .5) * .35, vy: (Math.random() - .5) * .35, r: 1.3 + Math.random() * 1.4 });
      pts.length = n;
    }
    P.addEventListener('resize', resize); resize();
    P.addEventListener('mousemove', function (e) { mouse.x = e.clientX; mouse.y = e.clientY; });
    D.addEventListener('mouseleave', function () { mouse.x = mouse.y = -9999; });
    function frame() {
      ctx.clearRect(0, 0, W, H);
      var g = ctx.createRadialGradient(mouse.x, mouse.y, 0, mouse.x, mouse.y, 260);
      g.addColorStop(0, 'rgba(' + RGB + ',.07)'); g.addColorStop(1, 'rgba(' + RGB + ',0)');
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
      for (var i = 0; i < pts.length; i++) {
        var a = pts[i], dx = a.x - mouse.x, dy = a.y - mouse.y, d = Math.sqrt(dx * dx + dy * dy);
        if (d < 150 && d > 0) { var f = (150 - d) / 150; a.x += dx / d * f * 2.2; a.y += dy / d * f * 2.2; }
        a.x += a.vx; a.y += a.vy;
        if (a.x < -10) a.x = W + 10; else if (a.x > W + 10) a.x = -10;
        if (a.y < -10) a.y = H + 10; else if (a.y > H + 10) a.y = -10;
        for (var j = i + 1; j < pts.length; j++) {
          var b = pts[j], ex = a.x - b.x, ey = a.y - b.y, e2 = ex * ex + ey * ey;
          if (e2 < 14400) {
            ctx.strokeStyle = 'rgba(' + RGB + ',' + (0.14 * (1 - Math.sqrt(e2) / 120)).toFixed(3) + ')';
            ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
          }
        }
        if (d < 190) {
          ctx.strokeStyle = 'rgba(' + RGB + ',' + (0.32 * (1 - d / 190)).toFixed(3) + ')';
          ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(mouse.x, mouse.y); ctx.stroke();
        }
        ctx.fillStyle = 'rgba(' + RGB + ',.4)'; ctx.beginPath(); ctx.arc(a.x, a.y, a.r, 0, 6.2832); ctx.fill();
      }
      P.requestAnimationFrame(frame);
    }
    frame();
  }.toString() + ')();';
  var s = D.createElement('script'); s.id = 'wtc-bg-js'; s.text = code; D.head.appendChild(s);
})();
</script>
"""


def run_hidden_script(html: str) -> None:
    """Run a script in a helper frame that is hidden by the CSS above."""
    if hasattr(st, "iframe"):
        st.iframe(html, height=1)
    else:  # older Streamlit
        import streamlit.components.v1 as components

        components.html(html, height=0)


if "lang" not in st.session_state:
    st.session_state["lang"] = "en"

# Fail with a visible, actionable message instead of leaving a blank app if
# a required file was not uploaded to the repository.
required_files = [
    ROOT / "views" / "trade.py",
    ROOT / "lib" / "i18n.py",
    ROOT / "data" / "trade.json",
    ROOT / "assets" / "trade" / "index.html",
]
missing = [str(path.relative_to(ROOT)) for path in required_files if not path.is_file()]
if missing:
    st.error("The deployment is missing required project files:")
    st.code("\n".join(missing))
    st.stop()

try:
    page = st.Page("views/trade.py", title="World Trade Currents", default=True)
    st.navigation([page], position="hidden").run()
except Exception as exc:
    st.error("World Trade Currents could not start.")
    st.exception(exc)

# Emitted last on purpose: even if a future Streamlit version stopped honouring the
# CSS that hides it, the helper frame could never push the page content down.
if ANIMATED_BG:
    run_hidden_script(BG_JS)

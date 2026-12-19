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

    </style>
    """,
    unsafe_allow_html=True,
)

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

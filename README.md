# World Trade Currents

A Streamlit app for exploring international trade flows, GDP/exports/imports,
sanctions, tariffs and major trade events (1990-2025, 2025 figures preliminary,
Taiwan values approximate).

## Deploy on Streamlit Community Cloud

1. Put the **contents of this folder** at the root of your GitHub repo.
2. New app -> pick the repo and the `main` branch.
3. **Main file path:** `streamlit_app.py`
4. **Advanced settings -> Python version: 3.12** (important: `runtime.txt` is not used by Streamlit Cloud).
5. Deploy. If it hangs, open **Manage app** to read the logs and use **Reboot app**.

## Local run

```bash
python -m pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Notes

- `views/trade.py` is the main page; the interactive map is `assets/trade/index.html`
  (loads D3 and TopoJSON from public CDNs, so the browser needs internet access).
- Data lives in `data/trade.json`. Add your data sources/credits here.

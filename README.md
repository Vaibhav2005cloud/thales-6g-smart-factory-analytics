> 💼 **Available for freelance dashboard & analytics work** — [Hire me on Fiverr](https://www.fiverr.com/datavizvaibh)

---
# 🛰️ Thales 6G Smart Factory Analytics

**Manufacturing Process Health and Operational Efficiency Analysis in 6G-Enabled Smart Factories**
Built for the Unified Mentor × Thales Group internship project.

A full diagnostic intelligence dashboard analyzing 100,000 IIoT sensor records across 50 machines —
covering machine health, production performance, quality/error diagnostics, and efficiency
classification (High / Medium / Low), with a dark "cosmic-industrial" themed Streamlit UI.

---

## 📁 Project Structure

```
thales_smart_factory_analytics/
├── app.py                          # Main entrypoint — run this file
├── requirements.txt                # Python dependencies
├── .streamlit/
│   └── config.toml                 # Native Streamlit dark theme config
├── data/
│   └── Thales_Group_Manufacturing.csv   # Source dataset (100,000 rows)
├── src/
│   ├── components/                 # One file per dashboard module (UI/frontend)
│   │   ├── sidebar.py               # Shared filter sidebar (machine/mode/date)
│   │   ├── factory_overview.py      # Module 1 — Factory Health Overview
│   │   ├── machine_health.py        # Module 2 — Machine Health Dashboard
│   │   ├── production_quality.py    # Module 3 — Production & Quality Panel
│   │   └── efficiency_diagnostics.py# Module 4 — Efficiency Diagnostics View
│   └── utils/
│       ├── data_engine.py           # "Backend" — load, clean, KPI computation
│       ├── charts.py                # Reusable themed Plotly chart builders
│       └── theme.py                 # CSS design system injection
└── assets/                          # (reserved for exported figures/screenshots)
```

This separation mirrors a typical frontend/backend split: `data_engine.py` is the
pure-Python analytics backend (no UI code), while `src/components/*.py` and `app.py`
form the presentation layer.

---

## ⚙️ Setup — Running in VS Code

### 1. Open the folder
```
File → Open Folder → thales_smart_factory_analytics
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```
VS Code will usually prompt: *"Select Python Interpreter"* → choose the `.venv` one.

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app

⚠️ **Important: do NOT use VS Code's "Run Python File" ▶️ button or F5.** That launches
`app.py` as a plain Python script through the debugger, which produces a **blank browser
page** — Streamlit needs to be started through its own CLI command so it can run an actual
web server with a live websocket connection.

Open the **VS Code integrated terminal** (`` Ctrl+` ``) and type this command yourself, then press Enter:
```bash
streamlit run app.py
```

The app will launch in your browser automatically at:
```
http://localhost:7285
```

This port is set in `.streamlit/config.toml`. To use a different port instead, run:
```bash
streamlit run app.py --server.port 8501
```

---

## 🧩 Dashboard Modules

| Module | Description |
|---|---|
| **1. Factory Health Overview** | Overall efficiency distribution, avg sensor metrics, hourly trends, live health gauge |
| **2. Machine Health Dashboard** | Per-machine scorecards, top/bottom health rankings, sensor stability by mode, threshold breach alerts |
| **3. Production & Quality Panel** | Production speed vs defect rate, error frequency by machine/mode/shift, underperformer detection |
| **4. Efficiency Diagnostics View** | Efficiency breakdown by mode/shift/machine, full cross-metric correlation heatmap |

## 🎛️ Interactive Controls (sidebar)
- **Machine selector** — multi-select any subset of the 50 machines
- **Operation mode filter** — Active / Idle / Maintenance
- **Date & time range selector** — restrict analysis window
- All four modules react live to the shared filter state

## 📊 Key Performance Indicators
- **Machine Health Index** — composite 0–100 score from temperature, vibration & power (normalized, weighted)
- **Average Production Speed** — mean output rate (units/hr)
- **Defect Density Score** — defect rate normalized against production volume
- **Error Frequency Index** — average operational error rate
- **Efficiency Distribution** — High / Medium / Low spread across machines, modes, and shifts

---

## 🛠️ Tech Stack
- **Streamlit** — reactive Python web app framework (frontend + backend in one)
- **Pandas / NumPy** — data cleaning & KPI engineering
- **Plotly** — interactive, themed visualizations

## 📌 Notes
- Dataset column `Timestamp` (not `Time`) is used to match the actual CSV headers.
- All data processing is cached with `@st.cache_data` for fast interaction even at 100K rows.
- The dark theme is implemented with pure CSS (no external image assets needed) — fully portable.

---

## 📄 Deliverables Checklist (per project brief)
- [x] Streamlit dashboard (this repo)
- [ ] Research paper (EDA, insights, recommendations) — author separately
- [ ] Executive summary for stakeholders — author separately
- [ ] Deploy to Streamlit Community Cloud
- [ ] GitHub repository submission

# LTC Care Insights Dashboard

**🔴 Live Demo → [ltc-care-insights.streamlit.app](https://ltc-care-insights-jqyi3ubgjzoabc5tsjvfke.streamlit.app)**

A long-term care facility analytics dashboard built on CMS Nursing Home Care Compare data, with an AI-powered facility insights layer using Claude.

**Built by Sanket Patil** — [LinkedIn](https://linkedin.com/in/sanketpatil) | [Tableau Portfolio](https://public.tableau.com/app/profile/sanket.patil1424/vizzes)

---

## Features

- **Overview** — Rating distribution, ownership breakdown, staffing vs quality scatter, deficiency analysis
- **Facility Explorer** — Search, filter, and sort 4,000+ facilities. Click any facility for a detailed profile
- **AI Insights** — Paste your Claude API key to generate plain-English performance summaries per facility
- **Staffing & Quality** — Quality measure breakdowns for long-stay and short-stay residents
- **State Comparison** — Rank all 20 states by rating, staffing, deficiencies, or % high performers

---

## Local Setup

```bash
# 1. Clone the repo
git clone https://github.com/sankett2911/ltc-care-insights
cd ltc-care-insights

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate sample data
python generate_data.py

# 4. Run the app
streamlit run app.py
```

App opens at `http://localhost:8501`

---

## Deploy to Streamlit Cloud (Free, Shareable Link)

1. Push this repo to GitHub (make sure `data/` folder is committed)
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub account
4. Select this repo → `app.py` as the main file
5. Click Deploy — you get a public URL in ~2 minutes

---

## AI Insights Setup

1. Get a free API key at [console.anthropic.com](https://console.anthropic.com)
2. In the running app, paste your key in the sidebar under "AI Insights"
3. Select any facility in the Explorer tab → click "Generate AI Insight"

The AI layer uses Claude to generate a 3-sentence performance summary with specific observations and one actionable recommendation for the care operations team.

---

## Data

Sample data is synthetically generated to mirror the CMS Nursing Home Care Compare schema exactly — same column names, realistic distributions, and 4,000+ facilities across 20 states.

To use real CMS data:
1. Download from [data.cms.gov](https://data.cms.gov/provider-data/topics/nursing-homes)
2. Save as `data/nh_providers.csv` (Provider Info file)
3. Save quality measures as `data/nh_quality_measures.csv`
4. Restart the app — it loads from the same paths

---

## Tech Stack

- **Python** — data processing and pipeline
- **Pandas** — data wrangling and aggregation
- **Plotly** — interactive charts
- **Streamlit** — web app framework and deployment
- **Claude API** — AI-powered facility insights

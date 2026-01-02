# 🎾 Tennis Intelligence Hub

A professional-grade sports analytics dashboard built with **Python**, **Streamlit**, and **Supabase**. This platform provides real-time insights into over 6,400 global tennis tournaments, categorizing them by gender, tier, and market density.

## 🚀 Live Demo
[Insert your Streamlit Cloud Link Here]

## ✨ Features
* **Dynamic Intelligence:** Real-time data fetching from Sportradar API stored in a Supabase PostgreSQL backend.
* **Advanced Visualizations:** 5+ interactive charts including Sunburst hierarchies, Treemaps for market density, and Keyword analysis.
* **High-Performance Filtering:** Instant search and categorical filtering across thousands of records.
* **Professional UI:** Modern light-mode interface with optimized top-aligned layout and glassmorphism sidebar.
* **Data Export:** Secure CSV generation for offline research and analysis.

## 🛠️ Tech Stack
* **Frontend:** Streamlit (Python)
* **Visuals:** Plotly Express
* **Database:** Supabase (PostgreSQL)
* **Deployment:** Streamlit Community Cloud

## 📦 Project Structure
```text
├── .streamlit/
│   └── secrets.toml       # (Local only) Database credentials
├── app.py                 # Main Streamlit dashboard code
├── fetch_competitions.py  # Data extraction script
├── requirements.txt       # Python dependencies
└── .gitignore             # Protection for sensitive files

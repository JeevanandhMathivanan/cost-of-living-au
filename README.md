#  Australian Cost of Living Tracker

A live interactive dashboard tracking how much more Australians are
paying for everyday expenses — powered by real ABS government data.

## Key Insights
- Electricity up **21.5%** annually
- Food inflation averaged **4.42%** over 2 years  
- Peak food inflation hit **7.9%** in 2023 Q1
- Housing costs up **5.5%** annually

## Tech Stack
| Tool | Purpose |
|------|---------|
| Python | Data fetching and processing |
| MySQL | Database storage |
| pandas | Data cleaning |
| Streamlit | Interactive dashboard |
| Plotly | Charts and visualizations |

## Data Source
Australian Bureau of Statistics (ABS) — Consumer Price Index, December 2025

## Project Structure
- `Scraper.py` — Fetches real ABS government data
- `database.py` — MySQL pipeline and storage
- `clean.py` — pandas data cleaning
- `analysis.py` — SQL analysis queries
- `dashboard.py` — Streamlit interactive dashboard

## How to run locally
```bash
git clone https://github.com/JeevanandhMathivanan/cost-of-living-au
cd cost-of-living-au
pip install -r requirements.txt
streamlit run dashboard.py
```
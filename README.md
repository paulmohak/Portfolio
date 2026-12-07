# Mohak Paul: Data Portfolio (Streamlit)

An interactive portfolio with two projects:

| Page | What it shows |
|---|---|
| **Home** | Intro, project cards with headline results, skills, contact links |
| **India 2030 power mix** | Ember data on India's grid today, the 2030 demand forecast, and a live linear-programming model: change the build limits, demand, peak or reserve margin and it re-solves the least-emission 2030 mix instantly |
| **Crypto order-book trades** | Backtest results of the BTC order-book model, an interactive "why fees win" round-trip simulator, and the method |

## Run it on your laptop

```bash
pip install -r requirements.txt
streamlit run app.py
```

It opens at http://localhost:8501.

## Put it online for free (Streamlit Community Cloud)

1. Create a new **public** GitHub repo (e.g. `portfolio`) and upload everything in this folder,
   including the hidden `.streamlit/` folder.
2. Go to https://share.streamlit.io, sign in with GitHub, click **Create app**.
3. Pick the repo, branch `main`, main file `app.py`. Under **App URL** choose a name such as
   `mohak-paul`, then click **Deploy**.
4. Put the link on your resume, LinkedIn "Featured" section and GitHub profile.

Free-tier notes: unlimited public apps; an app sleeps after 12 hours without visitors and takes a few
seconds to wake when someone opens it.

## Project structure

```
app.py                      navigation + sidebar
views/home.py               landing page
views/india_emissions.py    India dashboard
views/crypto_orderbook.py   crypto project page
lib/india_model.py          the LP model (same logic as india_mix.py, settings passed in)
lib/style.py                shared colours and chart style
data/india_ember.csv        India rows from Ember's yearly file (641 rows)
data/demand_2030_scenarios.csv
scripts/extract_ember_india.py   refresh the India data from a new Ember release
```

## Updating

- **New Ember release:** `python scripts/extract_ember_india.py path/to/release_generation_yearly_global.csv`
- **Model assumptions:** edit `TECH`, `BUILD_LIMITS` and `LIMIT_NOTES` in `lib/india_model.py`.
- **Add a project:** copy one of the files in `views/`, then add it to the `pages` dict in `app.py`
  and a card in `views/home.py`. For a Power BI or Tableau dashboard, embed it with
  `st.components.v1.iframe(url, height=600)` or show screenshots with `st.image`.

# Kenya County Budget Watch

A standalone Streamlit application for the research project:

**Unsupervised Anomaly Detection in Kenyan County Government Budget Expenditure Using Machine Learning**

Deployed application: [Kenya County Budget Watch](https://kenya-county-budget-watch.streamlit.app/). The deployment is active, and Streamlit may request sign-in before displaying the app.

## Application coverage

- Project overview with objectives, workflow, main findings, and project downloads
- Interactive county explorer with filters, a Kenya county map, review rankings, scatter analysis, and CSV export
- County profiles with fiscal trajectories, model support, standardised feature deviations, and documented reference reasons
- Model comparison covering precision, recall, F1-score, period variation, agreement, flag volume, and runtime
- Validation and parameter sensitivity analysis with an explorable proxy reference
- Methods, source integrity, feature definitions, extraction audits, and model settings
- Conclusions, recommendations, limitations, ethical safeguards, and pilot comparison

All analytical results are precomputed in the verified project notebook. The dashboard does not retrain models or alter the research outputs.

## Local execution

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The local service is available at `http://localhost:8501`. Streamlit Cloud also uses this port for its health check. The Docker configuration explicitly maps the container to port 3000.

## Container execution

```bash
docker build -t county-budget-watch .
docker run --rm -p 3000:3000 county-budget-watch
```

## Data and integrity

The bundled data covers 47 counties and three cumulative FY 2025/26 OCoB reports, giving 141 county-period observations. The final verification recorded 24 passed extraction checks, 19 consensus review observations, and 14 high-priority observations.

Model flags are statistical screening aids for further professional review. They are not findings of wrongdoing, proof of fraud, or estimates of financial loss.

## Project structure

- `app.py`: application logic and all seven sections
- `assets/`: custom theme, local fonts stylesheet, favicon, and verified report figures
- `data/`: final model outputs, validation tables, metadata, audits, and county boundaries
- `downloads/`: full report, executed notebook, and results archive
- `static/fonts/`: locally served font files
- `Dockerfile`: reproducible container entry point

## Verification

The application checks the expected 141 observations, 47 counties, 19 review observations, and 24 passing extraction audits at startup. Browser verification covered every navigation item, filters, county selection, model selection, map rendering, downloads, and mobile layout.

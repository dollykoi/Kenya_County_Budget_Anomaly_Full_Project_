# Unsupervised Anomaly Detection in Kenyan County Government Budget Expenditure

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-147D7E)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-22D3EE)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-34D399)](LICENSE)
[![Public data](https://img.shields.io/badge/Data-Public%20OCoB%20reports-60A5FA)](data/README.md)

A reproducible BSc Data Science and Analytics research project covering fiscal data extraction, four unsupervised anomaly detection models, comparative validation, county-level interpretation, and an interactive Streamlit dashboard.

**Author:** Claire Wangui Mwarari  
**Report period:** Summer 2026

![Kenya County Budget Watch dashboard](docs/assets/dashboard_overview.png)

## Research summary

County budget oversight requires consistent comparison across detailed public financial reports. Manual review can miss unusual combinations of absorption, own-source revenue, arrears, expenditure composition, and budget scale. This project develops a screening system that identifies statistical departures and presents them for professional review.

The study uses three public Office of the Controller of Budget reports for FY 2025/26. All 47 county governments appear in Q1, Q2, and Q3, producing 141 county-period observations. Eight fiscal indicators are standardised separately within each reporting period before modelling.

The four approved models are:

- Isolation Forest
- TensorFlow and Keras Autoencoder
- DBSCAN
- One-Class SVM

Evaluation covers precision, recall, F1-score, model agreement, parameter sensitivity, runtime, persistence, feature drivers, and alignment with officially documented fiscal issues.

## Main findings

| Finding | Result |
|---|---:|
| Counties covered | 47 |
| County-period observations | 141 |
| Fiscal features | 8 |
| Extraction audit checks passed | 24 of 24 |
| Required county tables fully recovered | 12 of 12 |
| Consensus review observations, at least two models | 19 |
| High-priority observations, at least three models | 14 |
| Strongest baseline model | One-Class SVM |
| Baseline precision, recall, and F1-score | 0.667, 0.317, 0.430 |
| Best tested sensitivity result | One-Class SVM, nu = 0.16, F1 = 0.478 |
| Mean pairwise model agreement | 0.322 Jaccard similarity |
| Counties persistent in all three periods | Nairobi and Samburu |
| Counties persistent in two periods | Mombasa and Isiolo |

The sensitivity improvement comes with baseline Jaccard agreement of 0.405, meaning that the selected county set changes substantially. Parameter gains are therefore reported together with selection stability.

Arrears ratio was the largest single feature driver in six consensus review observations, while own-source revenue performance was largest in five. Budget size appeared among the top three drivers in 12 observations.

## Interpretation and ethics

Model outputs are **statistical review flags for further professional review**. They are not findings of irregular expenditure, proof of fraud, estimates of financial loss, or accusations against a county or official.

- Only publicly available government data is used.
- No private or personally identifiable information is used.
- No human participants are involved.
- County governments are the units of analysis.
- The 63-observation documented reference set is an incomplete proxy, not complete ground truth.
- Q2 and Q3 are cumulative reports for the same financial year, not independent annual samples.

## Repository structure

```text
.
├── app/                         Standalone Streamlit dashboard
├── data/                        Official source URLs and SHA-256 manifest
├── docs/
│   ├── assets/                  Dashboard and presentation images
│   ├── reports/                 Final report, proposal, and pilot report
│   └── weekly_progress_reports/ Week 1 to Week 14 reports
├── notebooks/                   Executed full-project and pilot notebooks
├── presentation/
│   ├── final_presentation/      Editable 29-slide project presentation
│   └── pilot_poster/            Editable pilot-study poster
├── results/                     Final CSV outputs and analysis metadata
├── scripts/                     Repository validation utility
├── .github/workflows/           Automated validation on GitHub
├── CITATION.cff                 Citation metadata
├── docker-compose.yml           Optional dashboard container setup
├── LICENSE                      MIT software licence
└── requirements.txt             Python dependencies
```

## Dashboard execution

The dashboard supports Python 3.10 or later. The supplied Dockerfile uses Python 3.11.

```bash
cd app
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The local service is available at `http://localhost:8501`. It reads precomputed, verified outputs without retraining models or changing research results. Its features and structure are documented in [app/README.md](app/README.md).

## Container execution

```bash
docker compose up --build
```

The container serves the same dashboard at `http://localhost:3000`.

## Research notebooks

`notebooks/Full_Project_County_Budget_Anomaly_Detection.ipynb` contains the complete FY 2025/26 analysis:

1. Dependency checks and environment setup
2. Official source download and hash verification
3. County-anchored PDF extraction
4. Extraction audits and printed-total reconciliation
5. Feature engineering and period-specific standardisation
6. Four model implementations and consensus outputs
7. Validation, agreement, persistence, sensitivity, runtime, and feature-driver analysis
8. Output tables and figures

The supplied notebook is already executed and contains no error outputs. A fresh execution downloads public source files and takes longer because of TensorFlow initialisation and model training.

`notebooks/Pilot_Study_County_Budget_Anomaly_Detection.ipynb` documents the earlier one-report FY 2024/25 pilot. Its outputs remain separate from the full-project results because the reporting structures and reference sets differ.

## Data provenance

The raw source PDFs are not bundled because of their size. Official URLs, publication periods, filenames, and SHA-256 hashes are preserved in:

- `data/source_manifest.csv`
- `data/source_manifest.json`
- `results/analysis_metadata.json`

The acquisition and verification procedure is documented in [data/README.md](data/README.md). County boundary attribution and font credits are recorded in [app/CREDITS.md](app/CREDITS.md).

## Results guide

The `results/` directory contains the final predictions, validation metrics, sensitivity analysis, model agreement, runtime, persistence, feature drivers, extraction audit, source reconciliation, and analysis metadata. [results/README.md](results/README.md) provides a file-level dictionary.

## Documents and presentation

- [Full project report](docs/reports/Full_Project_Report.docx)
- [Revised project proposal](docs/reports/Project_Proposal_Revised.docx)
- [Pilot study report](docs/reports/Pilot_Study_Report.docx)
- [Weekly progress reports](docs/weekly_progress_reports/)
- [Final presentation source](presentation/final_presentation/County_Budget_Anomaly_Presentation.pptd)
- [Final presentation PowerPoint](presentation/final_presentation/exports/County_Budget_Anomaly_Presentation.pptx)
- [Final presentation PDF](presentation/final_presentation/exports/County_Budget_Anomaly_Presentation.pdf)
- [Pilot poster](presentation/pilot_poster/pilot_study_poster.kanva.pptd)

The `.pptd` packages include their pages and media folders. Compatible presentation editors can preview, edit, present, and export them. The PowerPoint export preserves the validated 29-slide layout and keeps text, shapes, and tables editable. Generated charts remain chart images.

## Reproducibility and validation

```bash
python scripts/validate_repository.py
```

The checks cover required files, notebook integrity, notebook error outputs, 141 predictions across 47 counties, 19 consensus review observations, 24 passing extraction audits, 29 final presentation pages, and complete source hashes.

GitHub Actions runs the same checks on pushes and pull requests. The dashboard also performs startup assertions on its bundled data.

## Limitations and future research

The study covers one financial year with 47 observations per period. The proxy reference is broad and incomplete, and cumulative Q1 to Q3 observations are temporally related. Statistical rarity can reflect policy, administration, strong performance, or reporting changes.

Future research can add independent financial years, evaluate temporal stability, incorporate professionally verified follow-up outcomes, test feature ablation and alternative scaling, and evaluate dashboard usefulness through a separately approved user study.

## Citation

Citation metadata is provided in `CITATION.cff`. GitHub uses this file to display citation information on the repository page.

## Acknowledgements

The Office of the Controller of Budget provides the public county budget implementation reports used in this research. County boundary and software credits are documented in `app/CREDITS.md`.

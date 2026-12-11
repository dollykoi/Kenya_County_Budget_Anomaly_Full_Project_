# Results guide

These tables are the verified outputs of the executed full-project notebook. The Streamlit application reads a bundled copy of the required files from `app/data/` and does not recalculate them.

## Core analytical outputs

| File | Rows | Contents |
|---|---:|---|
| `county_period_predictions.csv` | 141 | County-period fiscal values, standardised features, four model scores and flags, consensus, review status, reference reasons, and explanations |
| `county_persistence_ranking.csv` | 47 | County ranking by periods flagged, high-priority periods, mean and maximum consensus, total model flags, and selected fiscal summaries |
| `validation_metrics.csv` | 24 | Q1, Q2, Q3, and pooled precision, recall, F1-score, flag counts, reference positives, and true positives |
| `sensitivity_analysis.csv` | 12 | Tested parameter settings, period flag counts, validation metrics, and baseline Jaccard agreement |
| `model_agreement.csv` | 6 | Pairwise shared flags and Jaccard similarity for the four individual models |
| `model_runtime.csv` | 12 | Runtime in seconds by period and model |
| `review_feature_drivers.csv` | 57 | Three largest absolute standardised deviations for each of the 19 consensus review observations |
| `feature_driver_summary.csv` | 8 | Top-three mentions, largest-driver counts, and mean absolute deviation by fiscal feature |
| `dbscan_parameters.csv` | 3 | Period-specific epsilon, cluster count, and noise-point count |

## Extraction and validation outputs

| File | Rows | Contents |
|---|---:|---|
| `extracted_source_data.csv` | 141 | County-anchored values extracted from the official report tables before final feature construction |
| `model_features_unscaled.csv` | 141 | Eight modelling features in their original ratio, percentage, or log-budget units |
| `extraction_audit.csv` | 24 | Accounting and absorption checks, maximum absolute errors, row-level tolerances, and pass status |
| `printed_total_reconciliation.csv` | 63 | County sums compared with printed report totals and their differences |
| `documented_validation_reference.csv` | 63 | Deduplicated county-period proxy reference and the documented OCoB reason |
| `analysis_metadata.json` | Not applicable | Study settings, feature list, source URLs, source hashes, Autoencoder settings, and ethics note |

## Key fields in `county_period_predictions.csv`

- Identity: `period`, `period_label`, `report_publication`, and `county`
- Fiscal features: the eight fields from `overall_absorption` through `log_budget`
- Standardised features: fields prefixed with `z_`
- Isolation Forest: `iso_flag` and `iso_score`
- Autoencoder: `ae_flag`, `ae_score`, and `ae_training_loss`
- DBSCAN: `db_flag`, `db_score`, and `dbscan_cluster`
- One-Class SVM: `svm_flag` and `svm_score`
- Review rules: `consensus`, `review_flag`, and `high_priority_flag`
- Proxy validation: `reference_flag` and `reference_reason`
- Interpretation: `explanation`

## Interpretation limits

A high anomaly score or a consensus flag indicates statistical departure under the stated model settings. It does not establish fraud, irregular expenditure, causation, or financial loss. The incomplete documented reference supports proxy validation only.

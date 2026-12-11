# Notebooks

## Notebook sequence

1. `Pilot_Study_County_Budget_Anomaly_Detection.ipynb` documents the earlier FY 2024/25 annual-report pilot.
2. `Full_Project_County_Budget_Anomaly_Detection.ipynb` contains the final FY 2025/26 analysis.

The pilot and full study use different reporting structures and reference sets. Their outputs are separate experiments rather than concatenated samples.

## Full-project notebook

The full notebook contains 43 cells and is supplied with all code cells executed in order. There are no stored execution errors. It covers:

- Dependency checks and environment setup
- Official source download and hash verification
- County-anchored PDF extraction
- Extraction audits and printed-total reconciliation
- Feature engineering and period-specific standardisation
- Isolation Forest, TensorFlow and Keras Autoencoder, DBSCAN, and One-Class SVM
- Consensus, persistence, feature drivers, and model agreement
- Precision, recall, F1-score, sensitivity, and runtime
- Output tables, figures, and dashboard files

The notebook executes in Google Colab or Jupyter. A fresh execution requires internet access for the public OCoB source reports. `OCOB_DATA_DIR` and `OCOB_OUTPUT_DIR` define the local input and output directories.

## Pilot notebook

The pilot notebook contains 26 cells and has no stored execution errors. It uses one annual OCoB report and a separate documented-issues reference set. It includes a temporary scikit-learn autoencoder implementation, whereas the full project uses TensorFlow and Keras.

## Dependencies

Dependency installation from the repository root uses:

```bash
python -m pip install -r requirements.txt
```

TensorFlow initialisation and Autoencoder training make a fresh full-project execution substantially slower than reading the executed notebook or using the dashboard with precomputed outputs.

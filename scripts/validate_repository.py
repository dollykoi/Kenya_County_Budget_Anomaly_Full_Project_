#!/usr/bin/env python3
"""Validate the public research repository using only the Python standard library."""

from __future__ import annotations

import csv
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
failures: list[str] = []
checks = 0


def require(condition: bool, message: str) -> None:
    global checks
    checks += 1
    if not condition:
        failures.append(message)


def read_csv(name: str) -> list[dict[str, str]]:
    with (ROOT / "results" / name).open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def main() -> int:
    required = [
        "README.md",
        "LICENSE",
        "CITATION.cff",
        "requirements.txt",
        "docker-compose.yml",
        "app/app.py",
        "app/requirements.txt",
        "app/data/kenya_counties.geojson",
        "data/source_manifest.csv",
        "data/source_manifest.json",
        "docs/reports/Full_Project_Report.docx",
        "docs/reports/Project_Proposal_Revised.docx",
        "docs/reports/Pilot_Study_Report.docx",
        "notebooks/Full_Project_County_Budget_Anomaly_Detection.ipynb",
        "notebooks/Pilot_Study_County_Budget_Anomaly_Detection.ipynb",
        "presentation/final_presentation/County_Budget_Anomaly_Presentation.pptd",
        "presentation/pilot_poster/pilot_study_poster.kanva.pptd",
        "results/county_period_predictions.csv",
        "results/extraction_audit.csv",
        "results/validation_metrics.csv",
    ]
    for relative in required:
        path = ROOT / relative
        require(path.is_file() and path.stat().st_size > 0, f"Missing or empty: {relative}")

    expected_notebooks = {
        "Full_Project_County_Budget_Anomaly_Detection.ipynb": 43,
        "Pilot_Study_County_Budget_Anomaly_Detection.ipynb": 26,
    }
    for filename, expected_cells in expected_notebooks.items():
        path = ROOT / "notebooks" / filename
        if not path.is_file():
            continue
        notebook = json.loads(path.read_text(encoding="utf-8"))
        cells = notebook.get("cells", [])
        require(len(cells) == expected_cells, f"Unexpected cell count in {filename}")
        error_outputs = [
            output
            for cell in cells
            if cell.get("cell_type") == "code"
            for output in cell.get("outputs", [])
            if output.get("output_type") == "error"
        ]
        require(not error_outputs, f"Stored execution errors in {filename}")

    predictions = read_csv("county_period_predictions.csv")
    require(len(predictions) == 141, "Expected 141 county-period predictions")
    require(len({row["county"] for row in predictions}) == 47, "Expected 47 counties")
    require({row["period"] for row in predictions} == {"Q1", "Q2", "Q3"}, "Expected Q1, Q2, and Q3")
    review_count = sum(int(float(row["review_flag"])) for row in predictions)
    high_priority_count = sum(int(float(row["high_priority_flag"])) for row in predictions)
    require(review_count == 19, "Expected 19 consensus review observations")
    require(high_priority_count == 14, "Expected 14 high-priority observations")

    audits = read_csv("extraction_audit.csv")
    require(len(audits) == 24, "Expected 24 extraction audit checks")
    require(all(row["passed"].strip().lower() == "true" for row in audits), "An extraction audit did not pass")

    validation = read_csv("validation_metrics.csv")
    pooled_svm = [row for row in validation if row["period"] == "Pooled" and row["model"] == "One-Class SVM"]
    require(len(pooled_svm) == 1, "Missing pooled One-Class SVM metrics")
    if pooled_svm:
        require(abs(float(pooled_svm[0]["f1"]) - 0.43010752688172044) < 1e-12, "Unexpected One-Class SVM F1-score")

    source_manifest = json.loads((ROOT / "data" / "source_manifest.json").read_text(encoding="utf-8"))
    require(len(source_manifest) == 3, "Expected three source reports")
    for report in source_manifest:
        require(report.get("url", "").startswith("https://cob.go.ke/"), "Unrecognised source URL")
        require(bool(re.fullmatch(r"[0-9a-f]{64}", report.get("sha256", ""))), "Invalid source SHA-256")

    presentation = ROOT / "presentation" / "final_presentation" / "County_Budget_Anomaly_Presentation.pptd"
    if presentation.is_file():
        page_refs = re.findall(r"^- (pages/[^\n]+)$", presentation.read_text(encoding="utf-8"), re.MULTILINE)
        require(len(page_refs) == 29, "Expected 29 final presentation pages")
        for ref in page_refs:
            require((presentation.parent / ref).is_file(), f"Missing presentation page: {ref}")

    exports = presentation.parent / "exports"
    pptx_export = exports / "County_Budget_Anomaly_Presentation.pptx"
    pdf_export = exports / "County_Budget_Anomaly_Presentation.pdf"
    require(exports.is_dir(), "Missing final presentation exports")
    require(pptx_export.is_file(), "Missing final presentation PowerPoint export")
    require(pdf_export.is_file(), "Missing final presentation PDF export")
    gitignore = ROOT / ".gitignore"
    require(gitignore.is_file(), "Missing .gitignore")
    if pptx_export.is_file():
        with zipfile.ZipFile(pptx_export) as package:
            slide_names = [name for name in package.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)]
            editable_shapes = sum(package.read(name).count(b"<p:sp>") for name in slide_names)
        require(len(slide_names) == 29, "Expected 29 slides in the PowerPoint export")
        require(editable_shapes >= 400, "PowerPoint export does not contain the expected editable shapes")

    for package in [presentation.parent, ROOT / "presentation" / "pilot_poster"]:
        if not package.is_dir():
            continue
        for page in package.glob("pages/*.page"):
            for media_ref in re.findall(r"src: ['\"]?(media/[^'\"\n]+)", page.read_text(encoding="utf-8")):
                require((package / media_ref).is_file(), f"Missing media reference: {package.name}/{media_ref}")

    streamlit_config = ROOT / "app" / ".streamlit" / "config.toml"
    require(streamlit_config.is_file(), "Missing Streamlit configuration")
    if streamlit_config.is_file():
        config_text = streamlit_config.read_text(encoding="utf-8")
        require(bool(re.search(r"(?m)^port\s*=\s*8501\s*$", config_text)), "Streamlit must use port 8501 for local and cloud health checks")

    weekly = list((ROOT / "docs" / "weekly_progress_reports").glob("Weekly_Progress_Report_Week_*.docx"))
    require(len(weekly) == 14, "Expected Week 1 to Week 14 reports")

    require(not list(ROOT.rglob("County_Budget_Anomaly_Presentation_Script.docx")), "Presentation script must be excluded")
    nested_git = [path for path in ROOT.rglob(".git") if path.parent != ROOT]
    require(not nested_git, "Nested Git metadata must be excluded")
    require(not list(ROOT.rglob("node_modules")), "Node dependencies must be excluded")

    secret_patterns = {
        "GitHub personal access token": re.compile(r"ghp_[A-Za-z0-9]{30,}"),
        "AWS access key": re.compile(r"AKIA[0-9A-Z]{16}"),
        "Private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    }
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() in {".docx", ".png", ".jpg", ".woff2", ".zip"}:
            continue
        if path.stat().st_size > 3_000_000:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for label, pattern in secret_patterns.items():
            require(not pattern.search(text), f"Possible {label} in {path.relative_to(ROOT)}")

    if failures:
        print(f"Repository validation failed with {len(failures)} issue(s):")
        for failure in failures:
            print(f"  - {failure}")
        return 1

    print(f"Repository validation passed: {checks} checks")
    print("  141 observations across 47 counties and three periods")
    print("  19 consensus review observations and 14 high-priority observations")
    print("  24 extraction audits passed")
    print("  43-cell and 26-cell notebooks have no stored errors")
    print("  29 presentation pages and 14 weekly reports are present")
    print("  Source hashes, media references, exclusions, and secret scans passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())

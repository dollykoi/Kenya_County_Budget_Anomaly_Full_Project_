# Changelog

## 1.0.3 - 2026-12-11

### Repository and deployment

- Removed GitHub Actions automation and its repository-structure references.
- Removed the broad PDF ignore rule so the validated presentation PDF remains visible to Git.
- Added the deployed dashboard URL and documented its Streamlit sign-in requirement.
- Verified internal links, official source URLs, DOI metadata, document structure, notebook syntax, and analytical-output consistency.
- Corrected the Borkar and Sangve preprint attribution and added the Wang and Wang article DOI.
- Repaired the proposal table of contents, including missing heading bookmarks and dynamic page references.
- Corrected document-package validation issues without changing the weekly AI-use disclosures.

## 1.0.2 - 2026-12-11

### Streamlit deployment

- Changed the default Streamlit port from 3000 to 8501 so local and Streamlit Cloud health checks use the same endpoint.
- Kept the Docker container on port 3000 through its explicit command-line override.
- Added a repository check for the Streamlit port configuration.

## 1.0.1 - 2026-12-09

### Repository validation

- Corrected the Git metadata check so the normal repository-level directory created by GitHub checkout is accepted.
- Retained the exclusion of nested Git metadata and dependency directories.

### Documentation and metadata

- Removed publication advice and user-directed notes from project documentation.
- Removed restricted academic identity details from non-DOCX project files.
- Updated presentation and poster images to match the edited source files.

## 1.0.0 - 2026-12-08

### Research

- Added the executed 43-cell full-project notebook using three public FY 2025/26 OCoB reports.
- Added 141 county-period observations, eight fiscal features, four unsupervised models, and comparative validation.
- Added agreement, persistence, sensitivity, runtime, and feature-driver analyses.
- Added the full report, revised proposal, pilot report, pilot notebook, and Week 1 to Week 14 progress reports.

### Dashboard

- Added a standalone seven-section Streamlit application with interactive filters, county profiles, a 47-county map, model comparison, validation, methods, ethics, and downloads.
- Added local fonts, responsive styling, Docker support, and startup data assertions.

### Presentation and repository

- Added the editable 29-slide final presentation and pilot poster packages.
- Added source hashes, result documentation, citation metadata, and automated checks.

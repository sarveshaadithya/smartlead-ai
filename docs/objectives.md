# Project Objectives

1. **Authentic Data Integrity**: Ingest and validate the actual 9,240-record, 37-column X Education `Leads.csv` dataset; provide a dedicated upload workflow when absent.
2. **Zero Target Leakage**: Exclude identifiers (`Prospect ID`, `Lead Number`), constant columns, and post-outcome sales indicators (`Tags`, `Lead Quality`, `Last Notable Activity`, `Asymmetrique *`).
3. **Model Rigor**: Train and compare 5 algorithms with 5-fold stratified CV on training data and evaluate the selected model once on a held-out test split.
4. **Actionable Scoring**: Output 0–100 scores segmented into High (80–100), Medium (50–79), and Low (0–49) Potential.
5. **Full-Stack Production Architecture**: Connect PostgreSQL, FastAPI, ML Engine, and React Dashboard with RBAC security and automated tests.

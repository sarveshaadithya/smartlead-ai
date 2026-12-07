# Machine Learning Methodology

## 1. Dataset & Leakage Audit (37 Original Columns)
- **Raw Dataset**: 9,240 records × 37 columns (`Converted` rate = 38.54%).
- **Removed Identifiers**: `Prospect ID`, `Lead Number`.
- **Removed Zero-Variance Columns (5)**: `Magazine`, `Receive More Updates About Our Courses`, `Update me on Supply Chain Content`, `Get updates on DM Content`, `I agree to pay the amount through cheque`.
- **Removed Post-Outcome Leakage (7)**: `Tags`, `Lead Quality`, `Last Notable Activity`, `Asymmetrique Activity Index`, `Asymmetrique Profile Index`, `Asymmetrique Activity Score`, `Asymmetrique Profile Score`.
- **Placeholder Normalization**: 13,380 `'Select'` values across `Specialization`, `How did you hear about X Education`, `Lead Profile`, and `City` converted to missing (`None`/`NaN`); `'google'` normalized to `'Google'`.

## 2. Feature Engineering & Splitting
- Stratified split: **70% Train (6,468) / 15% Validation (1,386) / 15% Held-Out Test (1,386)**.
- Engineered engagement features: `avg_time_per_visit`, `engagement_intensity`, `is_repeat_visitor`, `has_email_opt_out`, `has_call_opt_out`.
- `LeadPreprocessor` fitted strictly on training data (94 final features after median imputation, 0.5/99.5 percentile capping, scaling, and one-hot encoding).

## 3. Model Selection & Holdout Results
- Candidate models compared via 5-fold stratified CV and validation ROC-AUC:
  - Logistic Regression (Val ROC-AUC `0.8951`)
  - Decision Tree (Val ROC-AUC `0.8823`)
  - Random Forest (Val ROC-AUC `0.8949`)
  - Gradient Boosting (Val ROC-AUC `0.9041`)
  - **XGBoost** (Val ROC-AUC `0.9043`, 5-fold CV ROC-AUC `0.9204 ± 0.0074`) -> **Selected**
- Holdout Test Set (1,386 leads): Accuracy `0.8268`, Precision `0.7940`, Recall `0.7434`, F1 `0.7679`, ROC-AUC `0.8981`.

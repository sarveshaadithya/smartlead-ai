# SmartLead AI — User Manual

## 1. Signing In
Open the SmartLead AI web app and sign in with one of the fictional demo accounts (Admin, Manager, or Sales Rep) or register a new account.

## 2. Dataset Upload (First-Time Setup if CSV Missing)
If `ml_engine/data/raw/Leads.csv` is absent and no leads are stored, the Overview screen automatically displays the **Dataset Upload & Instructions** workflow where you can upload `Leads.csv` (9,240 rows, 37 columns).

## 3. Executive Overview & Lead Management
- Review KPI cards (Total Leads, High/Medium/Low Potential counts, Historical Conversion Rate, Model Test AUC).
- Navigate to **Lead Management** to search by ID/name/email/source, filter by segment (`High Potential`, `Medium Potential`, `Low Potential`), inspect individual lead SHAP drivers, update lead fields (triggers automatic re-scoring), or log sales follow-up notes.

## 4. AI Scoring & Simulated Website Enquiry
- On **AI Scoring & Enquiry**, switch between **Instant AI Scoring** (ad-hoc prediction + SHAP explanation) and **Simulated Website Enquiry** (submits a student web form into the CRM, scores it in real time, and flags it in the dashboard).

## 5. Reports & Model Retraining
- On **Reports & Export**, download scored leads CSV (all or filtered by segment), analytics JSON, model metrics JSON, or PNG evaluation figures.
- On **Model Management**, Admins and Managers can review historical model versions and trigger **Retrain Models**.

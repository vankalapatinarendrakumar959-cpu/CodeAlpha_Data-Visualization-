# Bharat Business Insights — Interactive Dashboard

A Streamlit business dashboard showing monthly sales, profit, and customer growth.

## Features
- Business KPI cards (sales, profit, customers, profit margin)
- Sales trend, profit, customer growth, and sales-vs-profit charts
- Edit table values
- Add records
- Delete selected rows
- Import a CSV dataset
- Download updated data as CSV
- Reset to sample data

## Required CSV columns
`Month`, `Sales`, `Profit`, `Customers`

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy
Push `app.py` and `requirements.txt` to GitHub, then create a Streamlit Community Cloud app using:
- Repository: your GitHub repository
- Branch: main
- Main file: app.py

## Important data note
This version stores edits in Streamlit session state. Changes are temporary and each visitor has their own session copy. It does not provide a permanent shared database or user accounts. To let multiple people edit one shared dataset and keep changes after refresh/redeploy, connect a database such as Supabase and add authentication/permissions.

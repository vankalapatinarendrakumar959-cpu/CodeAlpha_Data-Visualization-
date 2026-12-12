# Bharat Business Insights

A Streamlit business analytics workspace with shared PostgreSQL storage, authentication, employee/admin roles, record management, file import/export and activity history.

## Features

- Shared business records stored in Supabase PostgreSQL
- Email/password sign-in and employee registration
- New registrations receive the `employee` role automatically
- Admin and employee access; both can add, edit and delete business records
- Admin-only complete dataset replacement and user-role management
- Sales, profit, customer and profit-margin KPIs
- Interactive sales, profit, customer-growth and sales-vs-profit charts
- CSV and Excel import; CSV and Excel export
- Database audit trail for record inserts, updates and deletes
- Row Level Security (RLS) policies in the supplied SQL setup

## 1. Create the Supabase project

1. Create a project at https://supabase.com.
2. Open **SQL Editor** in your Supabase project.
3. Open `supabase_setup.sql`, copy the complete contents and run it.
4. In **Project Settings → API**, copy the Project URL and `anon` / publishable key.
5. Do not put the `service_role` key in this application. It must remain secret and is not needed by this design.

## 2. Configure Streamlit secrets

For local development, create `.streamlit/secrets.toml`:

```toml
[supabase]
url = "https://YOUR-PROJECT.supabase.co"
anon_key = "YOUR-SUPABASE-ANON-KEY"
```

For Streamlit Community Cloud, open your app's **Manage app → Settings → Secrets** and add the same TOML values. Never commit `secrets.toml` to GitHub.

## 3. Create the first administrator

1. Start the app and use **Create employee account** to register your own email.
2. If Supabase email confirmation is enabled, confirm the email before signing in.
3. In Supabase **SQL Editor**, run the following statement after replacing the email:

```sql
update public.profiles
set role = 'admin'
where email = 'your-email@example.com';
```

4. Sign out and sign in again. The account will now have Admin access.
5. Other people can register from the app. Their role is Employee by default. Admins can promote or demote other users in **User Management**.

## 4. Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## 5. Deploy to Streamlit Community Cloud

1. Upload/commit `app.py`, `requirements.txt`, and `supabase_setup.sql` to your GitHub repository.
2. Keep your existing Streamlit app connected to the same repository and main file `app.py`.
3. Add the Supabase URL and anon key in Streamlit Cloud app Secrets.
4. Save and allow Streamlit to redeploy.
5. Test with an admin account and a separate employee account in another browser/private window.

## Data format

CSV and Excel imports must contain these exact columns:

- `Month`
- `Sales`
- `Profit`
- `Customers`

Values must be non-negative. Profit must not exceed Sales.

## Permissions

| Capability | Admin | Employee |
|---|---:|---:|
| View shared dashboard and records | Yes | Yes |
| Add, edit and delete records | Yes | Yes |
| Import and export records | Yes | Yes |
| Replace the complete dataset | Yes | No |
| View all activity history | Yes | No (own activity only) |
| Manage user roles | Yes | No |

## Important deployment notes

- The app uses Supabase Auth and the public anon key; database access is controlled by Row Level Security policies.
- Never expose the Supabase `service_role` key in source code, GitHub, or Streamlit secrets for this app.
- The first administrator must be promoted manually in the Supabase SQL Editor.
- This app is a starter business dashboard. Before production use with real company or customer data, configure SMTP/email confirmation, strong password policy, backups, monitoring and an appropriate privacy policy.
- Sample records are not inserted automatically. Import a dataset or add records after setup.

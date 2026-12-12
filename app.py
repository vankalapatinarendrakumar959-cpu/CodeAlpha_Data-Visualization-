import io
from datetime import datetime, timezone

import pandas as pd
import plotly.express as px
import streamlit as st
from supabase import Client, create_client

# -----------------------------------------------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Bharat Business Insights",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------------------------------------------------------
# COMPLETE THEME - dark, readable sidebar + clean business dashboard
# -----------------------------------------------------------------------------
st.markdown(
    """
<style>
:root {
    --navy: #10243a;
    --blue: #245b86;
    --muted: #64748b;
    --line: #e5eaf0;
    --sidebar: #111827;
    --sidebar-text: #f9fafb;
}

/* Main page */
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2.5rem;
    max-width: 1500px;
}
.main .block-container h1,
.main .block-container h2,
.main .block-container h3 {
    color: var(--navy);
}
.small-muted, .subtitle {
    color: var(--muted);
    font-size: .92rem;
}

/* KPI cards */
[data-testid="stMetric"] {
    background: #ffffff;
    border: 1px solid var(--line);
    padding: 18px 20px;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(16,36,58,.05);
}
[data-testid="stMetricLabel"] p {
    color: #64748b !important;
    font-weight: 600 !important;
}
[data-testid="stMetricValue"] {
    color: #10243a !important;
    font-weight: 700 !important;
}

/* Sidebar background: target the actual Streamlit sidebar containers */
section[data-testid="stSidebar"],
section[data-testid="stSidebar"] > div,
section[data-testid="stSidebar"] [data-testid="stSidebarContent"],
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
    background-color: #111827 !important;
    color: #f9fafb !important;
}
section[data-testid="stSidebar"] {
    border-right: 1px solid #263449 !important;
}

/* Sidebar text and controls */
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] li,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] {
    color: #f9fafb !important;
}
section[data-testid="stSidebar"] input,
section[data-testid="stSidebar"] textarea,
section[data-testid="stSidebar"] [data-baseweb="select"] > div {
    color: #111827 !important;
    background-color: #ffffff !important;
}
section[data-testid="stSidebar"] a {
    color: #93c5fd !important;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label,
section[data-testid="stSidebar"] [data-testid="stRadio"] label p,
section[data-testid="stSidebar"] [data-testid="stRadio"] label span {
    color: #f9fafb !important;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    color: #93c5fd !important;
}
section[data-testid="stSidebar"] .stButton button,
section[data-testid="stSidebar"] button {
    color: #ffffff !important;
    background-color: #263449 !important;
    border: 1px solid #475569 !important;
    border-radius: 8px !important;
}
section[data-testid="stSidebar"] .stButton button:hover,
section[data-testid="stSidebar"] button:hover {
    background-color: #34506f !important;
    border-color: #93c5fd !important;
}
section[data-testid="stSidebar"] hr {
    border-color: #475569 !important;
}

/* General buttons, tabs and tables */
div.stButton > button, div.stDownloadButton > button {
    border-radius: 8px;
    font-weight: 600;
}
div[data-testid="stTabs"] button {
    font-weight: 600;
}
[data-testid="stDataFrame"], [data-testid="stTable"] {
    border: 1px solid #e5eaf0;
    border-radius: 10px;
}
</style>
""",
    unsafe_allow_html=True,
)

REQUIRED_COLUMNS = ["Month", "Sales", "Profit", "Customers"]

# -----------------------------------------------------------------------------
# SUPABASE CONNECTION
# Streamlit Cloud > App settings > Secrets must contain:
# [supabase]
# url = "https://YOUR-PROJECT.supabase.co"
# anon_key = "YOUR-SUPABASE-ANON-KEY"
# -----------------------------------------------------------------------------
def get_supabase() -> Client:
    try:
        url = st.secrets["supabase"]["url"]
        key = st.secrets["supabase"]["anon_key"]
        if not url or not key:
            raise ValueError("Supabase URL or anon key is empty.")
    except Exception:
        st.error(
            "Supabase credentials were not found. In Streamlit Cloud Secrets, "
            "add [supabase] with url and anon_key. Do not paste credentials into app.py."
        )
        st.stop()
    try:
        return create_client(url, key)
    except Exception as exc:
        st.error(f"Could not connect to Supabase: {exc}")
        st.stop()


def notify_error(prefix, exc):
    st.error(f"{prefix}: {exc}")


def current_profile(client):
    user = st.session_state.get("auth_user")
    if not user:
        return None
    result = (
        client.table("profiles")
        .select("id,email,full_name,role")
        .eq("id", user.id)
        .maybe_single()
        .execute()
    )
    return result.data


def fetch_records(client):
    result = (
        client.table("business_records")
        .select("id,month,sales,profit,customers,created_at,updated_at")
        .order("created_at")
        .execute()
    )
    return pd.DataFrame(result.data or [])


def sign_out(client):
    try:
        client.auth.sign_out()
    except Exception:
        pass
    finally:
        for key in ("auth_user", "profile", "access_token", "refresh_token"):
            st.session_state.pop(key, None)
        st.rerun()


# -----------------------------------------------------------------------------
# LOGIN / EMPLOYEE REGISTRATION
# -----------------------------------------------------------------------------
def auth_screen(client):
    left, right = st.columns([1.15, 0.85], gap="large")
    with left:
        st.markdown("# 📊 Bharat Business Insights")
        st.markdown("### Business performance, made clear.")
        st.markdown(
            "<p class='small-muted'>A shared business reporting workspace for teams "
            "to manage records, monitor performance and make informed decisions.</p>",
            unsafe_allow_html=True,
        )
        st.info(
            "Sign in with your company account. New registrations receive Employee access by default."
        )
        st.markdown("**Workspace capabilities**")
        st.markdown(
            "- Shared business records and live dashboard metrics\n"
            "- Controlled administrator and employee access\n"
            "- CSV / Excel import and CSV / Excel export\n"
            "- Activity history for record changes"
        )

    with right:
        st.markdown("### Access your workspace")
        login_tab, register_tab = st.tabs(["Sign in", "Create employee account"])
        with login_tab:
            with st.form("login_form"):
                email = st.text_input("Work email", placeholder="name@company.com")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button(
                    "Sign in", type="primary", use_container_width=True
                )
            if submitted:
                try:
                    response = client.auth.sign_in_with_password(
                        {"email": email.strip(), "password": password}
                    )
                    st.session_state.auth_user = response.user
                    st.session_state.access_token = response.session.access_token
                    st.session_state.refresh_token = response.session.refresh_token
                    st.rerun()
                except Exception as exc:
                    notify_error(
                        "Unable to sign in. Check your credentials and email confirmation",
                        exc,
                    )

        with register_tab:
            with st.form("register_form"):
                full_name = st.text_input("Full name")
                new_email = st.text_input("Work email", key="register_email")
                new_password = st.text_input(
                    "Password",
                    type="password",
                    key="register_password",
                    help="Use at least 8 characters.",
                )
                confirm = st.text_input("Confirm password", type="password")
                submitted = st.form_submit_button(
                    "Create employee account", type="primary", use_container_width=True
                )
            if submitted:
                if not full_name.strip() or not new_email.strip():
                    st.warning("Enter your name and email address.")
                elif len(new_password) < 8:
                    st.warning("Use a password with at least 8 characters.")
                elif new_password != confirm:
                    st.warning("The passwords do not match.")
                else:
                    try:
                        response = client.auth.sign_up(
                            {
                                "email": new_email.strip(),
                                "password": new_password,
                                "options": {"data": {"full_name": full_name.strip()}},
                            }
                        )
                        if response.session:
                            st.session_state.auth_user = response.user
                            st.session_state.access_token = response.session.access_token
                            st.session_state.refresh_token = response.session.refresh_token
                            st.success("Account created.")
                            st.rerun()
                        else:
                            st.success(
                                "Account created. Check your email to confirm it, then sign in."
                            )
                    except Exception as exc:
                        notify_error("Registration failed", exc)


def validate_upload(data):
    missing = [column for column in REQUIRED_COLUMNS if column not in data.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    clean = data[REQUIRED_COLUMNS].copy()
    clean["Month"] = clean["Month"].astype(str).str.strip()
    if (clean["Month"] == "").any():
        raise ValueError("Month / Period cannot be empty.")
    for column in ("Sales", "Profit", "Customers"):
        clean[column] = pd.to_numeric(clean[column], errors="coerce")
        if clean[column].isna().any() or (clean[column] < 0).any():
            raise ValueError(f"{column} must contain valid non-negative numbers.")
    clean["Customers"] = clean["Customers"].astype(int)
    if (clean["Profit"] > clean["Sales"]).any():
        raise ValueError("Profit cannot be greater than Sales.")
    return clean


def add_records(client, frame, user_id):
    payload = []
    for row in frame.to_dict(orient="records"):
        payload.append(
            {
                "month": str(row["Month"]),
                "sales": float(row["Sales"]),
                "profit": float(row["Profit"]),
                "customers": int(row["Customers"]),
                "created_by": user_id,
                "updated_by": user_id,
            }
        )
    if payload:
        client.table("business_records").insert(payload).execute()


# -----------------------------------------------------------------------------
# APP STARTUP AND SESSION RESTORE
# -----------------------------------------------------------------------------
client = get_supabase()
if "access_token" in st.session_state and "refresh_token" in st.session_state:
    try:
        refreshed = client.auth.set_session(
            st.session_state.access_token, st.session_state.refresh_token
        )
        if refreshed and refreshed.session:
            st.session_state.access_token = refreshed.session.access_token
            st.session_state.refresh_token = refreshed.session.refresh_token
            st.session_state.auth_user = refreshed.user
    except Exception:
        for key in ("auth_user", "profile", "access_token", "refresh_token"):
            st.session_state.pop(key, None)

if "auth_user" not in st.session_state or "access_token" not in st.session_state:
    auth_screen(client)
    st.stop()

try:
    profile = current_profile(client)
    if not profile:
        st.warning(
            "Your user profile is still being created. Refresh this page in a moment. "
            "If this continues, check that the Supabase profiles table and signup trigger are configured."
        )
        st.stop()
    st.session_state.profile = profile
except Exception as exc:
    notify_error("Could not load your account profile", exc)
    st.stop()

profile = st.session_state.profile
role = profile.get("role", "employee")
user_id = st.session_state.auth_user.id

# -----------------------------------------------------------------------------
# SIDEBAR NAVIGATION
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 📊 Bharat Business Insights")
    st.caption("BUSINESS INTELLIGENCE WORKSPACE")
    st.divider()
    st.markdown(f"**{profile.get('full_name') or profile.get('email') or 'User'}**")
    st.caption(f"{profile.get('email', '')} · {role.title()}")
    pages = ["Overview", "Data Management", "Import & Export", "Activity History"]
    if role == "admin":
        pages.append("User Management")
    page = st.radio("WORKSPACE", pages, label_visibility="collapsed")
    st.divider()
    st.caption("Connected workspace")
    st.markdown(
        "<span style='color:#22c55e !important'>●</span> Shared database",
        unsafe_allow_html=True,
    )
    if st.button("Sign out", use_container_width=True):
        sign_out(client)

# -----------------------------------------------------------------------------
# LOAD SHARED DATA
# -----------------------------------------------------------------------------
try:
    records = fetch_records(client)
except Exception as exc:
    notify_error(
        "Unable to load business records. Check that the Supabase database tables and policies are configured",
        exc,
    )
    st.stop()

if not records.empty:
    records["Month"] = records["month"]
    records["Sales"] = pd.to_numeric(records["sales"], errors="coerce").fillna(0)
    records["Profit"] = pd.to_numeric(records["profit"], errors="coerce").fillna(0)
    records["Customers"] = pd.to_numeric(records["customers"], errors="coerce").fillna(0)
else:
    records = pd.DataFrame(
        columns=["id", "Month", "Sales", "Profit", "Customers", "created_at", "updated_at"]
    )

# -----------------------------------------------------------------------------
# PAGE HEADER
# -----------------------------------------------------------------------------
st.markdown(
    f"<div class='small-muted'>BUSINESS INTELLIGENCE / {page.upper()}</div>",
    unsafe_allow_html=True,
)
st.title("Business Overview" if page == "Overview" else page)
st.markdown(
    "<p class='small-muted'>Monitor business performance and manage your team's shared records.</p>",
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# OVERVIEW DASHBOARD
# -----------------------------------------------------------------------------
if page == "Overview":
    total_sales = records["Sales"].sum() if not records.empty else 0
    total_profit = records["Profit"].sum() if not records.empty else 0
    total_customers = records["Customers"].sum() if not records.empty else 0
    margin = (total_profit / total_sales * 100) if total_sales else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total sales", f"₹{total_sales:,.0f}")
    col2.metric("Total profit", f"₹{total_profit:,.0f}")
    col3.metric("Customers", f"{total_customers:,.0f}")
    col4.metric("Profit margin", f"{margin:.1f}%")

    st.markdown("### Performance overview")
    if records.empty:
        st.info("No business records yet. Add records from Data Management or import a CSV file.")
    else:
        chart_left, chart_right = st.columns(2)
        with chart_left:
            fig = px.line(
                records, x="Month", y="Sales", markers=True,
                title="Sales trend", template="plotly_white",
            )
            fig.update_traces(line_color="#216b91", line_width=3)
            fig.update_layout(margin=dict(l=10, r=10, t=55, b=10), yaxis_title="Sales (₹)", xaxis_title="")
            st.plotly_chart(fig, use_container_width=True)
        with chart_right:
            fig = px.bar(
                records, x="Month", y="Profit", title="Profit by period",
                template="plotly_white", color_discrete_sequence=["#d99a3d"],
            )
            fig.update_layout(margin=dict(l=10, r=10, t=55, b=10), yaxis_title="Profit (₹)", xaxis_title="")
            st.plotly_chart(fig, use_container_width=True)

        chart_left, chart_right = st.columns(2)
        with chart_left:
            fig = px.bar(
                records, x="Month", y="Customers", title="Customer growth",
                template="plotly_white", color_discrete_sequence=["#587bb5"],
            )
            fig.update_layout(margin=dict(l=10, r=10, t=55, b=10), yaxis_title="Customers", xaxis_title="")
            st.plotly_chart(fig, use_container_width=True)
        with chart_right:
            fig = px.scatter(
                records, x="Sales", y="Profit", size="Customers", hover_name="Month",
                title="Sales vs profit", template="plotly_white",
                color_discrete_sequence=["#216b91"],
            )
            fig.update_layout(margin=dict(l=10, r=10, t=55, b=10), xaxis_title="Sales (₹)", yaxis_title="Profit (₹)")
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Latest business records")
    if not records.empty:
        st.dataframe(
            records[["Month", "Sales", "Profit", "Customers"]].tail(8),
            use_container_width=True,
            hide_index=True,
        )
    st.caption(
        "All figures are calculated from the shared database. Changes made by authorised team members appear after refresh."
    )

# -----------------------------------------------------------------------------
# DATA MANAGEMENT: EDIT, DELETE, ADD
# -----------------------------------------------------------------------------
elif page == "Data Management":
    st.markdown("### Business records")
    st.caption("Add, edit or delete records. Changes are saved to the shared database.")
    tab_edit, tab_add = st.tabs(["Edit / Delete", "Add record"])

    with tab_edit:
        if records.empty:
            st.info("No records are available to edit.")
        else:
            view = records[["id", "Month", "Sales", "Profit", "Customers"]].copy()
            view.insert(0, "Delete", False)
            edited = st.data_editor(
                view,
                key="shared_records_editor",
                use_container_width=True,
                hide_index=True,
                num_rows="fixed",
                disabled=["id"],
                column_config={
                    "id": None,
                    "Delete": st.column_config.CheckboxColumn("Delete"),
                    "Month": st.column_config.TextColumn("Month / Period", required=True),
                    "Sales": st.column_config.NumberColumn("Sales (₹)", min_value=0, step=1000),
                    "Profit": st.column_config.NumberColumn("Profit (₹)", min_value=0, step=500),
                    "Customers": st.column_config.NumberColumn("Customers", min_value=0, step=1),
                },
            )
            if st.button("Save changes", type="primary"):
                try:
                    for _, row in edited.iterrows():
                        record_id = row["id"]
                        if bool(row["Delete"]):
                            client.table("business_records").delete().eq("id", record_id).execute()
                        else:
                            month = str(row["Month"]).strip()
                            sales_value = float(row["Sales"])
                            profit_value = float(row["Profit"])
                            customers_value = int(row["Customers"])
                            if not month:
                                raise ValueError("Month / Period cannot be empty.")
                            if min(sales_value, profit_value, customers_value) < 0:
                                raise ValueError("Values cannot be negative.")
                            if profit_value > sales_value:
                                raise ValueError("Profit cannot be greater than sales.")
                            payload = {
                                "month": month,
                                "sales": sales_value,
                                "profit": profit_value,
                                "customers": customers_value,
                                "updated_by": user_id,
                                "updated_at": datetime.now(timezone.utc).isoformat(),
                            }
                            client.table("business_records").update(payload).eq("id", record_id).execute()
                    st.success("Your changes have been saved to the shared database.")
                    st.rerun()
                except Exception as exc:
                    notify_error("Could not save changes", exc)

    with tab_add:
        with st.form("add_business_record", clear_on_submit=True):
            month = st.text_input("Month / Period", placeholder="e.g. Jul 2026")
            c1, c2, c3 = st.columns(3)
            sales = c1.number_input("Sales (₹)", min_value=0.0, step=1000.0)
            profit = c2.number_input("Profit (₹)", min_value=0.0, step=500.0)
            customers = c3.number_input("Customers", min_value=0, step=1)
            submit = st.form_submit_button("Add record", type="primary")
        if submit:
            if not month.strip():
                st.warning("Enter a month or period.")
            elif profit > sales:
                st.warning("Profit cannot be greater than sales. Please verify the values.")
            else:
                try:
                    client.table("business_records").insert(
                        {
                            "month": month.strip(),
                            "sales": sales,
                            "profit": profit,
                            "customers": customers,
                            "created_by": user_id,
                            "updated_by": user_id,
                        }
                    ).execute()
                    st.success("Record added and shared with the workspace.")
                    st.rerun()
                except Exception as exc:
                    notify_error("Could not add record", exc)

# -----------------------------------------------------------------------------
# IMPORT AND EXPORT CSV / EXCEL
# -----------------------------------------------------------------------------
elif page == "Import & Export":
    st.markdown("### Import business data")
    st.write("Upload a CSV or Excel file containing Month, Sales, Profit and Customers columns.")
    uploaded = st.file_uploader("Choose a dataset", type=["csv", "xlsx"], key="business_upload")
    import_mode = st.radio(
        "Import method",
        ["Append records", "Replace all existing records"],
        horizontal=True,
        help="Replace removes all current records before importing. This action is restricted to administrators.",
    )
    if import_mode == "Replace all existing records" and role != "admin":
        st.warning("Only administrators can replace the complete shared dataset.")

    if uploaded is not None:
        try:
            incoming = (
                pd.read_csv(uploaded)
                if uploaded.name.lower().endswith(".csv")
                else pd.read_excel(uploaded)
            )
            clean = validate_upload(incoming)
            st.success(f"File validated: {len(clean)} rows ready to import.")
            st.dataframe(clean.head(10), use_container_width=True, hide_index=True)
            if st.button(
                "Import validated data",
                type="primary",
                disabled=(import_mode.startswith("Replace") and role != "admin"),
            ):
                if import_mode.startswith("Replace"):
                    client.table("business_records").delete().neq(
                        "id", "00000000-0000-0000-0000-000000000000"
                    ).execute()
                add_records(client, clean, user_id)
                st.success("Dataset imported successfully.")
                st.rerun()
        except Exception as exc:
            notify_error("The file could not be validated or imported", exc)

    st.divider()
    st.markdown("### Export current dataset")
    export_df = (
        records[REQUIRED_COLUMNS]
        if not records.empty
        else pd.DataFrame(columns=REQUIRED_COLUMNS)
    )
    csv_bytes = export_df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "Download CSV",
        data=csv_bytes,
        file_name="bharat_business_records.csv",
        mime="text/csv",
        type="primary",
    )
    excel_buffer = io.BytesIO()
    with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
        export_df.to_excel(writer, index=False, sheet_name="Business Records")
    st.download_button(
        "Download Excel",
        data=excel_buffer.getvalue(),
        file_name="bharat_business_records.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    st.caption("Required column names are case-sensitive: Month, Sales, Profit, Customers.")

# -----------------------------------------------------------------------------
# ACTIVITY HISTORY
# -----------------------------------------------------------------------------
elif page == "Activity History":
    st.markdown("### Record activity")
    st.caption("An audit trail of business-record additions, edits and deletions.")
    try:
        query = (
            client.table("activity_log")
            .select("id,record_id,action,changed_by,changed_at,old_data,new_data")
            .order("changed_at", desc=True)
            .limit(200)
        )
        if role != "admin":
            query = query.eq("changed_by", user_id)
        logs = query.execute().data or []
        if logs:
            log_df = pd.DataFrame(logs)
            log_df["changed_at"] = pd.to_datetime(log_df["changed_at"], errors="coerce")
            st.dataframe(
                log_df[["changed_at", "action", "record_id", "changed_by"]],
                use_container_width=True,
                hide_index=True,
            )
            with st.expander("Inspect activity details"):
                st.json(logs)
        else:
            st.info("No activity has been recorded yet.")
    except Exception as exc:
        notify_error("Could not load activity history", exc)

# -----------------------------------------------------------------------------
# ADMIN USER MANAGEMENT
# -----------------------------------------------------------------------------
elif page == "User Management" and role == "admin":
    st.markdown("### Team access")
    st.caption(
        "New registrations are employees. Administrators can change roles and disable access through Supabase Authentication."
    )
    try:
        users = (
            client.table("profiles")
            .select("id,email,full_name,role,created_at")
            .order("created_at", desc=True)
            .execute()
            .data
            or []
        )
        user_df = pd.DataFrame(users)
        if not user_df.empty:
            st.dataframe(
                user_df[["full_name", "email", "role", "created_at"]],
                use_container_width=True,
                hide_index=True,
            )
            st.markdown("#### Change a user's role")
            options = {
                f"{u.get('full_name') or 'User'} · {u.get('email')} · {u.get('role')}": u
                for u in users
                if u.get("id") != user_id
            }
            if options:
                selected_label = st.selectbox("Select team member", list(options.keys()))
                selected = options[selected_label]
                new_role = st.selectbox(
                    "New role",
                    ["employee", "admin"],
                    index=0 if selected.get("role") == "employee" else 1,
                )
                if st.button("Update role", type="primary"):
                    client.table("profiles").update({"role": new_role}).eq(
                        "id", selected["id"]
                    ).execute()
                    st.success("User role updated.")
                    st.rerun()
            else:
                st.info("No other user accounts are available yet.")
        else:
            st.info("No registered users found.")
    except Exception as exc:
        notify_error("Could not load user management", exc)

# -----------------------------------------------------------------------------
# FOOTER
# -----------------------------------------------------------------------------
st.divider()
st.markdown(
    "<p class='small-muted'>Bharat Business Insights · Internal business analytics workspace</p>",
    unsafe_allow_html=True,
)

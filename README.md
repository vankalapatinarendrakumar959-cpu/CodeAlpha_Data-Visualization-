# 📊 Bharat Business Insights

### Smart Business Analytics & Data Visualization Dashboard

**Bharat Business Insights** is a web-based business analytics dashboard built using Python, Streamlit, Pandas, Plotly, and Supabase. It helps users manage business data, upload CSV and Excel files, analyze performance, and visualize important business insights.

## 🌐 Live Website

**Visit the deployed application:**

👉 https://b9jzvudbvhuzu7n2se35r9.streamlit.app/

You can open the website, log in, and explore the dashboard.

## 💻 GitHub Repository

**Source Code:**

https://github.com/vankalapatinarendrakumar959-cpu/CodeAlpha_Data-Visualization-

## 🚀 Features

- User registration and login.
- Role-based access for Admin and Employees.
- Interactive business analytics dashboard.
- Upload business data using CSV and Excel files.
- Visualize sales, profit, and customer information.
- Interactive charts and graphs.
- Add, edit, and delete business records.
- Export business data.
- Activity history and record management.
- Supabase database integration.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Web application framework |
| Pandas | Data processing |
| Plotly | Interactive data visualization |
| Supabase | Database and authentication |
| GitHub | Source code management |
| Streamlit Community Cloud | Application deployment |

## 📂 Project Structure

```text
Bharat-Business-Insights/
│
├── app.py
├── requirements.txt
├── README.md
└── .streamlit/
    └── config.toml
```

*The actual repository may contain additional files.*

## ⚙️ Run the Project Locally

### 1. Clone the repository

```bash
git clone https://github.com/vankalapatinarendrakumar959-cpu/CodeAlpha_Data-Visualization-.git
```

### 2. Open the project folder

```bash
cd CodeAlpha_Data-Visualization-
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Supabase

Add your Supabase project credentials through Streamlit secrets. Do not publish secret keys in GitHub.

### 5. Run the application

```bash
streamlit run app.py
```

The application will open locally in your browser.

## 📤 Data Upload and Storage

Users can upload CSV and Excel files through the dashboard.

- Uploaded data is processed by the application.
- Business records are stored in the connected Supabase database.
- Authorized users can access the shared records according to their roles.
- GitHub stores the application source code, not automatically the files uploaded through the live website.

## ☁️ Deployment

This project is deployed using **Streamlit Community Cloud**, connected to the GitHub repository.

Live application:

https://b9jzvudbvhuzu7n2se35r9.streamlit.app/

When the application source code is updated and committed to the connected GitHub repository, Streamlit Community Cloud can automatically update the deployed application.

## 🔒 Security

- Supabase credentials should be stored securely using Streamlit secrets.
- Never upload passwords, API keys, or database secret keys to a public repository.
- Access to business records should follow the application's role-based permissions.

## 🎯 Project Objective

The main objective of Bharat Business Insights is to simplify business data management and analysis through an interactive dashboard. It enables users to understand business performance through meaningful visualizations and organized data.

## 👨‍💻 Developed With

**Python | Streamlit | Pandas | Plotly | Supabase**

---

⭐ If you find this project useful, feel free to explore the source code and try the live application.

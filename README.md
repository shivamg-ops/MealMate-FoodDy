# MealMate – Food Delivery Order Management and Analytics System

**Case Study No. 5 (Variant E)**  
**City:** Kolkata (50 Restaurants, ~4,500 Monthly Orders)  
**Student:** Shivam Gupta | **Roll Number:** 29 | **Course:** MCA Semester I

## 1. Project Overview
MealMate is a Python and SQLite-based Food Delivery Management System designed to replace scattered Excel spreadsheets with a normalized **3NF relational database**, an **OOP menu-driven CLI**, a **re-runnable ETL pipeline**, **Open-Meteo Weather API integration**, and **SQL + Pandas analytics** to identify top on-time delivery partners and calculate performance bonuses.

## 2. Project Structure
```text
MealMate/
├── app/            # OOP models, CRUD modules, CLI entrypoint (main.py)
├── database/       # 3NF schema.sql & seed.py
├── data/           # raw/ and processed/ CSV & JSON datasets
├── etl/            # extract.py, transform.py, load.py
├── analysis/       # queries.sql & analytics.py
├── tests/          # conftest.py & test_mealmate.py
├── reports/        # Generated 2-3 page PDF project report
├── logs/           # Application & ETL logs
├── docs/           # ER diagram (er_diagram.md) & viva_preparation.md
├── .env.example
├── .gitignore
├── .flake8
└── requirements.txt
```

## 3. macOS Terminal Setup Instructions
```bash
cd "MealMate"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## 4. Running the Project
1. **Initialize & Seed Database (50 Kolkata Restaurants):**
   ```bash
   python database/seed.py
   ```
2. **Run ETL Pipeline (1,100+ Synthetic Orders + Open-Meteo Weather):**
   ```bash
   python -m etl.load
   ```
3. **Run SQL & Pandas Analytics:**
   ```bash
   python -m analysis.analytics
   ```
4. **Launch Web Dashboard (Recommended for Demo):**
   ```bash
   python app/web.py
   ```
   Open in browser: `http://127.0.0.1:5050`
5. **Launch Terminal CLI Application:**
   ```bash
   python app/main.py
   ```
6. **Run Tests & Linter:**
   ```bash
   pytest -v
   flake8 .
   ```

## 5. ER Diagram
![MealMate ER Diagram](screenshots/03_er_diagram.png)

## 6. AI Usage Disclosure
AI assistance was used for structuring boilerplate code, generating synthetic test datasets, and formatting documentation. All code, SQL queries, ETL pipelines, and test cases were executed and verified locally.

## 6. Project Demo Video
This video demonstrates the MealMate Food Delivery Management and Analytics System developed using Python, SQLite, Pandas, and SQL.

- **Project:** MealMate – Food Delivery Management System
- **Student:** Shivam Gupta (Roll Number: 29)
- **Case Study:** 5 – Variant E (Kolkata)

<video src="https://raw.githubusercontent.com/shivamg-ops/MealMate-FoodDy/main/videos/MealMate_Demo.mp4" controls width="100%"></video>

- [Watch MealMate Project Demo](videos/MealMate_Demo.mp4)

### Demonstration Includes
- Project introduction and architecture
- SQLite database and tables
- Python CLI application and CRUD operations
- Full-time and part-time partner payout
- Pandas data cleaning & Open-Meteo Weather API integration
- Re-runnable ETL pipeline
- SQL analytics and delivery partner ranking
- Pytest and Flake8 verification

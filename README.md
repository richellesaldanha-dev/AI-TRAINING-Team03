# DeliveryIQ — MySQL starter

DeliveryIQ is an AI-powered delivery operations intelligence assistant for fictional company QuickDrop.

## Stack
- Python, Pandas, NumPy, Faker
- MySQL Server + MySQL Workbench
- Later: LangChain, LangGraph, Flask, Plotly and a vector database

## Setup
1. Install and start MySQL Server. MySQL Workbench alone is only the client.
2. In Workbench, create/open a local connection (usually localhost:3306).
3. In VS Code, create a virtual environment and install dependencies:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` and enter your local MySQL credentials. Do not commit `.env`.
5. Generate CSVs and load the MySQL database:
   ```powershell
   python src/generate_data.py
   ```
6. Verify:
   ```powershell
   python src/verify_database.py
   ```

The generator creates the `deliveryiq` database and nine relational tables. It rebuilds these synthetic tables each time it runs, so do not use it against a database containing data you need to preserve.

## Database tables
- customers
- merchants
- courier_profiles
- orders
- deliveries
- cancellations
- courier_availability
- customer_feedback
- city_performance

The data is fictional. Bangalore peak periods have deliberately slower preparation and lower courier availability to support root-cause-analysis demonstrations.

## GitHub
```powershell
git init
git add .
git commit -m "Initial DeliveryIQ MySQL data pipeline"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Never commit `.env`, passwords, API keys, or tokens.

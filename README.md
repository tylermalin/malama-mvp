# Malama Co2.0 - Carbon Market Operating System MVP

A monorepo structure for the Malama Co2.0 Carbon Market Operating System, designed to be deployed on Render.com.

## Project Structure

```
malama-mvp/
├── backend/          # FastAPI backend service
├── frontend/         # Streamlit dashboard
├── render.yaml       # Render.com deployment configuration
└── README.md         # This file
```

## Prerequisites

- Python 3.10
- pip

## Local Development

### Backend (FastAPI)

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment (recommended):
   ```bash
   python3.10 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the FastAPI server:
   ```bash
   uvicorn main:app --reload
   ```

   The API will be available at `http://localhost:8000`

### Frontend (Streamlit Dashboard)

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Create a virtual environment (recommended):
   ```bash
   python3.10 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the Streamlit app:
   ```bash
   streamlit run app.py
   ```

   The dashboard will be available at `http://localhost:8501`

## Deployment to Render.com

1. Push your code to a Git repository (GitHub, GitLab, or Bitbucket)

2. Connect your repository to Render.com

3. Render will automatically detect the `render.yaml` file and create both services:
   - `malama-api`: FastAPI backend service
   - `malama-dashboard`: Streamlit dashboard

4. Both services will be configured to use Python 3.10

## Notes

- Make sure to create `backend/main.py` for your FastAPI application
- Make sure to create `frontend/app.py` for your Streamlit dashboard
- Environment variables can be configured in the Render dashboard for each service


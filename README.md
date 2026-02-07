# AI Powered SQL Query Generator

A full-stack application that generates SQL queries from natural language questions using AI.

## Prerequisites

- Python 3.10+
- `pip` package manager

## Setup

1.  **Clone/Open the repository**
2.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```
3.  **Environment Configuration**
    - Ensure you have a `.env` file in the root directory.
    - Required variables:
        - `GROQ_API_KEY`: Your Groq API Key
        - `LLM_MODEL`: `llama-3.3-70b-versatile` (or other supported model)

## Running the Application

You need to run the Backend and Frontend in **separate terminals**.

### Terminal 1: Backend (FastAPI service)

Run the following command from the project root:

```bash
python -m uvicorn Backend.main:app --port 8000 --reload --env-file .env
```
_Wait for the message "Application startup complete" before starting the frontend._

### Terminal 2: Frontend (Streamlit app)

Run the following command from the project root:

```bash
streamlit run Frontend/app.py
```
_This will open the application in your default web browser (usually http://localhost:8501)._

## Project Structure

- `Backend/`: FastAPI server and LLM logic
- `Frontend/`: Streamlit user interface
- `requirements.txt`: Project dependencies

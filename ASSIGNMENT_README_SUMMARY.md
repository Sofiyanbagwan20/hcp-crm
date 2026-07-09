# Assignment Submission Summary

## Project Overview
This project is an HCP CRM prototype that allows pharma field reps to log interactions with Healthcare Professionals using either a structured form or a conversational chat assistant.

## Key Features
- React frontend with mode toggle between chat and structured form
- FastAPI backend with SQLAlchemy database access
- LangGraph-powered chat agent with five tools:
  1. `log_interaction`
  2. `edit_interaction`
  3. `hcp_lookup`
  4. `schedule_follow_up`
  5. `interaction_insights`
- Local SQLite database for easy demo setup
- Agent routing via FastAPI `/chat/` endpoint

## Tech Stack
- Frontend: React 18, Redux Toolkit, Vite, Axios
- Backend: Python 3.13, FastAPI, SQLAlchemy
- Agent: LangGraph, LangChain Groq adapter
- Database: SQLite (demo-ready local setup)

## Local Setup
1. Backend
   - `cd backend`
   - `.venv\Scripts\python.exe -m pip install -r requirements.txt`
   - `.venv\Scripts\python.exe seed.py`
   - `.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000`
2. Frontend
   - `cd frontend`
   - `npm.cmd install`
   - `npm.cmd run dev`

## Demo Links
- Frontend: `http://localhost:5173`
- Backend health: `http://localhost:8000/health`

## What I learned
- How to integrate a modern React frontend with FastAPI backend APIs
- How to model CRM interactions and HCP records using SQLAlchemy
- How to build a tool-routing agent using LangGraph and natural-language intents
- How to provide a local fallback mode so the app remains runnable without cloud API keys

# Video Walkthrough Script

## 1. Introduction (0:00 - 0:30)
- "Hi, I’m [Your Name]. This is my Round 1 full-stack assignment for the HCP CRM task."
- "I built a React frontend with a FastAPI backend and a LangGraph-driven chat assistant."
- "I’ll show the running app, the five LangGraph tools, and a quick explanation of the code flow."

## 2. Show the Frontend (0:30 - 1:30)
- Open the browser to `http://localhost:5173`.
- Point out the UI: mode toggle, chat panel, recent interactions list.
- Mention that the frontend uses React 18, Redux Toolkit, and Axios.

## 3. Show the Backend Health Check (1:30 - 2:00)
- Open `http://localhost:8000/health` or explain the backend runs on `http://localhost:8000`.
- Mention that the backend is FastAPI and uses SQLite locally for this demo.

## 4. Demonstrate the 5 LangGraph Tools (2:00 - 7:30)
- Switch to Chat mode.
- Use each of these sample messages with a visible response:
  1. `Met Dr. Sharma today and discussed Cardivan, gave 2 samples, wants trial data next week.`
     - Explains: this triggers `log_interaction`.
  2. `Change sentiment to negative`.
     - Explains: this triggers `edit_interaction` for the latest interaction.
  3. `When did I last meet Dr. Menon?`.
     - Explains: this triggers `hcp_lookup`.
  4. `Schedule a follow-up call next Wednesday`.
     - Explains: this triggers `schedule_follow_up`.
  5. `Give me a briefing before I meet Dr. Nair.`
     - Explains: this triggers `interaction_insights`.
- Mention that the app stores the last interaction per session to support edit flows.

## 5. Explain the Code Flow (7:30 - 10:00)
- Backend flow:
  - `backend/app/main.py` sets up FastAPI, CORS, and creates tables on startup.
  - `backend/app/db.py` handles DB connection with SQLAlchemy.
  - `backend/app/routers/chat.py` posts chat requests to `run_agent()`.
  - `backend/app/agent/graph.py` routes messages to the correct tool.
  - `backend/app/agent/tools.py` contains the five LangGraph tools and DB CRUD logic.
- Frontend flow:
  - `frontend/src/App.jsx` loads HCPs and interactions and toggles modes.
  - `frontend/src/components/ChatMode.jsx` sends chat messages to `/chat/`.
  - `frontend/src/components/FormMode.jsx` lets the user manually create interactions.
- Mention the fallback local LLM logic in `backend/app/agent/llm.py` for demo mode without a Groq API key.

## 6. Closing (10:00 - 10:30)
- "That’s the complete assignment demo: frontend, backend, database, and all five LangGraph tools working together."
- "Thank you for watching."

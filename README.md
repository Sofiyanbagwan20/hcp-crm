# AI-First CRM — HCP Module: Log Interaction Screen

A prototype of the **Log Interaction** screen for a Healthcare Professional (HCP)
CRM module, built for pharma/life-sciences field representatives. Reps can log
a visit either through a **structured form** or a **conversational chat
interface** backed by a LangGraph agent running on Groq.

---

## 1. What this project does

Field reps meet HCPs (doctors) daily and need to log details of every
interaction — products discussed, samples given, sentiment, follow-ups. This
screen gives them two ways to do that:

1. **Structured Form** — a classic CRM form (dropdowns, chips, textareas).
2. **Chat with Assistant** — the rep just types what happened in plain
   English (e.g. *"Met Dr. Sharma today, discussed Cardivan, gave 2 samples,
   she wants trial data next week"*), and a **LangGraph agent** extracts the
   structured fields using an LLM, saves the record, and shows an editable
   confirmation card.

The same agent also handles editing past entries, looking up an HCP's
history, scheduling follow-ups, and generating a pre-visit briefing —
all through conversation.

---

## 2. Architecture

```
React (Redux Toolkit)  ──HTTP──►  FastAPI  ──►  LangGraph Agent  ──►  Groq LLM
        │                            │                                (gemma2-9b-it /
        │                            ▼                                 llama-3.3-70b-versatile)
        │                     Postgres / MySQL
        │                     (hcps, interactions,
        │                      interaction_edit_log,
        │                      follow_up_tasks)
        ▼
  Form mode & Chat mode both write to the same `interactions` table
```

### LangGraph flow

```
entry -> router (LLM classifies intent)
           ├── log_interaction        (mandatory)
           ├── edit_interaction       (mandatory)
           ├── hcp_lookup
           ├── schedule_follow_up
           └── interaction_insights
                    │
                    ▼
               responder (turns tool output into a chat reply)
                    │
                   END
```

---

## 3. The 5 LangGraph Tools

| # | Tool | Purpose |
|---|------|---------|
| 1 | **`log_interaction`** *(mandatory)* | Takes the rep's free-text note, calls Groq's `gemma2-9b-it` with a strict JSON-extraction prompt to pull out HCP name, interaction type, products discussed, sentiment, samples given, a short summary, and any follow-up mentioned. Fuzzy-matches the HCP name against the DB (creates a new HCP record if unknown) and inserts a new row into `interactions`. |
| 2 | **`edit_interaction`** *(mandatory)* | Takes a natural-language instruction (e.g. *"change sentiment to negative"*) plus a target `interaction_id`. Uses the LLM to parse the instruction into a `{field, new_value}` pair, applies the update, and writes an audit row to `interaction_edit_log` (old value → new value) so every edit is traceable. |
| 3 | **`hcp_lookup`** | Fuzzy-searches the `hcps` table by name and returns the HCP's profile plus their 5 most recent interactions — powers questions like *"When did I last meet Dr. Menon?"* |
| 4 | **`schedule_follow_up`** | Extracts a follow-up commitment from the conversation and resolves relative dates ("next week", "in 3 days") into an absolute due date via the LLM, then writes a row to `follow_up_tasks`. |
| 5 | **`interaction_insights`** | Pulls an HCP's last 15 interactions and asks the larger model (`llama-3.3-70b-versatile`) to generate a short pre-visit briefing — sentiment trend, most-discussed products, and one suggested talking point. |

**Why two models?** `gemma2-9b-it` is used for fast, deterministic, structured
extraction/classification (router, log, edit, date parsing). The larger
`llama-3.3-70b-versatile` is reserved for the one tool that benefits from
richer reasoning — generating a narrative summary.

---

## 4. Tech Stack

- **Frontend:** React 18 + Redux Toolkit, Google Inter font
- **Backend:** Python 3.11 + FastAPI
- **Agent Framework:** LangGraph + LangChain
- **LLMs:** Groq — `gemma2-9b-it` (primary), `llama-3.3-70b-versatile` (insights)
- **Database:** PostgreSQL (or MySQL — connection string is swappable)

---

## 5. Project Structure

```
hcp-crm/
├── backend/
│   ├── app/
│   │   ├── main.py                # FastAPI app, CORS, table creation
│   │   ├── db.py                  # SQLAlchemy engine/session
│   │   ├── models/models.py       # HCP, Rep, Interaction, EditLog, FollowUpTask
│   │   ├── schemas/schemas.py     # Pydantic request/response models
│   │   ├── routers/
│   │   │   ├── hcp.py             # /hcps  (list, search, create)
│   │   │   ├── interactions.py    # /interactions (CRUD, edit history) - form mode
│   │   │   └── chat.py            # /chat  - talks to the LangGraph agent
│   │   └── agent/
│   │       ├── llm.py             # Groq client setup (fast + smart models)
│   │       ├── tools.py           # the 5 LangGraph tools
│   │       └── graph.py           # StateGraph: router -> tool -> responder
│   ├── seed.py                    # seeds 3 demo HCPs + 1 rep
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── src/
    │   ├── App.jsx                 # mode toggle + layout
    │   ├── components/
    │   │   ├── FormMode.jsx        # structured form
    │   │   ├── ChatMode.jsx        # chat interface
    │   │   ├── ConfirmationCard.jsx# shows AI-extracted fields for review
    │   │   └── InteractionHistory.jsx
    │   ├── store/                  # Redux Toolkit slices (hcp, interactions, chat)
    │   ├── api/client.js            # axios wrapper
    │   └── styles/index.css
    ├── index.html
    ├── package.json
    └── vite.config.js
```

---

## 6. How to Run

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL (or MySQL) running locally
- A Groq API key from https://console.groq.com/keys

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# edit .env: set GROQ_API_KEY and DATABASE_URL

# create the database first, e.g.:
#   createdb hcp_crm          (Postgres)
#   mysql -e "CREATE DATABASE hcp_crm"   (MySQL)

python seed.py                      # optional: adds 3 demo HCPs + a rep
uvicorn app.main:app --reload --port 8000
```

Backend runs at `http://localhost:8000` (docs at `/docs`).

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`.

### Try it

- **Form mode:** pick an HCP, fill the form, click "Log Interaction."
- **Chat mode:** type something like:
  - *"Met Dr. Sharma today, discussed Cardivan, gave 2 samples, she wants trial data next week"* → `log_interaction`
  - *"Change sentiment to negative"* → `edit_interaction` (edits the last interaction logged in this session)
  - *"When did I last meet Dr. Menon?"* → `hcp_lookup`
  - *"Remind me to send pricing sheet in 3 days"* → `schedule_follow_up`
  - *"Give me a briefing before I meet Dr. Nair"* → `interaction_insights`

---

## 7. Notes & Limitations

- Table creation uses `Base.metadata.create_all` for simplicity; a production
  system would use Alembic migrations.
- Session-to-last-interaction mapping (for "edit the thing I just logged") is
  kept in memory in `chat.py` for this prototype — a real system would persist
  conversation state.
- HCP name matching uses `difflib` fuzzy matching; production would likely use
  a proper search index or vector similarity for a large HCP roster.

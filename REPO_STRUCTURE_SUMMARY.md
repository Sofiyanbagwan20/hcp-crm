# Repository Structure Summary

hcp-crm/
├── README.md
├── ASSIGNMENT_README_SUMMARY.md
├── VIDEO_WALKTHROUGH_SCRIPT.md
├── REPO_STRUCTURE_SUMMARY.md
├── backend/
│   ├── requirements.txt
│   ├── seed.py
│   ├── .env
│   └── app/
│       ├── main.py
│       ├── db.py
│       ├── models/
│       │   └── models.py
│       ├── schemas/
│       │   └── schemas.py
│       ├── routers/
│       │   ├── chat.py
│       │   ├── hcp.py
│       │   └── interactions.py
│       └── agent/
│           ├── llm.py
│           ├── tools.py
│           └── graph.py
└── frontend/
    ├── package.json
    ├── vite.config.js
    ├── index.html
    └── src/
        ├── App.jsx
        ├── main.jsx
        ├── api/client.js
        ├── components/
        │   ├── ChatMode.jsx
        │   ├── FormMode.jsx
        │   ├── ConfirmationCard.jsx
        │   └── InteractionHistory.jsx
        ├── store/
        │   ├── store.js
        │   ├── chatSlice.js
        │   ├── hcpSlice.js
        │   └── interactionsSlice.js
        └── styles/
            └── index.css

## Notes
- `backend/app/db.py` configures the database connection.
- `backend/app/agent/graph.py` routes chat messages to the appropriate LangGraph tool.
- `frontend/src/components/ChatMode.jsx` connects the chat UI to the backend `/chat/` API.
- `seed.py` populates demo data for quick testing.

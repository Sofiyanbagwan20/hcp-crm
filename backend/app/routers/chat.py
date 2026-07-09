from fastapi import APIRouter

from app.schemas.schemas import ChatRequest, ChatResponse
from app.agent.graph import run_agent

router = APIRouter(prefix="/chat", tags=["chat"])

# very small in-memory session store: session_id -> last interaction_id
# (used so "change sentiment to negative" can target the interaction just logged)
_last_interaction_by_session: dict[str, str] = {}


@router.post("/", response_model=ChatResponse)
def chat(payload: ChatRequest):
    interaction_context = _last_interaction_by_session.get(payload.session_id, "")

    result = run_agent(
        message=payload.message,
        rep_id=payload.rep_id,
        interaction_id_context=interaction_context,
    )

    tool_output = result.get("tool_output", {})
    if result.get("intent") == "log_interaction" and tool_output.get("interaction_id"):
        _last_interaction_by_session[payload.session_id] = tool_output["interaction_id"]

    return ChatResponse(
        reply=result.get("reply", ""),
        tool_used=result.get("intent"),
        data=tool_output,
    )

"""
LangGraph tools for the HCP Interaction Agent.

Each tool is a plain Python function decorated with @tool so LangGraph /
LangChain can bind them to the LLM for tool-calling. Every tool talks to the
database through a short-lived SQLAlchemy session.
"""

import json
import datetime as dt
import difflib
from typing import Optional, List

from langchain_core.tools import tool

from app.db import SessionLocal
from app.models.models import HCP, Interaction, InteractionEditLog, FollowUpTask
from app.agent.llm import fast_llm, smart_llm


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

def _call_json(llm, system_prompt: str, user_text: str) -> dict:
    """Call an LLM and force-parse a JSON object out of its reply."""
    messages = [
        ("system", system_prompt),
        ("human", user_text),
    ]
    resp = llm.invoke(messages)
    text = resp.content.strip()
    # strip markdown fences if the model added them anyway
    if text.startswith("```"):
        text = text.strip("`")
        text = text.replace("json\n", "", 1)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start != -1 and end != -1:
            try:
                return json.loads(text[start : end + 1])
            except json.JSONDecodeError:
                pass
        return {}


def _find_hcp(db, name_hint: str) -> Optional[HCP]:
    if not name_hint:
        return None
    all_hcps = db.query(HCP).all()
    names = [h.name for h in all_hcps]
    match = difflib.get_close_matches(name_hint, names, n=1, cutoff=0.5)
    if match:
        return next(h for h in all_hcps if h.name == match[0])
    return None


# --------------------------------------------------------------------------
# TOOL 1 (mandatory): Log Interaction
# --------------------------------------------------------------------------

LOG_EXTRACTION_PROMPT = """You are a medical-sales data extraction assistant.
Extract structured fields from a field representative's free-text note about
a meeting with a Healthcare Professional (HCP).

Return STRICT JSON only, no prose, no markdown, matching this schema:
{
  "hcp_name": string,
  "interaction_type": one of ["visit","call","email","conference"],
  "products_discussed": [string, ...],
  "sentiment": one of ["positive","neutral","negative"],
  "samples_given": integer,
  "key_points": string (a concise 1-3 sentence summary of the discussion),
  "follow_up_action": string or null,
  "follow_up_date_hint": string or null   (natural language, e.g. "next week")
}
If a field is not mentioned, use a sensible default (0 for numbers, null for text).
"""


@tool("log_interaction")
def log_interaction_tool(raw_text: str, rep_id: Optional[str] = None) -> dict:
    """Log a new HCP interaction from a free-text chat message.

    Uses the LLM to extract entities (HCP name, products, sentiment, samples,
    follow-up) and a short summary from unstructured rep notes, then writes a
    new Interaction row to the database.
    """
    extracted = _call_json(fast_llm, LOG_EXTRACTION_PROMPT, raw_text)

    db = SessionLocal()
    try:
        hcp = _find_hcp(db, extracted.get("hcp_name", ""))
        if hcp is None:
            # auto-create a lightweight HCP record if truly unknown
            hcp = HCP(name=extracted.get("hcp_name") or "Unknown HCP")
            db.add(hcp)
            db.flush()

        interaction = Interaction(
            hcp_id=hcp.id,
            rep_id=rep_id,
            interaction_type=extracted.get("interaction_type", "visit"),
            interaction_date=dt.datetime.utcnow(),
            products_discussed=extracted.get("products_discussed", []),
            key_points=extracted.get("key_points", raw_text[:280]),
            sentiment=extracted.get("sentiment", "neutral"),
            samples_given=extracted.get("samples_given", 0) or 0,
            follow_up_action=extracted.get("follow_up_action"),
            source="chat",
            raw_input=raw_text,
        )
        db.add(interaction)
        db.commit()
        db.refresh(interaction)

        # If a follow-up was mentioned, hand off to the scheduler tool logic
        result = {
            "interaction_id": interaction.id,
            "hcp_name": hcp.name,
            "interaction_type": interaction.interaction_type,
            "products_discussed": interaction.products_discussed,
            "sentiment": interaction.sentiment,
            "samples_given": interaction.samples_given,
            "key_points": interaction.key_points,
            "follow_up_action": interaction.follow_up_action,
            "follow_up_date_hint": extracted.get("follow_up_date_hint"),
        }
        return result
    finally:
        db.close()


# --------------------------------------------------------------------------
# TOOL 2 (mandatory): Edit Interaction
# --------------------------------------------------------------------------

EDIT_PARSE_PROMPT = """You parse an instruction to modify a previously logged
HCP interaction. Return STRICT JSON only:
{
  "field": one of ["interaction_type","products_discussed","key_points",
                    "sentiment","samples_given","follow_up_action"],
  "new_value": string or array or integer (matching the field's type)
}
Examples:
"change sentiment to negative" -> {"field":"sentiment","new_value":"negative"}
"she also asked for pricing sheet" -> {"field":"follow_up_action","new_value":"Send pricing sheet"}
"""


@tool("edit_interaction")
def edit_interaction_tool(interaction_id: str, instruction: str) -> dict:
    """Edit a previously logged interaction using a natural-language instruction.

    Parses the instruction into a {field, new_value} pair via the LLM, applies
    the change, and writes an audit row to interaction_edit_log.
    """
    parsed = _call_json(fast_llm, EDIT_PARSE_PROMPT, instruction)
    field = parsed.get("field")
    new_value = parsed.get("new_value")

    db = SessionLocal()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if interaction is None:
            return {"error": f"No interaction found with id {interaction_id}"}

        if not field or not hasattr(interaction, field):
            return {"error": "Could not determine which field to edit from instruction."}

        old_value = getattr(interaction, field)
        setattr(interaction, field, new_value)
        interaction.updated_at = dt.datetime.utcnow()

        db.add(
            InteractionEditLog(
                interaction_id=interaction.id,
                edited_field=field,
                old_value=json.dumps(old_value) if not isinstance(old_value, str) else old_value,
                new_value=json.dumps(new_value) if not isinstance(new_value, str) else new_value,
            )
        )
        db.commit()
        db.refresh(interaction)

        return {
            "interaction_id": interaction.id,
            "field_changed": field,
            "old_value": old_value,
            "new_value": new_value,
        }
    finally:
        db.close()


# --------------------------------------------------------------------------
# TOOL 3: HCP Lookup / Profile
# --------------------------------------------------------------------------

@tool("hcp_lookup")
def hcp_lookup_tool(name_hint: str) -> dict:
    """Look up an HCP by name (fuzzy match) and return their profile plus a
    short history of recent interactions."""
    db = SessionLocal()
    try:
        hcp = _find_hcp(db, name_hint)
        if hcp is None:
            return {"error": f"No HCP found matching '{name_hint}'"}

        recent = (
            db.query(Interaction)
            .filter(Interaction.hcp_id == hcp.id)
            .order_by(Interaction.interaction_date.desc())
            .limit(5)
            .all()
        )
        return {
            "hcp": {
                "id": hcp.id,
                "name": hcp.name,
                "specialty": hcp.specialty,
                "hospital": hcp.hospital,
            },
            "recent_interactions": [
                {
                    "id": i.id,
                    "date": i.interaction_date.isoformat() if i.interaction_date else None,
                    "type": i.interaction_type,
                    "products": i.products_discussed,
                    "sentiment": i.sentiment,
                    "key_points": i.key_points,
                }
                for i in recent
            ],
        }
    finally:
        db.close()


# --------------------------------------------------------------------------
# TOOL 4: Follow-up Scheduler
# --------------------------------------------------------------------------

DATE_PARSE_PROMPT = """Convert a natural language relative date expression into
an absolute ISO date (YYYY-MM-DD), given today's date is {today}.
Return STRICT JSON only: {{"date": "YYYY-MM-DD"}}. If no date is implied, use
7 days from today as a sensible default.
"""


@tool("schedule_follow_up")
def schedule_follow_up_tool(
    description: str,
    hcp_name: Optional[str] = None,
    interaction_id: Optional[str] = None,
    date_hint: Optional[str] = None,
) -> dict:
    """Create a follow-up task/reminder extracted from a rep's conversation,
    resolving relative dates like 'next week' into an absolute due date."""
    today = dt.date.today().isoformat()
    prompt = DATE_PARSE_PROMPT.format(today=today)
    parsed = _call_json(fast_llm, prompt, date_hint or "in 7 days")
    due_date_str = parsed.get("date")
    try:
        due_date = dt.datetime.fromisoformat(due_date_str) if due_date_str else (
            dt.datetime.utcnow() + dt.timedelta(days=7)
        )
    except ValueError:
        due_date = dt.datetime.utcnow() + dt.timedelta(days=7)

    db = SessionLocal()
    try:
        hcp = _find_hcp(db, hcp_name) if hcp_name else None
        task = FollowUpTask(
            interaction_id=interaction_id,
            hcp_id=hcp.id if hcp else None,
            description=description,
            due_date=due_date,
        )
        db.add(task)
        db.commit()
        db.refresh(task)
        return {
            "task_id": task.id,
            "description": task.description,
            "due_date": task.due_date.isoformat(),
            "hcp_name": hcp.name if hcp else hcp_name,
        }
    finally:
        db.close()


# --------------------------------------------------------------------------
# TOOL 5: Interaction Summary / Insights (uses the larger model for narrative)
# --------------------------------------------------------------------------

SUMMARY_PROMPT = """You are a life-science field-sales strategist. Given a
JSON list of past interactions with a Healthcare Professional, write a short
briefing (max 120 words) a rep can read right before their next visit:
cover overall sentiment trend, most-discussed products, and one suggested
talking point. Plain text, no markdown headers."""


@tool("interaction_insights")
def interaction_insights_tool(name_hint: str) -> dict:
    """Generate a narrative pre-visit briefing for a given HCP by summarizing
    their interaction history (sentiment trend, top products, suggested talking
    point) using the larger Groq model for richer reasoning."""
    db = SessionLocal()
    try:
        hcp = _find_hcp(db, name_hint)
        if hcp is None:
            return {"error": f"No HCP found matching '{name_hint}'"}

        interactions = (
            db.query(Interaction)
            .filter(Interaction.hcp_id == hcp.id)
            .order_by(Interaction.interaction_date.desc())
            .limit(15)
            .all()
        )
        if not interactions:
            return {"hcp_name": hcp.name, "briefing": "No prior interactions logged yet."}

        payload = json.dumps(
            [
                {
                    "date": i.interaction_date.isoformat() if i.interaction_date else None,
                    "type": i.interaction_type,
                    "products": i.products_discussed,
                    "sentiment": i.sentiment,
                    "key_points": i.key_points,
                }
                for i in interactions
            ]
        )
        resp = smart_llm.invoke([("system", SUMMARY_PROMPT), ("human", payload)])
        return {"hcp_name": hcp.name, "briefing": resp.content.strip()}
    finally:
        db.close()


ALL_TOOLS = [
    log_interaction_tool,
    edit_interaction_tool,
    hcp_lookup_tool,
    schedule_follow_up_tool,
    interaction_insights_tool,
]

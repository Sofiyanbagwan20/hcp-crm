import json
import os
from types import SimpleNamespace

from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
FAST_MODEL = os.getenv("GROQ_MODEL_FAST", "gemma2-9b-it")
SMART_MODEL = os.getenv("GROQ_MODEL_SMART", "llama-3.3-70b-versatile")


class _FallbackLLM:
    def __init__(self, default_content: str = "{}"):
        self.default_content = default_content

    def invoke(self, messages):
        system_prompt = ""
        human_prompt = ""
        for role, content in messages:
            if role == "system":
                system_prompt = content
            elif role == "human":
                human_prompt = content

        lower_prompt = (system_prompt + "\n" + human_prompt).lower()

        if "classify the rep's message" in lower_prompt or "return strict json only" in lower_prompt:
            if any(token in lower_prompt for token in ["change", "edit", "update", "correct"]):
                return SimpleNamespace(content='{"intent": "edit_interaction"}')
            if any(token in lower_prompt for token in ["who", "profile", "history", "last met", "meet"]):
                return SimpleNamespace(content='{"intent": "hcp_lookup"}')
            if any(token in lower_prompt for token in ["remind", "follow-up", "schedule", "task"]):
                return SimpleNamespace(content='{"intent": "schedule_follow_up"}')
            if any(token in lower_prompt for token in ["briefing", "summary", "before i meet"]):
                return SimpleNamespace(content='{"intent": "interaction_insights"}')
            return SimpleNamespace(content='{"intent": "log_interaction"}')

        if "extract structured fields" in lower_prompt:
            payload = {
                "hcp_name": "Unknown HCP",
                "interaction_type": "visit",
                "products_discussed": [],
                "sentiment": "neutral",
                "samples_given": 0,
                "key_points": human_prompt[:180] or "Discussed the account and next steps.",
                "follow_up_action": None,
                "follow_up_date_hint": None,
            }
            return SimpleNamespace(content=json.dumps(payload))

        if "convert a natural language relative date expression" in lower_prompt:
            return SimpleNamespace(content='{"date": "2026-07-15"}')

        if "given a json list of past interactions" in lower_prompt:
            return SimpleNamespace(content="No prior interactions logged yet.")

        return SimpleNamespace(content=self.default_content)


if GROQ_API_KEY:
    from langchain_groq import ChatGroq

    # gemma2-9b-it: fast, cheap, deterministic -> used for classification / extraction
    fast_llm = ChatGroq(model=FAST_MODEL, api_key=GROQ_API_KEY, temperature=0)

    # llama-3.3-70b-versatile: used where richer reasoning/narrative generation helps
    smart_llm = ChatGroq(model=SMART_MODEL, api_key=GROQ_API_KEY, temperature=0.3)
else:
    fast_llm = _FallbackLLM()
    smart_llm = _FallbackLLM(default_content="Briefing unavailable in local mode.")

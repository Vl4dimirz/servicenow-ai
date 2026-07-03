"""servicenow-ai - an AI service that triages ServiceNow incidents.

Flow: pull open incidents from a ServiceNow instance over its REST Table API ->
ask an LLM (Claude) to categorize each and draft a one-line summary + a concrete
first step -> write that back onto the incident as a work note (and set the
category). This is the shape of an "AI-powered ServiceNow integration":
Python + REST API + LLM + prompt engineering. The AI provider is swappable -
Azure OpenAI drops in the same way (same call, different client).
"""
from __future__ import annotations

import json
import os

import httpx
from anthropic import Anthropic


def _load_env() -> None:
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_load_env()

SN_URL = os.environ["SN_URL"].rstrip("/")
AUTH = (os.environ["SN_USER"], os.environ["SN_PASS"])
claude = Anthropic()  # reads ANTHROPIC_API_KEY
HEADERS = {"Accept": "application/json", "Content-Type": "application/json"}


def list_open_incidents(limit: int = 5) -> list[dict]:
    """Newest active incidents from ServiceNow's Table API."""
    r = httpx.get(
        f"{SN_URL}/api/now/table/incident",
        params={
            "sysparm_query": "active=true^ORDERBYDESCsys_created_on",
            "sysparm_limit": limit,
            "sysparm_fields": "sys_id,number,short_description,description,category,priority",
        },
        auth=AUTH, headers=HEADERS, timeout=30,
    )
    r.raise_for_status()
    return r.json()["result"]


def ai_triage(inc: dict) -> dict:
    """Ask Claude to triage one incident -> structured JSON."""
    prompt = (
        "You are an IT service-desk triage assistant. Given a ServiceNow incident, reply with "
        'ONLY JSON: {"category": one of ["inquiry","software","hardware","network","database"], '
        '"suggested_priority": integer 1-4 (1=critical), "summary": one sentence, '
        '"next_step": one concrete first action for an agent}.\n\n'
        f"Incident {inc.get('number')}\n"
        f"Title: {inc.get('short_description')}\n"
        f"Details: {inc.get('description') or '(none)'}"
    )
    msg = claude.messages.create(
        model="claude-haiku-4-5-20251001", max_tokens=300,
        messages=[{"role": "user", "content": prompt}],
    )
    text = "".join(b.text for b in msg.content if getattr(b, "type", None) == "text")
    return json.loads(text[text.find("{"): text.rfind("}") + 1])


def apply_triage(sys_id: str, tri: dict) -> None:
    """Write the AI result back onto the incident (category + a work note)."""
    note = (f"[AI triage] {tri['summary']}\n"
            f"Suggested priority: {tri['suggested_priority']}\n"
            f"Recommended first step: {tri['next_step']}")
    r = httpx.patch(
        f"{SN_URL}/api/now/table/incident/{sys_id}",
        json={"category": tri["category"], "work_notes": note},
        auth=AUTH, headers=HEADERS, timeout=30,
    )
    r.raise_for_status()


def run(limit: int = 5) -> None:
    incidents = list_open_incidents(limit)
    print(f"Found {len(incidents)} open incident(s). Triaging with Claude...\n")
    for inc in incidents:
        tri = ai_triage(inc)
        apply_triage(inc["sys_id"], tri)
        print(f"- {inc['number']}: {(inc.get('short_description') or '')[:55]}")
        print(f"    AI -> category={tri['category']}  priority={tri['suggested_priority']}")
        print(f"    summary: {tri['summary']}")
        print(f"    next step: {tri['next_step']}\n")
    print("Done. Open the incidents in ServiceNow - each has an AI triage work note.")


if __name__ == "__main__":
    run()

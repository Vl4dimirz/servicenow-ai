# servicenow-ai

An AI service that **triages ServiceNow incidents**. It pulls open incidents over
the ServiceNow REST API, uses an LLM (Claude) to categorize each one and draft a
one-line summary plus a concrete first step, then writes that back onto the
incident as a work note.

![Claude triaging ServiceNow incidents through the REST API](servicenow-ai-demo.png)

## How it works

```
ServiceNow REST Table API  ->  Python  ->  LLM (Claude)  ->  back to ServiceNow
   (open incidents)            triage       structured JSON    (category + work note)
```

- Pulls active incidents from `/api/now/table/incident` (basic auth).
- Prompts Claude for structured triage: `category`, `suggested_priority`, a one-line
  `summary`, and a concrete `next_step` (returned as JSON, so it drops straight into
  the workflow).
- Writes the result back: sets the incident category and adds an `[AI triage]` work note.

The AI provider is swappable - **Azure OpenAI** drops in the same way (same call,
different client).

## Run it

1. Point it at a ServiceNow instance (a free Personal Developer Instance works), or
   use the included mock while you wait for one:
   ```bash
   python mock_servicenow.py     # a local mirror of the Table API, with sample incidents
   ```
2. Copy `.env.example` to `.env` and fill in `SN_URL`, `SN_USER`, `SN_PASS`,
   `ANTHROPIC_API_KEY`.
3. Install and run:
   ```bash
   python -m venv .venv && . .venv/Scripts/activate   # or .venv/bin/activate
   pip install -r requirements.txt
   python sn_ai.py
   ```

The code targets ServiceNow's real REST API, so moving from the mock to a real
instance is just changing `SN_URL`.

## Stack

Python · ServiceNow REST Table API · Anthropic Claude · httpx

MIT licensed.

"""Client-facing demo image: Claude triaging real ServiceNow incidents through
the REST API. Records the run to an SVG. (Run with the mock or a real instance up.)"""
import os

from rich.console import Console

import sn_ai

ROOT = os.path.dirname(os.path.abspath(__file__))
con = Console(record=True, width=106)
con.print()
con.rule("[bold]servicenow-ai   -   AI triage of ServiceNow incidents (Python + REST API + Claude)[/bold]")
con.print()

incidents = sn_ai.list_open_incidents(5)
con.print(f"[dim]Pulled {len(incidents)} open incidents from ServiceNow's REST Table API[/dim]\n")

for inc in incidents:
    tri = sn_ai.ai_triage(inc)
    sn_ai.apply_triage(inc["sys_id"], tri)
    con.print(f"[bold cyan]{inc['number']}[/bold cyan]  {inc['short_description']}")
    con.print(f"   [dim]Claude triages ->[/dim]  category=[bold]{tri['category']}[/bold]   "
              f"priority=[bold yellow]{tri['suggested_priority']}[/bold yellow]")
    con.print(f"   [dim]summary[/dim]   {tri['summary']}")
    con.print(f"   [green]next step[/green]   {tri['next_step'][:96]}\n")

con.print("[green]Every incident is updated back in ServiceNow with the AI category + a triage work note.[/green]")
con.save_svg(os.path.join(ROOT, "servicenow-ai-demo.svg"), title="servicenow-ai")
print("saved servicenow-ai-demo.svg")

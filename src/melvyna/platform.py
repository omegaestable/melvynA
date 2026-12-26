"""Read-only Platform discovery. No inference, VM wake or project contents."""

import httpx

from . import USER_AGENT
from .credentials import ProblemError, load_key
from .providers import OM, ROSTER


async def status(
    *,
    team_name="Costa Rica",
    project_name="melvynA",
    transport=None,
    key_loader=load_key,
    usage=False,
    capacity=False,
):
    if not team_name.strip() or not project_name.strip():
        raise ProblemError("A team and project name are required")
    async with httpx.AsyncClient(
        transport=transport,
        trust_env=False,
        follow_redirects=False,
        timeout=20,
        headers={"Authorization": "Bearer " + key_loader("platform"), "User-Agent": USER_AGENT},
    ) as client:

        async def read(path, payload):
            response = await client.post(OM + "/" + path, json=payload)
            if response.status_code != 200:
                raise ProblemError(f"Platform {path} returned HTTP {response.status_code}")
            return response.json()

        async def find(path, field, name, **payload):
            matches = set()
            for _ in range(20):
                page = await read(path, payload)
                for row in page[field]:
                    if name in (row["name"], row.get("display_name")):
                        matches.add(row["id"])
                if not page.get("next"):
                    if len(matches) != 1 or not all(matches):
                        raise ProblemError(f"Expected one accessible {name} in {field}")
                    return matches.pop()
                payload["after"] = page["next"]
            raise ProblemError("Platform pagination limit reached")

        try:
            team = await find("orgs", "orgs", team_name)
            await find("org_projects", "projects", project_name, team=team)
            if capacity:
                vm = await read("open", {"team": team, "wake": False, "ticket": False})
                account = (await read("account", {}))["id"]
                private = await read("private_projects", {"team": team})
                # This owner view does not attribute projects to individual members.
                return {
                    "team": team_name,
                    "vm_state": vm["state"],
                    "account_private_cap": private["caps"].get(account),
                    "team_private_projects": len(private["projects"]),
                }
            if usage:
                data = await read("org_model_usage", {"team": team})
                return {
                    "team": team_name,
                    "scope": "team-wide",
                    "windows": [
                        {k: row.get(k) for k in ("window", "spent_usd", "limit_usd", "resets_at")}
                        for row in data["windows"]
                    ],
                }
            catalog = await read("model_catalog", {})
            busy = set(catalog["busy_swarm_models"])
            offered = set(catalog["swarm_models"])
            return {
                "team": team_name,
                "project": project_name,
                "max_subagents": catalog.get("max_subagents"),
                "ultramath_swarm": {
                    name: "busy" if mid in busy else "offered" if mid in offered else "unlisted"
                    for name, mid in ROSTER.items()
                },
            }
        except (httpx.HTTPError, ValueError, TypeError, KeyError, AttributeError):
            raise ProblemError("Platform unavailable or unexpected response") from None

"""Read-only Platform discovery. No inference, VM operations or project contents."""

import httpx

from .credentials import ProblemError, load_key
from .providers import OM, ROSTER


async def status(*, transport=None, key_loader=load_key):
    async with httpx.AsyncClient(
        transport=transport,
        trust_env=False,
        follow_redirects=False,
        timeout=20,
        headers={"Authorization": "Bearer " + key_loader("platform"), "User-Agent": "melvynA/0.1"},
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
            team = await find("orgs", "orgs", "Costa Rica")
            await find("org_projects", "projects", "melvynA", team=team)
            catalog = await read("model_catalog", {})
            busy = set(catalog["busy_swarm_models"])
            offered = set(catalog["swarm_models"])
            return {
                "team": "Costa Rica",
                "project": "melvynA",
                "ultramath_swarm": {
                    name: "busy" if mid in busy else "offered" if mid in offered else "unlisted"
                    for name, mid in ROSTER.items()
                },
            }
        except (httpx.HTTPError, ValueError, TypeError, KeyError, AttributeError):
            raise ProblemError("Platform unavailable or unexpected response") from None

import httpx
from ..core.store import ContactStore


async def run(client: httpx.AsyncClient, domain: str, store: ContactStore):
    org = domain.split(".")[0]

    try:
        r = await client.get(f"https://registry.npmjs.org/-/org/{org}/package")
        if r.status_code == 200:
            for pkg in list(r.json().keys())[:3]:
                pr = await client.get(f"https://registry.npmjs.org/@{org}/{pkg}")
                if pr.status_code == 200:
                    for m in pr.json().get("maintainers", []):
                        if m.get("email"):
                            store.add(m["email"], "email", "npm", f"NPM maintainer @{org}/{pkg}")
    except Exception:
        pass

    try:
        r = await client.get(f"https://pypi.org/pypi/{org}/json")
        if r.status_code == 200:
            info = r.json().get("info", {})
            e = info.get("author_email") or info.get("maintainer_email")
            if e:
                store.add(e, "email", "pypi", f"PyPI package '{org}'")
    except Exception:
        pass

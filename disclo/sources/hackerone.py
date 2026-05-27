import httpx
from ..core.store import ContactStore


async def run(client: httpx.AsyncClient, domain: str, store: ContactStore):
    org = domain.split(".")[0]
    try:
        r = await client.get(f"https://hackerone.com/{org}", headers={"Accept": "application/json"})
        if r.status_code == 200:
            store.add(f"https://hackerone.com/{org}", "url", "hackerone", "Direct H1 handle match")
    except Exception:
        pass
    try:
        r = await client.get(f"https://bugcrowd.com/{org}")
        if r.status_code == 200 and "bugcrowd.com" in str(r.url):
            store.add(str(r.url), "url", "bugcrowd", "Bugcrowd program page")
    except Exception:
        pass

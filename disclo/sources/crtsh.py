import httpx
from ..core.store import ContactStore
from ..core.utils import emails_from


async def run(client: httpx.AsyncClient, domain: str, store: ContactStore):
    try:
        r = await client.get("https://crt.sh/", params={"q": f"%.{domain}", "output": "json"}, timeout=20.0)
        if r.status_code == 200:
            for cert in r.json()[:50]:
                text = cert.get("name_value", "") + " " + cert.get("issuer_name", "")
                for e in emails_from(text):
                    store.add(e, "email", "crtsh", f"cert: {cert.get('name_value', '')[:60]}")
    except Exception:
        pass

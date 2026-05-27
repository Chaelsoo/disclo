import httpx
from ..core.store import ContactStore
from ..core.utils import emails_from


async def run(client: httpx.AsyncClient, domain: str, store: ContactStore):
    for url in [f"https://{domain}/.well-known/security.txt", f"https://{domain}/security.txt"]:
        try:
            r = await client.get(url)
            if r.status_code == 200 and ("contact" in r.text.lower() or "@" in r.text):
                for line in r.text.splitlines():
                    line = line.strip()
                    if line.startswith("#") or not line:
                        continue
                    if line.lower().startswith("contact:"):
                        val = line.split(":", 1)[1].strip()
                        if val.startswith("mailto:"):
                            val = val[7:]
                        if "@" in val:
                            store.add(val, "email", "security.txt")
                        elif val.startswith("http"):
                            store.add(val, "url", "security.txt")
                    for e in emails_from(line):
                        store.add(e, "email", "security.txt")
                return
        except Exception:
            pass

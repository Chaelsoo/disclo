import re
import httpx
from ..core.store import ContactStore
from ..core.utils import emails_from

SEC_PATHS = ["/security", "/responsible-disclosure", "/vulnerability-disclosure", "/bug-bounty", "/bugbounty"]
CONTACT_PATHS = ["/contact", "/contact-us", "/about", "/about-us", "/team", "/company", "/support"]
GENERIC = {"contact", "info", "hello", "support", "team", "press", "admin", "hi"}
FREE_MAIL = {"gmail.com", "yahoo.com", "hotmail.com", "outlook.com"}


async def run(client: httpx.AsyncClient, domain: str, store: ContactStore):
    org = domain.split(".")[0].lower()

    for path in SEC_PATHS:
        try:
            r = await client.get(f"https://{domain}{path}", timeout=10.0)
            if r.status_code == 200:
                text = re.sub(r"<[^>]+>", " ", r.text)
                for e in emails_from(text):
                    if any(kw in e.lower() for kw in ["security", "abuse", "vuln", "psirt", "disclosure", "bounty"]):
                        store.add(e, "email", "security_page", f"Found at {path}")
                for u in re.findall(r"https?://(?:hackerone|bugcrowd|intigriti|yeswehack)\.com/[^\s\"'<>]+", text):
                    store.add(u, "url", "security_page", f"Disclosure platform at {path}")
        except Exception:
            pass

    for path in CONTACT_PATHS:
        try:
            r = await client.get(f"https://{domain}{path}", timeout=10.0)
            if r.status_code == 200:
                text = re.sub(r"<[^>]+>", " ", r.text)
                for e in emails_from(text):
                    edomain = e.split("@")[-1].lower()
                    prefix = e.split("@")[0].lower()
                    if edomain in FREE_MAIL:
                        continue
                    if org in edomain or domain in edomain:
                        store.add(e, "email", "security_page", f"Contact page: {path}")
                    elif prefix in GENERIC:
                        store.add(e, "email", "security_page", f"Contact page fallback: {path}")
        except Exception:
            pass

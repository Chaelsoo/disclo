import os
import re
import httpx
from ..core.store import ContactStore
from ..core.utils import emails_from


async def run(client: httpx.AsyncClient, domain: str, store: ContactStore):
    token = os.environ.get("GITHUB_TOKEN")
    org = domain.split(".")[0]
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    # SECURITY.md
    for url in [
        f"https://raw.githubusercontent.com/{org}/.github/main/SECURITY.md",
        f"https://raw.githubusercontent.com/{org}/.github/master/SECURITY.md",
    ]:
        try:
            r = await client.get(url, headers=headers)
            if r.status_code == 200:
                for e in emails_from(r.text):
                    store.add(e, "email", "github_security_md", url)
                for u in re.findall(r"https?://[^\s\)]+", r.text):
                    if any(k in u.lower() for k in ["report", "vuln", "security", "disclosure"]):
                        store.add(u, "url", "github_security_md", "SECURITY.md link")
        except Exception:
            pass

    # Org members
    try:
        r = await client.get(f"https://api.github.com/orgs/{org}/members", headers=headers, params={"per_page": 20})
        if r.status_code == 200:
            for member in r.json()[:10]:
                username = member.get("login", "")
                pr = await client.get(f"https://api.github.com/users/{username}", headers=headers)
                if pr.status_code == 200:
                    data = pr.json()
                    if data.get("email"):
                        store.add(data["email"], "email", "github_org", f"GitHub member @{username}")
                    if data.get("html_url"):
                        store.add(data["html_url"], "github", "github_org", f"@{username}")
    except Exception:
        pass

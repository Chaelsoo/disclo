import re
import json
import httpx
from ..core.store import ContactStore
from ..core.utils import emails_from

SEC_KW = ["security", "appsec", "psirt", "vulnerability", "infosec", "bug bounty", "cve"]
HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124.0.0.0 Safari/537.36"}


async def run(client: httpx.AsyncClient, domain: str, store: ContactStore):
    org = domain.split(".")[0]
    for handle in [org, f"{org}sec", f"{org}security", f"{org}psirt"]:
        await _scan(client, handle, org, store)


async def _scan(client: httpx.AsyncClient, handle: str, org: str, store: ContactStore):
    try:
        r = await client.get(
            f"https://syndication.twitter.com/srv/timeline-profile/screen-name/{handle}",
            headers=HEADERS,
            timeout=12.0,
        )
        if r.status_code != 200:
            return
        m = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', r.text, re.DOTALL)
        if not m:
            return
        data = json.loads(m.group(1))
        entries = data.get("props", {}).get("pageProps", {}).get("timeline", {}).get("entries", [])
        if not entries:
            return

        user = entries[0].get("content", {}).get("tweet", {}).get("user", {})
        screen_name = user.get("screen_name", handle)
        desc = user.get("description", "")
        name = user.get("name", "")

        is_sec = any(k in desc.lower() or k in name.lower() for k in SEC_KW)
        is_co = org.lower() in screen_name.lower()
        is_sec_handle = any(k in screen_name.lower() for k in ["sec", "security", "psirt"])

        if is_co or is_sec or is_sec_handle:
            store.add(f"https://twitter.com/{screen_name}", "twitter", "twitter", f"{name} - {desc[:80]}")

        for e in emails_from(desc):
            store.add(e, "email", "twitter", f"Twitter bio @{screen_name}")

        for entry in entries:
            tweet = entry.get("content", {}).get("tweet", {})
            text = tweet.get("full_text", "")
            if not any(k in text.lower() for k in SEC_KW):
                continue
            for mention in tweet.get("entities", {}).get("user_mentions", []):
                mh = mention.get("screen_name", "")
                if mh and mh.lower() != screen_name.lower():
                    store.add(f"https://twitter.com/{mh}", "twitter", "twitter",
                               f"Mentioned in security tweet by @{screen_name}")

    except Exception:
        pass

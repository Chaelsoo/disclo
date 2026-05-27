import urllib.parse
import httpx
from ..core.store import ContactStore


async def run(client: httpx.AsyncClient, domain: str, store: ContactStore):
    org = domain.split(".")[0]
    try:
        r = await client.get(
            "https://itunes.apple.com/search",
            params={"term": org, "entity": "software", "limit": 10},
            timeout=12.0,
        )
        if r.status_code != 200:
            return
        for app in r.json().get("results", []):
            bundle = app.get("bundleId", "")
            seller_url = app.get("sellerUrl", "") or ""
            artist = app.get("artistName", "")
            track = app.get("trackName", "")

            seller_domain = urllib.parse.urlparse(seller_url).netloc.lower().lstrip("www.") if seller_url else ""
            parts = bundle.lower().split(".")
            bundle_match = (
                parts[0] == org.lower()
                or (len(parts) > 1 and parts[1] == org.lower())
                or bundle.lower().startswith(org.lower() + ".")
            )
            if not (bundle_match or seller_domain == domain.lower()):
                continue

            if seller_url:
                store.add(seller_url, "url", "appstore", f"App Store seller URL - {track}")
            if artist:
                store.add(artist, "other", "appstore", f"App Store developer - {track}")
    except Exception:
        pass

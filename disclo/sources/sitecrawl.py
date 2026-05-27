import re
import httpx
from ..core.store import ContactStore
from ..core.utils import emails_from

NOISE = {"gmail.com", "yahoo.com", "hotmail.com", "example.com", "test.com", "w3.org", "schema.org"}
ASSET_RE = re.compile(r"\.(css|js|png|jpg|gif|svg|ico|woff|xml)(\?|$)")


async def run(client: httpx.AsyncClient, domain: str, store: ContactStore):
    org = domain.split(".")[0].lower()
    pages = await _discover(client, domain)

    for url in list(pages)[:30]:
        if ASSET_RE.search(url):
            continue
        await _crawl(client, url, org, domain, store)

    await _wordpress(client, domain, store)


async def _discover(client: httpx.AsyncClient, domain: str) -> set:
    pages = set()
    for path in ["/sitemap.xml", "/sitemap_index.xml", "/wp-sitemap.xml", "/robots.txt"]:
        try:
            r = await client.get(f"https://{domain}{path}", timeout=10.0, headers={"User-Agent": "Mozilla/5.0"})
            if r.status_code != 200:
                continue
            if path == "/robots.txt":
                for sm in re.findall(r"Sitemap:\s*(https?://[^\s]+)", r.text, re.IGNORECASE):
                    r2 = await client.get(sm, timeout=10.0)
                    pages.update(re.findall(r"<loc>(https?://[^<]+)</loc>", r2.text))
            else:
                children = re.findall(r"<sitemap>\s*<loc>(https?://[^<]+)</loc>", r.text)
                if children:
                    for sm in children[:5]:
                        r2 = await client.get(sm, timeout=10.0)
                        pages.update(re.findall(r"<loc>(https?://[^<]+)</loc>", r2.text))
                else:
                    pages.update(re.findall(r"<loc>(https?://[^<]+)</loc>", r.text))
            if pages:
                break
        except Exception:
            pass

    if not pages:
        try:
            r = await client.get(f"https://{domain}", timeout=10.0, headers={"User-Agent": "Mozilla/5.0"})
            for href in re.findall(r'href=["\']([^"\'<>\s]+)["\']', r.text):
                if href.startswith("/") and not ASSET_RE.search(href):
                    pages.add(f"https://{domain}{href}")
        except Exception:
            pass

    return pages


async def _crawl(client: httpx.AsyncClient, url: str, org: str, domain: str, store: ContactStore):
    try:
        r = await client.get(url, timeout=10.0, headers={"User-Agent": "Mozilla/5.0"})
        if r.status_code != 200:
            return
        text = r.text
        for e in emails_from(re.sub(r"<[^>]+>", " ", text)):
            edomain = e.split("@")[-1].lower()
            if edomain not in NOISE and (org in edomain or domain in edomain):
                store.add(e, "email", "sitecrawl", f"Found at {url}")
        for name in re.findall(r'"author"[^}]{0,150}"name"\s*:\s*"([^"]{3,60})"', text):
            if not any(c in name for c in ["@", "http", "{", "<"]):
                store.add(name, "other", "sitecrawl", f"Author at {url} - search on LinkedIn/Twitter")
    except Exception:
        pass


async def _wordpress(client: httpx.AsyncClient, domain: str, store: ContactStore):
    try:
        r = await client.get(f"https://{domain}/wp-json/wp/v2/users", timeout=10.0,
                             headers={"User-Agent": "Mozilla/5.0"})
        if r.status_code == 200:
            for user in r.json():
                name = user.get("name", "")
                slug = user.get("slug", "")
                if name:
                    store.add(name, "other", "sitecrawl", f"WordPress author @{slug}")
                    if slug:
                        store.add(f"{slug}@{domain}", "email", "sitecrawl",
                                  f"Inferred from WP author slug '{slug}'")
    except Exception:
        pass

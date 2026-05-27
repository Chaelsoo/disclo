import asyncio
import httpx
from .store import ContactStore
from ..sources import (
    security_txt, security_page, dns_records, crtsh,
    hackerone, github, npm, jobs, nvd, twitter, sitecrawl, appstore,
)

TIMEOUT = httpx.Timeout(15.0)
HEADERS = {"User-Agent": "disclo/1.0 (security contact finder)"}


async def run(domain: str, store: ContactStore):
    async with httpx.AsyncClient(timeout=TIMEOUT, follow_redirects=True, headers=HEADERS) as client:
        await asyncio.gather(
            security_txt.run(client, domain, store),
            security_page.run(client, domain, store),
            dns_records.run(domain, store),
            crtsh.run(client, domain, store),
            hackerone.run(client, domain, store),
            github.run(client, domain, store),
            npm.run(client, domain, store),
            jobs.run(client, domain, store),
            nvd.run(client, domain, store),
            twitter.run(client, domain, store),
            sitecrawl.run(client, domain, store),
            appstore.run(client, domain, store),
            return_exceptions=True,
        )

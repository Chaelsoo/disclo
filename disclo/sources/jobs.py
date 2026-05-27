import httpx
from ..core.store import ContactStore

SEC_KW = ["security", "appsec", "psirt", "vulnerability", "infosec", "devsecops"]


async def run(client: httpx.AsyncClient, domain: str, store: ContactStore):
    org = domain.split(".")[0]

    try:
        r = await client.get(f"https://api.lever.co/v0/postings/{org}", params={"mode": "json"})
        if r.status_code == 200:
            for post in r.json():
                if any(k in post.get("text", "").lower() for k in SEC_KW):
                    url = post.get("hostedUrl", "")
                    if url:
                        store.add(url, "url", "job_posting", f"Lever: {post.get('text')}")
    except Exception:
        pass

    try:
        r = await client.get(f"https://boards-api.greenhouse.io/v1/boards/{org}/jobs", params={"content": "true"})
        if r.status_code == 200:
            for job in r.json().get("jobs", []):
                if any(k in job.get("title", "").lower() for k in SEC_KW):
                    url = job.get("absolute_url", "")
                    if url:
                        store.add(url, "url", "job_posting", f"Greenhouse: {job.get('title')}")
    except Exception:
        pass

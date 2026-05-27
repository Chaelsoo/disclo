import httpx
from ..core.store import ContactStore
from ..core.utils import emails_from

SKIP_SOURCES = {"cve@mitre.org", "nvd@nist.gov"}
PLATFORMS = {"hackerone.com": "hackerone", "bugcrowd.com": "bugcrowd"}


async def run(client: httpx.AsyncClient, domain: str, store: ContactStore):
    org = domain.split(".")[0]

    for params in [
        {"virtualMatchString": f"cpe:2.3:a:{org}:{org}", "resultsPerPage": 20},
        {"keywordSearch": domain, "resultsPerPage": 10},
    ]:
        try:
            r = await client.get(
                "https://services.nvd.nist.gov/rest/json/cves/2.0",
                params=params,
                timeout=20.0,
            )
            if r.status_code != 200:
                continue
            for v in r.json().get("vulnerabilities", []):
                cve = v.get("cve", {})
                cid = cve.get("id", "")
                src = cve.get("sourceIdentifier", "")
                if src and "@" in src and src not in SKIP_SOURCES:
                    store.add(src, "email", "nvd_cve", f"CVE sourceIdentifier ({cid})")
                for ref in cve.get("references", []):
                    url = ref.get("url", "")
                    for platform, tag in PLATFORMS.items():
                        if platform in url:
                            store.add(url, "url", tag, f"CVE reference ({cid})")
        except Exception:
            pass

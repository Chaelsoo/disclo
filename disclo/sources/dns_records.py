import re
import dns.resolver
from ..core.store import ContactStore


async def run(domain: str, store: ContactStore):
    try:
        answers = dns.resolver.resolve(f"_dmarc.{domain}", "TXT")
        for rdata in answers:
            txt = b"".join(rdata.strings).decode("utf-8", errors="ignore")
            for m in re.finditer(r"(?:rua|ruf)=mailto:([^\s;,]+)", txt, re.IGNORECASE):
                tag = m.group(0).split("=")[0].upper()
                store.add(m.group(1), "email", "dns_dmarc", f"DMARC {tag} address")
    except Exception:
        pass

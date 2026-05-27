#!/usr/bin/env python3
import asyncio
import sys
import os

try:
    import httpx
    import dns.resolver
except ImportError:
    print("Missing dependencies. Run: pip install httpx dnspython")
    sys.exit(1)

from disclo.core.store import ContactStore
from disclo.core.runner import run
from disclo.output.printer import Spinner, print_results


def main():
    if len(sys.argv) != 2:
        print("usage: python disclo.py <domain>")
        sys.exit(1)

    domain = sys.argv[1].lower().strip()
    domain = domain.removeprefix("https://").removeprefix("http://").rstrip("/")

    store = ContactStore()
    spinner = Spinner(domain)
    spinner.start()

    try:
        asyncio.run(run(domain, store))
    finally:
        spinner.stop()

    print_results(domain, store)


if __name__ == "__main__":
    main()

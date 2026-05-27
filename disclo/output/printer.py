import sys
import itertools
import threading
import time
from ..core.store import ContactStore

RESET  = "\033[0m";  BOLD   = "\033[1m"
GREEN  = "\033[92m"; CYAN   = "\033[96m"
YELLOW = "\033[93m"; DIM    = "\033[2m"
RED    = "\033[91m"

TYPE_COLOR = {
    "email":   GREEN,
    "url":     CYAN,
    "twitter": CYAN,
    "linkedin":CYAN,
    "github":  CYAN,
    "other":   DIM,
}

SPINNER_FRAMES = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]


class Spinner:
    def __init__(self, domain: str):
        self._domain = domain
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._spin, daemon=True)

    def _spin(self):
        for frame in itertools.cycle(SPINNER_FRAMES):
            if self._stop.is_set():
                break
            sys.stdout.write(f"\r  {CYAN}{frame}{RESET}  scanning {DIM}{self._domain}{RESET}  ")
            sys.stdout.flush()
            time.sleep(0.08)
        sys.stdout.write("\r" + " " * 50 + "\r")
        sys.stdout.flush()

    def start(self):
        self._thread.start()

    def stop(self):
        self._stop.set()
        self._thread.join()


def print_results(domain: str, store: ContactStore):
    print(f"\n{BOLD}disclo{RESET} → {CYAN}{domain}{RESET}")
    print("─" * 70)

    if not store.contacts:
        print(f"  {RED}no contacts found{RESET}")
    else:
        by_source: dict = {}
        for c in store.contacts:
            by_source.setdefault(c.source, []).append(c)

        for source, items in sorted(by_source.items()):
            print(f"\n  {BOLD}{YELLOW}[{source}]{RESET}")
            for c in items:
                color = TYPE_COLOR.get(c.type, DIM)
                ctx = f"  {DIM}← {c.context}{RESET}" if c.context else ""
                print(f"    {color}{c.value}{RESET}  {DIM}({c.type}){RESET}{ctx}")

    print(f"\n  {DIM}Total: {len(store)} contacts found{RESET}\n")

from dataclasses import dataclass, field


@dataclass
class Contact:
    value: str
    type: str       # email | url | twitter | linkedin | github | other
    source: str
    context: str = ""

    def __eq__(self, other):
        return self.value.lower() == other.value.lower() and self.type == other.type

    def __hash__(self):
        return hash((self.value.lower(), self.type))


class ContactStore:
    def __init__(self):
        self._seen: set[tuple] = set()
        self.contacts: list[Contact] = []

    def add(self, value: str, typ: str, source: str, context: str = ""):
        value = value.strip()
        key = (value.lower(), typ)
        if key not in self._seen:
            self._seen.add(key)
            self.contacts.append(Contact(value, typ, source, context))

    def __len__(self):
        return len(self.contacts)

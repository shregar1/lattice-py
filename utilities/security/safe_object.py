from typing import Any

from utilities.security.abstraction import ISecurityUtility


# Names that reach into the language instead of the data once an object is merged into another:
# "__proto__" in JavaScript, "__class__" in Python.
class SafeObjectUtility(ISecurityUtility):
    @staticmethod
    def is_safe(data: Any) -> bool:
        waiting = [data]
        while waiting:
            value = waiting.pop()
            if isinstance(value, dict):
                for name, item in value.items():
                    if isinstance(name, str) and name.startswith("__") and name.endswith("__"):
                        return False
                    if name == "constructor" and isinstance(item, dict) and "prototype" in item:
                        return False
                    waiting.append(item)
            elif isinstance(value, (list, tuple)):
                waiting.extend(value)
        return True

    @property
    def entity(self) -> str:
        return "SafeObjectUtility"

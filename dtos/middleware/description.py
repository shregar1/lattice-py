from collections.abc import Sequence
from typing import Annotated

from pydantic import ConfigDict, StringConstraints

from constants.lookup.user_type import UserType
from dtos.middleware.abstraction import IMiddlewareDTO

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=20, max_length=700)]


# What an agent reads to choose an API and to call it correctly. Who can use the API is added
# from its definition.
class APIDescriptionDTO(IMiddlewareDTO):
    model_config = ConfigDict(extra="forbid", frozen=True)

    does: Text
    use_when: Text
    # Names the API to use instead, if there is one.
    avoid_when: Text
    result: Text
    # What the caller needs first, such as where a URN comes from.
    before: Text | None = None
    # What changes, who is notified and whether it can be undone. None: nothing changes.
    effects: Text | None = None

    def text(self, user_types: Sequence[str]) -> str:
        everyone = {value for name, value in vars(UserType).items() if name.isupper()} <= set(user_types)
        users = "any user" if everyone else ", ".join(name.replace("_", " ").lower() for name in user_types)
        blocks = (
            (None, self.does),
            ("Use it when", self.use_when),
            ("Do not use it when", self.avoid_when),
            ("Who can use it", f"{users}."),
            ("Before calling", self.before),
            ("Result", self.result),
            ("Effects", self.effects or "None. Nothing is changed."),
        )
        return "\n\n".join(f"{name}: {text}" if name else text for name, text in blocks if text)

    @property
    def entity(self) -> str:
        return "APIDescriptionDTO"

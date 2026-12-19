from typing import Any

from factories.abstraction import IFactory
from utilities.email import IEmailUtility, SendGridEmailUtility, SMTPEmailUtility


class EmailFactory(IFactory[IEmailUtility]):
    def registry(self) -> dict[str, type[Any]]:
        return {
            "sendgrid": SendGridEmailUtility,
            "smtp": SMTPEmailUtility,
        }

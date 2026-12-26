import re
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from enum import Enum
from importlib import import_module
from inspect import isclass
from io import BytesIO
from pkgutil import iter_modules
from types import MappingProxyType, UnionType
from typing import (
    Annotated,
    Any,
    Final,
    Literal,
    TypeVar,
    Union,
    get_args,
    get_origin,
)
from uuid import UUID

from fastapi import UploadFile
from pydantic import AliasChoices, AnyUrl, BaseModel, EmailStr, HttpUrl, RootModel, ValidationError
from pydantic.fields import FieldInfo
from pydantic.functional_validators import WrapValidator

from constants import lookup
from constants.abstraction import IConstant
from constants.api.content_type import APIContentType
from utilities.abstraction import IUtility
from utilities.pydantic.abstraction import IField

ModelT = TypeVar("ModelT", bound=BaseModel)


class FakerUtility(IUtility):
    LOCALE: Final[str] = "en_US"
    START: Final[datetime] = datetime(2026, 1, 1, tzinfo=UTC)
    END: Final[datetime] = datetime(2026, 12, 31, tzinfo=UTC)
    MAX_DEPTH: Final[int] = 6
    PEOPLE: Final[str] = r"User|Contact|Individual|Invite|Member"

    # The first page of a list.
    FIELD_NUMBERS: Final[Mapping[str, int]] = MappingProxyType(
        {"offset": 0, "page": 1, "limit": 20, "page_size": 20, "total_pages": 1, "total": 1}
    )

    # Lookup files with too many values to load just to make one of them.
    LARGE_LOOKUPS: Final[frozenset[str]] = frozenset()

    # Constants for fields whose name alone does not say which one to use:
    # {"updated_by_role": UserType}
    FIELD_CONSTANTS: Final[Mapping[str, type[IConstant]]] = MappingProxyType({})
    # The constant behind "status" and "code", by a word in the name of the model:
    # (("Document", DocumentStatus),)
    MODEL_CONSTANTS: Final[tuple[tuple[str, type[IConstant]], ...]] = ()

    def __init__(
        self,
        locale: str = LOCALE,
        seed: str | None = None,
        constants: Mapping[str, type[IConstant]] | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        try:
            from faker import Faker
        except ImportError as exc:
            raise RuntimeError("Install the faker extra to generate sample data") from exc
        self.fake = Faker(locale)
        # Some locales have no words of their own, so words always come from this one.
        self.lorem = Faker("en_US")
        # With a seed, the same model always gets the same values.
        self.seed = seed
        self.field_constants = {**self.FIELD_CONSTANTS, **(constants or {})}
        self.lookup_constants = self._lookup_constants()
        self.names: tuple[tuple[re.Pattern[str], Callable[[], str]], ...] = tuple(
            (re.compile(pattern), function)
            for pattern, function in (
                (r"(^|_)(urn|uuid)$|^order_id$|^payment_id$", self.uuid),
                (r"email(_masked)?$", self.email),
                (r"(phone|whatsapp|contact|mobile)(_country)?_code$", self.dialing_code),
                (r"^phone$|(phone|whatsapp|contact|mobile)_number$", self.phone),
                (r"country_code$", self.country_code),
                (r"(^|_)(url|link|website|endpoint|logo)$|_page_url$", self.url),
                (r"domain$", self.domain_name),
                (r"(_at|_on|last_login)$", self.datetime_text),
                (r"(_date|^date)$", self.date_text),
                (r"first_name$", self.first_name),
                (r"(middle|last)_name$", self.last_name),
                (r"(company|organization|client|legal|bank)_name$", self.company),
                (r"^(current_)?(company|organi[sz]ation)$|^issuer$", self.company),
                (r"file_?name$|^source_file$", self.file_name),
                (r"(^|_)name$|^(author|recipient)$", self.name_text),
                (r"username$", self.user_name),
                (r"password$", self.password),
                (r"token$|_key$|^key$|_hash$", self.token),
                (r"(designation|job_title|headline|role)$", self.job_title),
                (r"^address_line_1$|^address$", self.street_address),
                (r"^address_line_2$", self.address_line),
                (r"^city(_name)?$", self.city),
                (r"^state(_name)?$", self.state),
                (r"^country(_name)?$", self.country),
                (r"(zip|postal|pin)_?code$", self.postcode),
                (r"account_number|external_id|reference_id|_reference$", self.digits),
                (r"timezone$", self.timezone_name),
                (r"color$", self.color),
                (r"content_type$", self.mime_type),
                (r"ip_address$", self.ip),
                (r"version$", self.version),
                (r"^year$", self.year),
                (r"(title|subject|label|slug|category|type)$", self.title),
                (r"(description|summary|body|message|text|notes?|about|bio)$", self.paragraph),
                (r"(feedback|review|remarks|reason|pros|cons|letter|footer)$", self.paragraph),
            )
        )
        self.types: dict[type, Callable[[], Any]] = {
            str: self.word,
            int: self.integer,
            float: self.floating,
            bool: self.boolean,
            Decimal: self.decimal,
            datetime: self.date_time,
            date: self.day,
            time: self.clock,
            timedelta: self.duration,
            UUID: self.uuid_object,
            bytes: self.binary,
            UploadFile: self.upload,
            dict: self.mapping,
            list: self.words,
            EmailStr: self.email,
            HttpUrl: self.url,
            AnyUrl: self.url,
        }

        # Text
        if seed is not None:
            for fake in (self.fake, self.lorem):
                fake.seed_instance(seed)

    def word(self) -> str:
        return self.lorem.word()

    def words(self, count: int = 2) -> list[str]:
        return self.lorem.words(nb=count)

    def sentence(self) -> str:
        return self.lorem.sentence(nb_words=8)

    def paragraph(self) -> str:
        return self.lorem.paragraph(nb_sentences=2)

    def title(self) -> str:
        return self.lorem.sentence(nb_words=3).rstrip(".")

    def token(self) -> str:
        return self.fake.sha256(raw_output=False)

    def digits(self, count: int = 12) -> str:
        return self.fake.numerify(text="#" * count)

    def version(self) -> str:
        return self.fake.numerify(text="%.#.#")

    def color(self) -> str:
        return self.fake.hex_color()

    def binary(self, length: int = 16) -> bytes:
        return self.fake.binary(length=length)

    # Numbers

    def integer(self, minimum: int = 1, maximum: int = 100) -> int:
        return self.fake.random_int(min=minimum, max=maximum)

    def floating(self, minimum: float = 1, maximum: float = 100) -> float:
        return round(self.fake.random.uniform(minimum, maximum), 2)

    def decimal(self, minimum: float = 1, maximum: float = 100) -> Decimal:
        return Decimal(str(self.floating(minimum=minimum, maximum=maximum)))

    def boolean(self) -> bool:
        return self.fake.boolean()

    # Dates

    def date_time(self) -> datetime:
        return self.fake.date_time_between(
            start_date=self.START,
            end_date=self.END,
            tzinfo=UTC,
        )

    def datetime_text(self) -> str:
        return self.date_time().isoformat()

    def day(self) -> date:
        return self.date_time().date()

    def date_text(self) -> str:
        return self.day().isoformat()

    def clock(self) -> time:
        return self.date_time().time()

    def duration(self) -> timedelta:
        return timedelta(minutes=self.integer(minimum=15, maximum=120))

    def year(self) -> str:
        return str(self.integer(minimum=2000, maximum=2026))

    def timezone_name(self) -> str:
        return "UTC"

    # People and contacts

    def name_text(self) -> str:
        return f"{self.first_name()} {self.last_name()}"

    def first_name(self) -> str:
        return self.fake.first_name()

    def last_name(self) -> str:
        return self.fake.last_name()

    def user_name(self) -> str:
        return self.fake.user_name()

    def password(self) -> str:
        return f"Aa1!{self.fake.password(length=16)}"

    def job_title(self) -> str:
        return self.fake.job()

    def email(self) -> str:
        # Reserved for examples, so it never belongs to a real person.
        return self.fake.safe_email()

    def phone(self) -> str:
        # Kept for fiction, so it never reaches a real person.
        return f"+120255501{self.digits(count=2)}"

    def dialing_code(self) -> str:
        return "+1"

    # Places and companies

    def company(self) -> str:
        return self.fake.company()

    def street_address(self) -> str:
        return self.fake.street_address().replace("\n", " ")

    def address_line(self) -> str:
        return f"Floor {self.integer(minimum=1, maximum=20)}"

    def city(self) -> str:
        return self.fake.city()

    def state(self) -> str:
        return self.fake.state()

    def country(self) -> str:
        return "United States"

    def country_code(self) -> str:
        return "US"

    def postcode(self) -> str:
        return self.fake.postcode()

    # Internet and files

    def url(self) -> str:
        return f"https://{self.domain_name()}/{self.fake.slug()}"

    def domain_name(self) -> str:
        return self.fake.safe_domain_name()

    def ip(self) -> str:
        # A range kept for documentation.
        return f"192.0.2.{self.integer(minimum=1, maximum=254)}"

    def file_name(self) -> str:
        return f"{self.word()}.pdf"

    def upload(self) -> UploadFile:
        content = self.binary()
        return UploadFile(
            file=BytesIO(content),
            size=len(content),
            filename=self.file_name(),
        )

    def mime_type(self) -> str:
        return self.constant(constant=APIContentType)

    def uuid(self) -> str:
        return self.fake.uuid4()

    def uuid_object(self) -> UUID:
        return UUID(self.uuid())

    # Collections and constants

    def mapping(self) -> dict[str, Any]:
        return {self.word(): self.word()}

    def choice(self, values: Sequence[Any]) -> Any:
        return self.fake.random_element(elements=tuple(values))

    @staticmethod
    def codes(constant: type) -> tuple[Any, ...]:
        if issubclass(constant, Enum):
            return tuple(item.value for item in constant)
        return tuple(
            value
            for name, value in vars(constant).items()
            if name.isupper() and isinstance(value, (str, int))
        )

    def constant(self, constant: type) -> Any:
        return self.choice(values=self.codes(constant=constant))

    def constant_for(self, field_name: str, model: type | None = None) -> type | None:
        if field_name in self.field_constants:
            return self.field_constants[field_name]
        base = re.sub(r"_(code|label)$", "", field_name)
        for name in (field_name, base):
            found = self._lookup(name=name.replace("_", ""))
            if found is not None:
                return found
        if model is None or field_name not in ("status", "code", "label"):
            return None
        if field_name != "status":
            # CurrencyLKResponseDTO holds one of Currency.
            table = re.search(
                r"([A-Z][A-Za-z]*?)LK", re.sub(r"^(Fetch|List|Create|Update)", "", model.__name__)
            )
            return self._lookup(name=table[1]) if table else None
        return next((value for word, value in self.MODEL_CONSTANTS if word in model.__name__), None)

    def _lookup_constants(self) -> dict[str, type[IConstant]]:
        constants: dict[str, type[IConstant]] = {}
        for module in iter_modules(lookup.__path__):
            if module.name in self.LARGE_LOOKUPS:
                continue
            for name, value in vars(import_module(f"{lookup.__name__}.{module.name}")).items():
                if isclass(value) and value.__module__.startswith(lookup.__name__) and self.codes(value):
                    constants[name] = value
        return constants

    def _lookup(self, name: str) -> type | None:
        return next(
            (value for key, value in self.lookup_constants.items() if key.lower() == name.lower()),
            None,
        )

    # Models

    def populate(self, model: type[ModelT], **values: Any) -> ModelT:
        if self.seed is not None:
            for fake in (self.fake, self.lorem):
                fake.seed_instance(f"{self.seed}:{model.__module__}.{model.__qualname__}")
        return self._populate(model=model, values=values, parents=())

    def _populate(
        self,
        model: type[ModelT],
        values: Mapping[str, Any],
        parents: tuple[type[BaseModel], ...],
    ) -> ModelT:
        chosen: dict[str, Any] = {}
        payload: dict[str, Any] = {}
        optional: set[str] = set()
        for name, field in model.model_fields.items():
            key = self._key(name=name, field=field)
            if name in values:
                payload[key] = values[name]
                continue
            if field.init is False or field.exclude and not field.is_required():
                continue
            if isinstance(field.default, (str, bool)) and field.default != "":
                payload[key] = field.default
                optional.add(key)
                continue
            payload[key] = self._field(
                name=name,
                annotation=field.annotation,
                metadata=tuple(field.metadata),
                model=model,
                parents=(*parents, model),
                chosen=chosen,
            )
            if not field.is_required():
                optional.add(key)
        for start, end in (("start_at", "end_at"), ("starts_at", "ends_at")):
            if isinstance(payload.get(start), datetime) and end in payload and end not in values:
                payload[end] = payload[start] + timedelta(hours=1)
        if issubclass(model, RootModel):
            return model.model_validate(payload["root"])
        try:
            return model.model_validate(payload)
        except ValidationError as exc:
            # A rule between fields can refuse the made-up value of an optional field.
            wrong = {str(error["loc"][0]) for error in exc.errors() if error["loc"]} & optional
            for dropped in (wrong, optional):
                try:
                    return model.model_validate(
                        {key: value for key, value in payload.items() if key not in dropped}
                    )
                except ValidationError:
                    continue
            raise

    @staticmethod
    def _key(name: str, field: FieldInfo) -> str:
        alias = field.validation_alias or field.alias
        if isinstance(alias, AliasChoices):
            alias = alias.choices[0]
        return alias if isinstance(alias, str) else name

    def _field(
        self,
        name: str,
        annotation: Any,
        metadata: tuple[Any, ...],
        model: type[BaseModel],
        parents: tuple[type[BaseModel], ...],
        chosen: dict[str, Any],
    ) -> Any:
        origin, arguments = get_origin(annotation), get_args(annotation)
        if origin is Annotated:
            return self._field(
                name=name,
                annotation=arguments[0],
                metadata=(*metadata, *arguments[1:]),
                model=model,
                parents=parents,
                chosen=chosen,
            )
        if origin is Literal:
            return self.choice(values=arguments)
        if origin in (Union, UnionType):
            kinds = [item for item in arguments if item is not type(None)]
            # A model already being filled in would never end, so take another kind or nothing.
            kinds = [item for item in kinds if not self._repeats(kind=item, parents=parents)]
            if not kinds:
                return None
            kind = next(
                (item for item in kinds if item is str and self._named(name=name, model=model)),
                kinds[0],
            )
            return self._field(
                name=name,
                annotation=kind,
                metadata=metadata,
                model=model,
                parents=parents,
                chosen=chosen,
            )
        limits = self._limits(metadata=metadata)
        if origin in (list, set, frozenset, tuple, Sequence):
            kind = next((item for item in arguments if item is not Ellipsis), str)
            if self._repeats(kind=kind, parents=parents):
                return []
            if origin is tuple and Ellipsis not in arguments and arguments:
                kinds: Sequence[Any] = arguments
            else:
                kinds = [kind] * max(1, int(limits.get("min_length", 1)))
            return [
                self._field(
                    name=re.sub(r"s$", "", name),
                    annotation=item,
                    metadata=(),
                    model=model,
                    parents=parents,
                    chosen={},
                )
                for item in kinds
            ]
        if origin in (dict, Mapping):
            key, value = (
                self._field(
                    name=part_name,
                    annotation=part,
                    metadata=(),
                    model=model,
                    parents=parents,
                    chosen={},
                )
                for part_name, part in (("", arguments[0]), (name, arguments[1]))
            )
            return {key: value}
        if isclass(annotation) and issubclass(annotation, BaseModel):
            return self._populate(model=annotation, values={}, parents=parents)
        if isclass(annotation) and issubclass(annotation, Enum):
            return self.constant(constant=annotation)
        return self._scalar(
            name=name,
            kind=annotation,
            limits=limits,
            model=model,
            chosen=chosen,
        )

    def _repeats(self, kind: Any, parents: tuple[type[BaseModel], ...]) -> bool:
        if not (isclass(kind) and issubclass(kind, BaseModel)):
            return False
        return kind in parents or len(parents) >= self.MAX_DEPTH

    def _named(self, name: str, model: type) -> bool:
        return self.constant_for(field_name=name, model=model) is not None or any(
            pattern.search(name) for pattern, _ in self.names
        )

    # The shared field that a type was declared with, which keeps its own limits.
    @staticmethod
    def shared_field(metadata: tuple[Any, ...]) -> IField | None:
        for item in metadata:
            if isinstance(item, FieldInfo):
                found = FakerUtility.shared_field(metadata=tuple(item.metadata))
            else:
                owner = getattr(getattr(item, "func", None), "__self__", None)
                is_shared = isinstance(item, WrapValidator) and isinstance(owner, IField)
                found = owner if is_shared else None
            if found is not None:
                return found
        return None

    @staticmethod
    def _limits(metadata: tuple[Any, ...]) -> dict[str, Any]:
        limits: dict[str, Any] = {}
        for item in metadata:
            if isinstance(item, FieldInfo):
                limits.update(FakerUtility._limits(metadata=tuple(item.metadata)))
                continue
            shared = FakerUtility.shared_field(metadata=(item,))
            if shared is not None:
                limits.update(shared.rules)
                limits["choices"] = shared.choices
                continue
            for limit in (
                "ge",
                "gt",
                "le",
                "lt",
                "multiple_of",
                "min_length",
                "max_length",
                "pattern",
            ):
                value = getattr(item, limit, None)
                if value is not None:
                    limits[limit] = value
        return limits

    def _scalar(
        self,
        name: str,
        kind: Any,
        limits: dict[str, Any],
        model: type,
        chosen: dict[str, Any],
    ) -> Any:
        if limits.get("choices"):
            return self.choice(values=limits["choices"])
        if kind in (str, Any):
            return self._text(name=name, limits=limits, model=model, chosen=chosen)
        if kind is bool and name.startswith("is_current"):
            # A current role has no end date.
            return False
        if kind in (int, float, Decimal):
            return self._number(name=name, kind=kind, limits=limits)
        function = self.types.get(kind)
        if function is None and isclass(kind):
            function = next(
                (self.types[base] for base in kind.__mro__ if base in self.types),
                None,
            )
        if function is None:
            return self._text(name=name, limits=limits, model=model, chosen=chosen)
        if kind in (date, datetime):
            return self._date(name=name, value=function())
        return function()

    def _text(
        self,
        name: str,
        limits: dict[str, Any],
        model: type,
        chosen: dict[str, Any],
    ) -> str:
        options = re.fullmatch(r"\^?\(?([\w|]+)\)?\$?", str(limits.get("pattern", "")))
        if options:
            return self.choice(values=options[1].split("|"))
        constant = self.constant_for(field_name=name, model=model)
        if constant is not None:
            # "currency_code" and "currency_label" of one model describe the same currency.
            if constant not in chosen:
                chosen[constant] = str(self.constant(constant=constant))
            value = chosen[constant]
            if name.endswith("label"):
                value = value.replace("_", " ").title()
        else:
            function = next(
                (item for pattern, item in self.names if pattern.search(name)),
                self.word,
            )
            if name == "name" and not re.search(self.PEOPLE, model.__name__):
                function = self.title
            value = function()
            if function in (self.date_text, self.datetime_text):
                value = self._date(name=name, value=datetime.fromisoformat(value)).isoformat()
                value = value[:10] if function == self.date_text else value
        minimum, maximum = int(limits.get("min_length", 0)), limits.get("max_length")
        while len(value) < minimum:
            value = f"{value} {self.word()}"
        return value[:maximum]

    @staticmethod
    def _date(name: str, value: Any) -> Any:
        # A start falls in the first half of the year and an end in the second.
        if re.search(r"^(from|start|issued|created)", name):
            return value.replace(month=(value.month + 1) // 2, day=min(value.day, 28))
        if re.search(r"^(to|end|expires|expired)", name):
            return value.replace(month=(value.month + 1) // 2 + 6, day=min(value.day, 28))
        return value

    def _number(self, name: str, kind: type, limits: dict[str, Any]) -> Any:
        if name in self.FIELD_NUMBERS:
            return kind(self.FIELD_NUMBERS[name])
        minimum: float = 1
        maximum: float = 100
        if name.endswith("_id"):
            pass
        elif re.search(r"year$", name):
            minimum, maximum = 2000, 2026
        elif re.search(r"(amount|salary|price|fee|rate|payout|balance)", name):
            minimum, maximum = 1000, 100000
        elif re.search(r"(experience|years)", name):
            minimum, maximum = 1, 15
        elif re.search(r"(expires_in|seconds)$", name):
            minimum, maximum = 60, 3600
        middle = (minimum + maximum) // 2
        if re.search(r"^(min|start|from)_", name):
            maximum = middle
        elif re.search(r"^(max|end|to)_", name):
            minimum = middle
        step = limits.get("multiple_of")
        bump = 1 if kind is int else 0.01
        low = (
            float(limits["ge"]) if "ge" in limits else float(limits["gt"]) + bump if "gt" in limits else None
        )
        high = (
            float(limits["le"]) if "le" in limits else float(limits["lt"]) - bump if "lt" in limits else None
        )
        if low is not None:
            minimum = max(minimum, low)
            maximum = max(maximum, minimum)
        if high is not None:
            maximum = min(maximum, high)
            minimum = min(minimum, maximum)
        if kind is int:
            value: Any = self.integer(minimum=int(minimum), maximum=int(maximum))
        elif kind is float:
            value = self.floating(minimum=minimum, maximum=maximum)
        else:
            value = self.decimal(minimum=minimum, maximum=maximum)
        return value - value % kind(step) if step else value

    @property
    def entity(self) -> str:
        return "FakerUtility"

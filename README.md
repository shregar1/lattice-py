# Lattice (Python)

Layered Python backend built on FastAPI.

Request flow: controller → orchestrator → service → repository → model.

- `abstractions/` holds one base class per layer.
- Each layer's `abstraction.py` defines its interface (`I<Layer>`) on top of that base.
- Only repositories access models.
- Dependencies are injected in `__init__`, by their name in `constants/layer/`:

```python
class CreateOrderOrchestrator(IOrchestrator):
    def __init__(
        self,
        *args: Any,
        create_order_service: CreateOrderService = Depends(ServiceDependency(key=Service.CREATE_ORDER)),
        **kwargs: Any,
    ) -> None:
```

A model with a `__tablename__` gets a SQLAlchemy `__table__` built from its fields. Repositories write queries with it:

```python
class Order(IModel):
    __tablename__ = "order"

    id: int
    urn: UUID
    user_id: int = ForeignKeyField()
    code: str = StringField(max_length=20)
    total: Decimal = MoneyField()
    note: str | None = TextField(default=None)

    @property
    def entity(self) -> str:
        return "Order"


class OrderRepository(IRepository):
    def __init__(
        self,
        *args: Any,
        order: type[Order] = Depends(ModelDependency(key=Model.ORDER)),
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, model=order, order=order, **kwargs)

    async def list_by_user(self, user_id: int) -> list[Order]:
        order = self.order.__table__
        query = select(order).where(order.c.user_id == user_id)
        return await self.run_query(
            query=query,
        )

    @property
    def entity(self) -> str:
        return "OrderRepository"
```

The fields in `models/fields.py` say once what a column holds. Pydantic checks it when the model is made, and the column checks it again when a row is written, also by an update that never makes a model. A refused value is a 400 that names the field. Searches are not checked. SQL written by hand is only checked by the table, which gives a 400 too, so give the migration the same limits: `__table__` has them, and `column.type.kind` is the plain SQLAlchemy type.

To add a class, add its name to `constants/layer/<layer>.py` and the class to `factories/<layer>.py`.

```bash
python3 -m venv .venv
make install
cp .env.example .env
make run
```

| Layer | Base class | Interface |
|---|---|---|
| `agents/` | `AgentLayer` | `IAgent` |
| `configurations/` | `ConfigurationLayer` | `IConfiguration` |
| `constants/` | `ConstantLayer` | `IConstant` |
| `controllers/` | `ControllerLayer` | `IController` |
| `decorators/` | `DecoratorLayer` | `IDecorator` |
| `dependencies/` | `DependencyLayer` | `IDependency` |
| `dtos/` | `DTOLayer` | `IDTO` |
| `exceptions/` | `ExceptionLayer` | `IException` |
| `factories/` | `FactoryLayer` | `IFactory` |
| `middlewares/` | `MiddlewareLayer` | `IMiddleware` |
| `models/` | `ModelLayer` | `IModel` |
| `orchestrator/` | `OrchestratorLayer` | `IOrchestrator` |
| `repositories/` | `RepositoryLayer` | `IRepository` |
| `services/` | `ServiceLayer` | `IService` |
| `tests/` | `TestLayer` | `ITest` |
| `utilities/` | `UtilityLayer` | `IUtility` |

## MCP server

`mcp_server/` gives one agent's tools to AI apps over MCP. Every API definition that lists the agent's
kind of access and one of its areas becomes a tool.

1. Add the agent to `constants/layer/agent.py`.
2. Run `python -m scripts.agent_key` twice: once for the agent and once for the MCP server.
3. Put the hashes, the access and the areas in `configs/auth/agent/config.json`:

```json
{
  "mcp_key_hash": "<hash>",
  "agents": {
    "NAME": {
      "key_hash": "<hash>",
      "access": {"read": true, "write": false, "delete": false},
      "tags": ["DOCUMENT"]
    }
  }
}
```

4. Extend `Backend` in `mcp_server/backend.py` with a `sign_in` that calls your login API, then serve
   `MCPServer(setting, backend).build()`. The server stops if an agent would get more than 50 tools.

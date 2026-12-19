# Lattice (Python)

Layered Python backend built on FastAPI.

Request flow: controller → orchestrator → service → repository → model.

- `abstractions/` holds one base class per layer.
- Each layer's `abstraction.py` defines its interface (`I<Layer>`) on top of that base.
- Only repositories access models.
- Dependencies are injected in `__init__`.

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
| `enums/` | `EnumLayer` | `IEnum` |
| `exceptions/` | `ExceptionLayer` | `IException` |
| `factories/` | `FactoryLayer` | `IFactory` |
| `middlewares/` | `MiddlewareLayer` | `IMiddleware` |
| `models/` | `ModelLayer` | `IModel` |
| `orchestrator/` | `OrchestratorLayer` | `IOrchestrator` |
| `repositories/` | `RepositoryLayer` | `IRepository` |
| `services/` | `ServiceLayer` | `IService` |
| `utilities/` | `UtilityLayer` | `IUtility` |

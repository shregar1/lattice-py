"""Load only the requested schema, including during API declaration imports.

Import DTOFactory from factories.dto. Resolve registered implementations through the corresponding dependency.

Class:
    DTOFactory: Load only the requested schema, including during API declaration imports.

Method:
    None.

Var:
    None.

Example:
    >>> from factories.dto import DTOFactory
    >>> from inspect import signature
    >>> 'key' in signature(DTOFactory.get_class).parameters
    True
"""

from importlib import import_module
from typing import Any, ClassVar

from abstractions.dto import DTOLayer
from factories.abstraction import IFactory


class DTOFactory(IFactory[DTOLayer]):
    """Load only the requested schema, including during API declaration imports.

    Attributes:
        modules (ClassVar[dict[str, str]]): Modules.

    Methods:
        get_class(key) (type[Any]): Look up the implementation type registered for the supplied key.
        registry() (dict[str, type[Any]]): Map supported keys to DTO implementations.

    Example:
        >>> from factories.dto import DTOFactory
        >>> from inspect import signature
        >>> 'key' in signature(DTOFactory.get_class).parameters
        True
    """

    modules: ClassVar[dict[str, str]] = {
        "ClassDocstringDTO": "dtos.docstrings",
        "FileDocstringDTO": "dtos.docstrings",
        "MethodDocstringDTO": "dtos.docstrings",
        "ModuleDocstringDTO": "dtos.docstrings",
        "APIDTO": "dtos.middleware.api",
        "APIDefinitionDTO": "dtos.middleware.api_definition",
        "APIDescriptionDTO": "dtos.middleware.description",
        "APIPathDTO": "dtos.middleware.path",
        "ASGIVersionDTO": "dtos.simulation.scope",
        "AccessDTO": "dtos.middleware.access",
        "AgentAccessDTO": "dtos.middleware.agent",
        "AgentConfigurationDTO": "dtos.configuration.auth.agent",
        "AgentCredentialDTO": "dtos.configuration.auth.agent",
        "CaseDTO": "dtos.simulation.case",
        "CaseResultDTO": "dtos.simulation.case",
        "Envelope": "dtos.response.envelope",
        "FeatureStatusDTO": "dtos.utility.feature",
        "GenerateTextServiceInputDTO": "dtos.service.llm.input.generate",
        "GenerateTextServiceOutputDTO": "dtos.service.llm.output.generate",
        "MCPDTO": "dtos.mcp.tool",
        "MCPGrantDTO": "dtos.mcp.grant",
        "MCPSettingDTO": "dtos.mcp.setting",
        "MetadataRequestDTO": "dtos.request.document.metadata",
        "ModelDTO": "dtos.service.llm.model",
        "PayloadSizeDTO": "dtos.middleware.payload.size",
        "PostRequestContext": "dtos.middleware.request_context.post",
        "PreRequestContext": "dtos.middleware.request_context.pre",
        "RateLimitDTO": "dtos.middleware.rate_limit.limit",
        "RateLimitRuleDTO": "dtos.middleware.rate_limit.rule",
        "ReceiveDisconnectDTO": "dtos.simulation.receive",
        "ReceiveRequestDTO": "dtos.simulation.receive",
        "ScopeDTO": "dtos.simulation.scope",
        "SendBodyDTO": "dtos.simulation.send",
        "SendStartDTO": "dtos.simulation.send",
        "StartupReportDTO": "dtos.utility.feature",
        "UploadDocumentRequestDTO": "dtos.request.document.upload",
        "UploadDocumentResponseDTO": "dtos.response.document.upload",
        "WhitelistConditionDTO": "dtos.middleware.whitelist.condition",
        "WhitelistRuleDTO": "dtos.middleware.whitelist.rule",
    }

    def get_class(self, key: str) -> type[Any]:
        """Look up the implementation type registered for the supplied key.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            type[Any]: Registered implementation type.

        Raises:
            ValueError: Unknown DTO key.
        """
        module = self.modules.get(key)
        if module is None:
            raise ValueError(f"Unknown DTO {key}")
        return getattr(import_module(module), key)

    def registry(self) -> dict[str, type[Any]]:
        """Map supported keys to DTO implementations.

        Args:
            None.

        Returns:
            dict[str, type[Any]]: Implementation types indexed by provider key.

        Raises:
            None.
        """
        return {key: self.get_class(key) for key in self.modules}

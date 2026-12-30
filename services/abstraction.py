from abstractions.service import RequestServiceLayer, ServiceLayer


class IService(ServiceLayer):
    """Common interface for services."""


class IRequestService(RequestServiceLayer, IService):
    pass

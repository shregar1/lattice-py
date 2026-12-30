from middlewares.abstraction import IMiddleware


class IRequestMiddleware(IMiddleware):
    """Shared interface for middlewares/request."""

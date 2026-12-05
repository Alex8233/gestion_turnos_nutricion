class BusinessError(Exception):
    pass


class NotFoundError(BusinessError):
    pass


class ConflictError(BusinessError):
    pass


class ValidationError(BusinessError):
    pass


class AuthenticationError(BusinessError):
    pass


class PermissionDeniedError(BusinessError):
    pass
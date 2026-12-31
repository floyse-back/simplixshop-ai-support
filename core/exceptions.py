from shared.app_errors import ApplicationError


class CoreError(ApplicationError):
    pass


class UserNotFoundError(CoreError):
    pass


class InvalidUserContextError(CoreError):
    pass


class InvalidAIResponseError(CoreError):
    pass


class InvalidMessageDebounceIntervalError(CoreError):
    pass

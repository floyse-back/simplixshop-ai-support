from shared.app_errors import ApplicationError


class PresentationError(ApplicationError):
    pass


class MessageBufferError(PresentationError):
    pass


class ManagerHandoffError(PresentationError):
    pass


class DatabaseSessionError(PresentationError):
    pass

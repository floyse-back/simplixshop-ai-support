from shared.app_errors import ApplicationError


class InfrastructureError(ApplicationError):
    pass


class AIProviderError(InfrastructureError):
    pass


class DataStoreError(InfrastructureError):
    pass

class ApplicationError(Exception):
    """Base class for expected application failures handled by the bot."""


class ConfigurationError(ApplicationError):
    pass

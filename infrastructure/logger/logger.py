import logging

from shared.interfaces.logger import ILogger


class InfrastructureLogger(ILogger):
    def __init__(self, name: str):
        self._logger = logging.getLogger(name)

    def debug(self, message: str) -> None:
        self._logger.debug(message)

    def info(self, message: str) -> None:
        self._logger.info(message)

    def warning(self, message: str) -> None:
        self._logger.warning(message)

    def error(self, message: str) -> None:
        self._logger.error(message)

    def exception(self, message: str) -> None:
        self._logger.exception(message)


def get_logger(name: str) -> ILogger:
    return InfrastructureLogger(name)
from abc import abstractmethod,ABC

from shared.interfaces.models import UsersContextDTO


class IAIManager(ABC):
    @abstractmethod
    async def create_message(self,prompt,output_model,context:UsersContextDTO):
        pass
from shared.interfaces.repositories.users_repository import IUsersRepository


class UsersRepository(IUsersRepository):
    async def create_user(self,session,user_id:int,username):
        pass

    async def get_user(self,session):
        pass

    async def update_user_context(self):
        pass

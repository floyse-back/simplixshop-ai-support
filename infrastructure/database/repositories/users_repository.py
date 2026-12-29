from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.orm import joinedload

from core.dto.models import UsersDTO, UsersContextDTO
from infrastructure.database.models.users_models import Users, UsersContext
from shared.interfaces.repositories.users_repository import IUsersRepository


class UsersRepository(IUsersRepository):
    async def create_user(self,session,user_model:UsersDTO) -> None:
        user = Users(
            **user_model.model_dump(exclude={'id','context'},exclude_unset=True)
        )
        context = user_model.context

        if isinstance(context,UsersContextDTO):
            user.context = UsersContext(
                **context.model_dump(exclude={'id'},exclude_unset=True)
            )

        session.add(user)
        await session.commit()
        await session.refresh(user)


    async def get_user(self,session,user_id:int,is_context:bool) -> Optional[Users]:
        stmt = select(Users).filter(Users.user_id == user_id)

        if is_context:
            stmt = stmt.options(joinedload(Users.context))

        result = await session.execute(stmt)

        return result.scalars().one_or_none()

    async def update_user_context(self, session, context: UsersContextDTO) -> None:
        if context.id is None:
            raise ValueError("Cannot update user context without its database id")

        stmt = (
            update(UsersContext)
            .where(UsersContext.id == context.id)
            .values(context.model_dump(exclude={"id"}))
        )

        try:
            result = await session.execute(stmt)
            if result.rowcount == 0:
                raise LookupError(f"User context {context.id} was not found")
            await session.commit()
        except Exception:
            await session.rollback()
            raise

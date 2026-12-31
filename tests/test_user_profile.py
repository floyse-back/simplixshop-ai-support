import unittest
from unittest.mock import AsyncMock

from core.use_cases.create_user_use_case import CreateUserUseCase


class UserProfileTests(unittest.IsolatedAsyncioTestCase):
    async def test_existing_user_username_is_updated(self):
        repository = AsyncMock()
        repository.get_user.return_value = object()
        logger = AsyncMock()
        use_case = CreateUserUseCase(repository, logger)
        session = object()

        result = await use_case.execute(
            session=session,
            user_id=123,
            username="customer_name",
        )

        self.assertTrue(result)
        repository.update_username.assert_awaited_once_with(
            session=session,
            user_id=123,
            username="customer_name",
        )
        repository.create_user.assert_not_awaited()

    async def test_new_user_is_created_with_username(self):
        repository = AsyncMock()
        repository.get_user.return_value = None
        logger = AsyncMock()
        use_case = CreateUserUseCase(repository, logger)

        await use_case.execute(
            session=object(),
            user_id=123,
            username="customer_name",
        )

        created_model = repository.create_user.await_args.kwargs["user_model"]
        self.assertEqual(created_model.username, "customer_name")

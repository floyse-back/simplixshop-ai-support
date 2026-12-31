import asyncio
import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from aiogram.types import Chat, Message, User

from infrastructure.database.repositories.redis_repository import RedisRepository
from infrastructure.logger.logger import get_logger
from presentation.middleware.message_debounce import MessageDebounceMiddleware
from presentation.handlers.users_handler import is_customer_message
from core.use_cases.buffer_user_messages_use_case import BufferUserMessagesUseCase
from core.use_cases.is_manager_handoff_active_use_case import (
    IsManagerHandoffActiveUseCase,
)
from tests.test_redis_repository import FakeRedis


class MessageDebounceTests(unittest.IsolatedAsyncioTestCase):
    async def test_messages_are_buffered_without_a_cooldown_and_combined(self):
        redis = FakeRedis()
        repository = RedisRepository(redis)
        middleware = MessageDebounceMiddleware(
            logger=get_logger(__name__),
            buffer_user_messages=BufferUserMessagesUseCase(repository),
            is_manager_handoff_active=IsManagerHandoffActiveUseCase(repository),
            manager_telegram_id=999,
        )
        handled_messages = []
        sleep_started = 0
        both_waiting = asyncio.Event()

        async def fake_sleep(_seconds):
            nonlocal sleep_started
            sleep_started += 1
            if sleep_started == 2:
                both_waiting.set()
            await both_waiting.wait()

        async def handler(_event, data):
            handled_messages.append(data["combined_user_message"])
            return True

        def telegram_message(message_id, text):
            return Message(
                message_id=message_id,
                date=datetime.now(timezone.utc),
                chat=Chat(id=123, type="private"),
                from_user=User(id=123, is_bot=False, first_name="Customer"),
                text=text,
            )

        data = [{}, {}]
        with (
            patch(
                "core.use_cases.buffer_user_messages_use_case.asyncio.sleep",
                side_effect=fake_sleep,
            ),
        ):
            results = await asyncio.gather(
                middleware(handler, telegram_message(1, "first"), data[0]),
                middleware(handler, telegram_message(2, "second"), data[1]),
            )

        self.assertEqual(handled_messages, ["first\nsecond"])
        self.assertEqual(results.count(True), 1)

    async def test_manager_plain_message_also_uses_ai_debounce(self):
        redis = FakeRedis()
        repository = RedisRepository(redis)
        middleware = MessageDebounceMiddleware(
            logger=get_logger(__name__),
            buffer_user_messages=BufferUserMessagesUseCase(repository),
            is_manager_handoff_active=IsManagerHandoffActiveUseCase(repository),
            manager_telegram_id=999,
        )
        handled_messages = []

        async def handler(_event, data):
            handled_messages.append(data["combined_user_message"])
            return True

        message = Message(
            message_id=3,
            date=datetime.now(timezone.utc),
            chat=Chat(id=999, type="private"),
            from_user=User(id=999, is_bot=False, first_name="Manager"),
            text="о",
        )

        with patch(
            "core.use_cases.buffer_user_messages_use_case.asyncio.sleep",
            return_value=None,
        ) as sleep:
            result = await middleware(handler, message, {})

        sleep.assert_awaited_once_with(20)
        self.assertTrue(result)
        self.assertEqual(handled_messages, ["о"])
        with patch(
            "presentation.handlers.users_handler.get_manager_telegram_id",
            return_value=999,
        ):
            self.assertTrue(is_customer_message(message))

    async def test_manager_reply_does_not_enter_customer_ai_route(self):
        manager_message = Message(
            message_id=4,
            date=datetime.now(timezone.utc),
            chat=Chat(id=999, type="private"),
            from_user=User(id=999, is_bot=False, first_name="Manager"),
            text="Відповідь",
            reply_to_message=Message(
                message_id=1,
                date=datetime.now(timezone.utc),
                chat=Chat(id=999, type="private"),
                from_user=User(id=0, is_bot=True, first_name="Bot"),
                text="Ескалація",
            ),
        )
        with patch(
            "presentation.handlers.users_handler.get_manager_telegram_id",
            return_value=999,
        ):
            self.assertFalse(is_customer_message(manager_message))


if __name__ == "__main__":
    unittest.main()

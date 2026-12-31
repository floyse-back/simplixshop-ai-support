import unittest

from infrastructure.database.repositories.redis_repository import (
    CLAIM_MESSAGES_SCRIPT,
    RedisRepository,
    STOP_HANDOFF_SCRIPT,
)


class FakePipeline:
    def __init__(self, redis):
        self.redis = redis
        self.commands = []

    def rpush(self, key, value):
        self.commands.append(("rpush", key, value))
        return self

    def set(self, key, value, **kwargs):
        self.commands.append(("set", key, str(value)))
        return self

    def sadd(self, key, value):
        self.commands.append(("sadd", key, str(value)))
        return self

    def expire(self, key, ttl):
        self.commands.append(("expire", key, ttl))
        return self

    def expire(self, key, ttl):
        self.commands.append(("expire", key, ttl))
        return self

    async def execute(self):
        for operation, key, value in self.commands:
            if operation == "rpush":
                self.redis.lists.setdefault(key, []).append(value)
            elif operation == "set":
                self.redis.values[key] = value
            elif operation == "sadd":
                self.redis.sets.setdefault(key, set()).add(value)


class FakeRedis:
    def __init__(self):
        self.values = {}
        self.lists = {}
        self.sets = {}

    def pipeline(self, transaction=True):
        return FakePipeline(self)

    async def exists(self, key):
        return int(key in self.values)

    async def eval(self, script, number_of_keys, *args):
        if script == CLAIM_MESSAGES_SCRIPT:
            token_key, buffer_key, token = args
            if self.values.get(token_key) != token:
                return None
            messages = self.lists.pop(buffer_key, [])
            self.values.pop(token_key, None)
            return messages

        if script == STOP_HANDOFF_SCRIPT:
            mapping_key, handoff_prefix, messages_prefix, mapping_prefix = args
            user_id = self.values.get(mapping_key)
            if user_id is None:
                return None
            handoff_key = f"{handoff_prefix}{user_id}"
            messages_key = f"{messages_prefix}{user_id}"
            for message_id in self.sets.pop(messages_key, set()):
                self.values.pop(f"{mapping_prefix}{message_id}", None)
            self.values.pop(handoff_key, None)
            self.values.pop(mapping_key, None)
            return user_id

        raise AssertionError("Unexpected Redis script")


class RedisStateTests(unittest.IsolatedAsyncioTestCase):
    async def test_debounce_claims_all_messages_only_for_current_token(self):
        redis = FakeRedis()
        repository = RedisRepository(redis)
        await repository.enqueue_user_message(42, "first", "old-token", 60)
        await repository.enqueue_user_message(42, "second", "current-token", 60)

        self.assertIsNone(await repository.claim_user_messages(42, "old-token"))
        self.assertEqual(
            await repository.claim_user_messages(42, "current-token"),
            ["first", "second"],
        )
        self.assertIsNone(await repository.claim_user_messages(42, "current-token"))

    async def test_stop_clears_handoff_and_all_manager_message_mappings(self):
        redis = FakeRedis()
        repository = RedisRepository(redis)
        await repository.map_manager_message(100, 42, activate_handoff=True)
        await repository.map_manager_message(101, 42)

        self.assertEqual(await repository.stop_handoff(100), 42)
        self.assertNotIn("support:handoff:42", redis.values)
        self.assertNotIn("support:manager-message:100", redis.values)
        self.assertNotIn("support:manager-message:101", redis.values)
        self.assertIsNone(await repository.stop_handoff(100))


if __name__ == "__main__":
    unittest.main()

import unittest

from aiogram.types import ForceReply

from core.dto.models import UserMessageOutput
from presentation.services.telegram_messages import split_telegram_text


class SupportResponseTests(unittest.TestCase):
    def test_response_contains_ordered_segments_and_transfer_flag(self):
        response = UserMessageOutput(
            messages=["Перше повідомлення", "Уточнювальне запитання"],
            summary="Короткий контекст",
            transfer_to_manager=True,
        )

        self.assertEqual(len(response.messages), 2)
        self.assertTrue(response.transfer_to_manager)

    def test_response_rejects_empty_message_segment(self):
        with self.assertRaises(ValueError):
            UserMessageOutput(
                messages=["   "],
                summary="Короткий контекст",
                transfer_to_manager=False,
            )

    def test_telegram_chunks_preserve_text_and_respect_limit(self):
        text = "слово " * 900
        chunks = split_telegram_text(text, limit=120)

        self.assertTrue(all(len(chunk) <= 120 for chunk in chunks))
        self.assertEqual(" ".join(chunks), text.strip())

    def test_force_reply_is_available_for_manager_response_prompt(self):
        reply_markup = ForceReply(
            selective=True,
            input_field_placeholder="Відповідь клієнту",
        )

        self.assertTrue(reply_markup.selective)
        self.assertEqual(
            reply_markup.input_field_placeholder,
            "Відповідь клієнту",
        )


if __name__ == "__main__":
    unittest.main()

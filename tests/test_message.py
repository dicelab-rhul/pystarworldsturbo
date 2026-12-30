import unittest

from pystarworldsturbo.common.message import BccMessage, Message


class MessageTests(unittest.TestCase):
    def test_message_metadata_and_recipient_update(self):
        message = Message({"position": [1, 2]}, "agent", ["one", "two"])
        self.assertEqual(message.get_sender_id(), "agent")
        self.assertEqual(message.get_recipients_ids(), ["one", "two"])
        message.override_recipients(["third"])
        self.assertEqual(message.get_recipients_ids(), ["third"])
        self.assertEqual(message.get_content(), {"position": [1, 2]})

    def test_rejects_invalid_nested_content(self):
        for content in (None, [None], {"payload": [object()]}, {(1, 2): True}):
            with self.subTest(content=content), self.assertRaises(ValueError):
                Message(content, "agent")

    def test_invalid_sender(self):
        for sender in ("", None, 42):
            with self.subTest(sender=sender), self.assertRaises(ValueError):
                Message("hello", sender)

    def test_invalid_recipients(self):
        for recipients in (None, "one", ["one", 2]):
            with self.subTest(recipients=recipients), self.assertRaises(ValueError):
                Message("hello", "agent", recipients)

    def test_bcc_recipients_have_independent_payloads(self):
        payload = {"items": [{"value": 1}], "data": b"hello"}
        first = BccMessage(payload, "agent", "one")
        second = BccMessage(payload, "agent", "two")
        first.get_content()["items"][0]["value"] = 2
        self.assertEqual(first.get_recipients_ids(), ["one"])
        self.assertEqual(second.get_recipients_ids(), ["two"])
        self.assertEqual(payload["items"][0]["value"], 1)
        self.assertEqual(second.get_content(), payload)

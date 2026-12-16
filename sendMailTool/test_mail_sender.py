import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import mail_sender


def sample_config() -> dict[str, object]:
    return {
        "smtp_server": "smtp.example.com",
        "smtp_port": 587,
        "smtp_security": "starttls",
        "username": "sender@example.com",
        "password": "test-password",
        "to_email": "recipient@example.com",
        "subject": "Test",
        "content": "Message body",
        "attachment_path": "",
        "attachment_name": "",
    }


class MailSenderTests(unittest.TestCase):
    def test_default_config_path_is_next_to_frozen_executable(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            executable_path = Path(temporary_directory) / "MailSender.exe"
            with patch.object(mail_sender.sys, "frozen", True, create=True):
                with patch.object(mail_sender.sys, "executable", str(executable_path)):
                    self.assertEqual(
                        mail_sender.default_config_path(),
                        (Path(temporary_directory) / "config.json").resolve(),
                    )

    def test_create_message_includes_configured_attachment_name(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            attachment_path = Path(temporary_directory) / "original.txt"
            attachment_path.write_text("attachment", encoding="utf-8")
            config = sample_config()
            config["attachment_path"] = str(attachment_path)
            config["attachment_name"] = "shown-name.txt"

            message = mail_sender.create_message(config)

            attachments = list(message.iter_attachments())
            self.assertEqual(len(attachments), 1)
            self.assertEqual(attachments[0].get_filename(), "shown-name.txt")
            self.assertEqual(attachments[0].get_content(), "attachment")

    def test_load_config_rejects_unpaired_attachment_fields(self) -> None:
        config = sample_config()
        config["attachment_path"] = "/tmp/file.txt"

        with tempfile.TemporaryDirectory() as temporary_directory:
            config_path = Path(temporary_directory) / "config.json"
            config_path.write_text(json.dumps(config), encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "must both be set or both be empty"):
                mail_sender.load_config(config_path)

    @patch("mail_sender.smtplib.SMTP")
    def test_send_email_uses_starttls_before_authentication(self, smtp_mock: object) -> None:
        config = sample_config()
        message = mail_sender.create_message(config)

        mail_sender.send_email(config, message)

        server = smtp_mock.return_value.__enter__.return_value
        server.starttls.assert_called_once()
        server.login.assert_called_once_with("sender@example.com", "test-password")
        server.send_message.assert_called_once_with(message)


if __name__ == "__main__":
    unittest.main()

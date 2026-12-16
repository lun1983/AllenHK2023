#!/usr/bin/env python3
"""Send an email using SMTP settings from a JSON configuration file."""

import argparse
import json
import mimetypes
import smtplib
import ssl
import sys
from email.message import EmailMessage
from pathlib import Path
from typing import Any


def load_config(config_path: Path) -> dict[str, Any]:
    try:
        with config_path.open(encoding="utf-8") as config_file:
            config = json.load(config_file)
    except FileNotFoundError as error:
        raise ValueError(
            f"Configuration file not found: {config_path}. "
            "Copy config.example.json to config.json and edit it."
        ) from error
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Invalid JSON in {config_path} at line {error.lineno}, "
            f"column {error.colno}: {error.msg}"
        ) from error

    if not isinstance(config, dict):
        raise ValueError("The configuration file must contain a JSON object.")

    required_strings = (
        "smtp_server",
        "smtp_security",
        "username",
        "password",
        "to_email",
        "subject",
        "content",
    )
    for key in required_strings:
        if not isinstance(config.get(key), str) or not config[key].strip():
            raise ValueError(f"Configuration field '{key}' must be a non-empty string.")

    port = config.get("smtp_port")
    if isinstance(port, bool) or not isinstance(port, int) or not 1 <= port <= 65535:
        raise ValueError("Configuration field 'smtp_port' must be an integer from 1 to 65535.")

    security = config["smtp_security"].lower()
    if security not in {"starttls", "ssl", "none"}:
        raise ValueError("Configuration field 'smtp_security' must be starttls, ssl, or none.")

    attachment_path = config.get("attachment_path", "")
    attachment_name = config.get("attachment_name", "")
    if not isinstance(attachment_path, str) or not isinstance(attachment_name, str):
        raise ValueError("'attachment_path' and 'attachment_name' must be strings.")
    if bool(attachment_path.strip()) != bool(attachment_name.strip()):
        raise ValueError("'attachment_path' and 'attachment_name' must both be set or both be empty.")

    config["smtp_security"] = security
    return config


def create_message(config: dict[str, Any]) -> EmailMessage:
    sender = config.get("from_email", config["username"])
    if not isinstance(sender, str) or not sender.strip():
        raise ValueError("Configuration field 'from_email' must be a non-empty string.")

    message = EmailMessage()
    message["From"] = sender
    message["To"] = config["to_email"]
    message["Subject"] = config["subject"]
    message.set_content(config["content"])

    attachment_path = config.get("attachment_path", "").strip()
    if attachment_path:
        path = Path(attachment_path).expanduser()
        if not path.is_file():
            raise ValueError(f"Attachment file does not exist or is not a file: {path}")

        content_type, _ = mimetypes.guess_type(path.name)
        if content_type is None:
            content_type = "application/octet-stream"
        maintype, subtype = content_type.split("/", 1)
        try:
            attachment_data = path.read_bytes()
        except OSError as error:
            raise ValueError(f"Cannot read attachment file '{path}': {error}") from error

        message.add_attachment(
            attachment_data,
            maintype=maintype,
            subtype=subtype,
            filename=config["attachment_name"].strip(),
        )

    return message


def send_email(config: dict[str, Any], message: EmailMessage) -> None:
    server_name = config["smtp_server"]
    port = config["smtp_port"]
    security = config["smtp_security"]
    context = ssl.create_default_context()

    if security == "ssl":
        with smtplib.SMTP_SSL(server_name, port, context=context) as server:
            server.login(config["username"], config["password"])
            server.send_message(message)
    else:
        with smtplib.SMTP(server_name, port) as server:
            if security == "starttls":
                server.starttls(context=context)
                server.ehlo()
            server.login(config["username"], config["password"])
            server.send_message(message)


def default_config_path() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().with_name("config.json")
    return Path(__file__).resolve().with_name("config.json")


def main() -> int:
    parser = argparse.ArgumentParser(description="Send an email using an SMTP JSON configuration.")
    parser.add_argument(
        "-c",
        "--config",
        type=Path,
        default=default_config_path(),
        help="configuration file path (default: config.json beside this program)",
    )
    args = parser.parse_args()

    try:
        config = load_config(args.config)
        message = create_message(config)
        send_email(config, message)
    except (OSError, smtplib.SMTPException, ValueError) as error:
        print(f"Failed to send email: {error}", file=sys.stderr)
        return 1

    print("Email sent successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

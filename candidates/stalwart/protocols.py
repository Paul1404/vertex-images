"""Probe pre-seeded synthetic fixtures in a network-isolated Linux namespace."""
import imaplib
import json
import smtplib
import socket
import ssl
import sys


def imap(context, user, password):
    with imaplib.IMAP4_SSL("127.0.0.1", 1993, ssl_context=context, timeout=8) as client:
        try:
            status, _ = client.login(user, password)
        except imaplib.IMAP4.error as error:
            if "AUTHENTICATIONFAILED" in str(error).upper():
                return False
            raise
        if status != "OK":
            raise RuntimeError("Unexpected IMAP response")
        return True


def smtp(context, user, password):
    with smtplib.SMTP_SSL("127.0.0.1", 1465, context=context, timeout=8) as client:
        if client.ehlo("client.example.invalid")[0] != 250:
            raise RuntimeError("EHLO failed")
        if "PLAIN" not in client.esmtp_features.get("auth", "").split():
            raise RuntimeError("AUTH PLAIN unavailable")
        try:
            code, _ = client.auth("PLAIN", lambda *_: f"\0{user}\0{password}")
        except smtplib.SMTPAuthenticationError as error:
            if error.smtp_code == 535:
                return False
            raise
        if code != 235:
            raise RuntimeError("Unexpected SMTP response")
        return True


def matrix(values):
    for fixture in ("primary", "native", "legacy", "legacy_native_shape"):
        yield "user", values[fixture], True, True
    yield "shaped", values["primary_native_shape"], True, True
    yield "alias", values["legacy"], False, False
    yield "allowed_alias", values["allowed_legacy"], True, True
    yield "mfa", values["mfa_primary"], False, False
    yield "mfa", values["mfa_app"], True, True
    yield "other", values["legacy"], False, False
    yield "user", values["imap_only"], True, False
    for fixture in ("expired", "revoked", "wrong"):
        yield "user", values[fixture], False, False
    yield "user", values["primary"], True, True


def run(values, context):
    for index, (name, password, read, submit) in enumerate(matrix(values), 1):
        if not isinstance(password, str) or not password or not password.isascii() or not password.isprintable():
            raise ValueError("Invalid synthetic fixture")
        for probe, expected in ((imap, read), (smtp, submit)):
            if probe(context, name + "@example.invalid", password) != expected:
                raise RuntimeError(f"Unexpected result for {probe.__name__} case {index}")
    print("All 30 authentication probes passed")


if __name__ == "__main__":
    if sys.platform != "linux" or {name for _, name in socket.if_nameindex()} != {"lo"}:
        sys.exit("Run only inside a loopback-only Linux network namespace")
    try:
        run(json.load(sys.stdin), ssl.create_default_context(cafile=sys.argv[1]))
    except Exception as error:
        sys.exit(f"Protocol regression failed ({type(error).__name__})")

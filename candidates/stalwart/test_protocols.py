import smtplib
import unittest
from collections import defaultdict
from unittest.mock import patch

import protocols


class ProbeTest(unittest.TestCase):
    def test_matrix(self):
        cases = list(protocols.matrix(defaultdict(lambda: "fixture")))
        self.assertEqual(len(cases), 15)
        self.assertIn(("user", "fixture", True, False), cases)

    @patch("protocols.smtplib.SMTP_SSL")
    def test_rejection(self, connect):
        client = connect.return_value.__enter__.return_value
        client.ehlo.return_value = (250, b"")
        client.esmtp_features = {"auth": "PLAIN"}
        client.auth.side_effect = smtplib.SMTPAuthenticationError(535, b"")
        self.assertFalse(protocols.smtp(None, "fixture", "wrong"))
        client.auth.side_effect = smtplib.SMTPAuthenticationError(454, b"")
        with self.assertRaises(smtplib.SMTPAuthenticationError):
            protocols.smtp(None, "fixture", "wrong")
        client.sendmail.assert_not_called()

    @patch("protocols.imaplib.IMAP4_SSL")
    def test_auth_failure_only(self, connect):
        client = connect.return_value.__enter__.return_value
        client.login.side_effect = protocols.imaplib.IMAP4.error("[AUTHENTICATIONFAILED]")
        self.assertFalse(protocols.imap(None, "fixture", "wrong"))
        client.login.side_effect = protocols.imaplib.IMAP4.abort("offline")
        with self.assertRaises(protocols.imaplib.IMAP4.abort):
            protocols.imap(None, "fixture", "wrong")

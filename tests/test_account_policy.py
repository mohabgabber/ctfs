from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class AccountPolicyTests(unittest.TestCase):
    def test_controller_does_not_manage_os_accounts_or_passwords(self) -> None:
        controller = (ROOT / "labctl").read_text(encoding="utf-8")
        forbidden_commands = (
            "addgroup",
            "adduser",
            "chpasswd",
            "delgroup",
            "deluser",
            "gpasswd",
            "groupadd",
            "groupdel",
            "groupmod",
            "newusers",
            "passwd",
            "useradd",
            "userdel",
            "usermod",
        )
        for command in forbidden_commands:
            with self.subTest(command=command):
                self.assertIsNone(
                    re.search(rf"\b{re.escape(command)}\b", controller),
                    f"labctl must not invoke {command}",
                )

    def test_controller_does_not_install_a_sudoers_rule(self) -> None:
        controller = (ROOT / "labctl").read_text(encoding="utf-8")
        self.assertIsNone(
            re.search(
                r"(?m)^\s*(?:cp|install|mv|printf|tee)\b[^\n]*/etc/sudoers",
                controller,
            )
        )

    def test_root_ssh_login_is_explicitly_allowed(self) -> None:
        controller = (ROOT / "labctl").read_text(encoding="utf-8")
        ssh_config = (ROOT / "templates" / "05-limited-ctf.conf").read_text(encoding="utf-8")
        directives = re.findall(r"(?mi)^\s*PermitRootLogin\s+(\S+)", ssh_config)
        password_directives = re.findall(r"(?mi)^\s*PasswordAuthentication\s+(\S+)", ssh_config)
        self.assertEqual(directives, ["yes"])
        self.assertEqual(password_directives, ["yes"])
        self.assertIsNone(re.search(r"(?mi)^\s*Match\s+User\b", ssh_config))
        self.assertIsNone(re.search(r"sshd\s+-T\s*\|", controller))

    def test_portal_uses_the_existing_www_data_identity(self) -> None:
        service = (ROOT / "templates" / "limited-ctf-portal.service.in").read_text(encoding="utf-8")
        self.assertIn("User=www-data", service)
        self.assertIn("Group=www-data", service)
        self.assertNotIn("User=ctfportal", service)
        self.assertNotIn("Group=ctfportal", service)

    def test_verifier_has_no_account_dependent_routes(self) -> None:
        verifier = (ROOT / "instructor" / "verify_routes.py").read_text(encoding="utf-8")
        for legacy_token in ("sshpass", "student@", "SSH_PASSWORD", "FLAG_SSH", "sudo/find"):
            with self.subTest(legacy_token=legacy_token):
                self.assertNotIn(legacy_token, verifier)

    def test_weak_password_artifact_is_absent(self) -> None:
        self.assertFalse((ROOT / "instructor" / "common-passwords.txt").exists())


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3

from __future__ import annotations

import argparse
import io
import json
import os
import ssl
import tempfile
import unittest
import urllib.error
from pathlib import Path
from subprocess import run
from unittest import mock

import open_cloud_request


class MultipartBodyTests(unittest.TestCase):
    def test_text_and_repeated_file_fields_build_valid_multipart_body(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            first = Path(directory, "first.png")
            second = Path(directory, "second.jpg")
            first.write_bytes(b"first-image")
            second.write_bytes(b"second-image")

            with mock.patch.object(open_cloud_request.secrets, "token_hex", return_value="fixed"):
                body, content_type = open_cloud_request.build_multipart_body(
                    [f"files={first}", f"files={second}"],
                    ["name=Example asset", "description=テスト=値"],
                )

        self.assertEqual(
            content_type,
            "multipart/form-data; boundary=roblox-open-cloud-fixed",
        )
        self.assertEqual(body.count(b'name="files"'), 2)
        self.assertIn(b'name="name"\r\n\r\nExample asset', body)
        self.assertIn('name="description"\r\n\r\nテスト=値'.encode(), body)
        self.assertIn(b'filename="first.png"', body)
        self.assertIn(b'filename="second.jpg"', body)
        self.assertIn(b"Content-Type: image/png", body)
        self.assertIn(b"Content-Type: image/jpeg", body)
        self.assertIn(b"first-image", body)
        self.assertIn(b"second-image", body)
        self.assertTrue(body.endswith(b"--roblox-open-cloud-fixed--\r\n"))

    def test_data_file_and_multipart_file_are_mutually_exclusive(self) -> None:
        args = argparse.Namespace(
            data_file="request.json",
            multipart_file=["files=thumbnail.png"],
            multipart_field=[],
            content_type=None,
        )

        with self.assertRaisesRegex(ValueError, "mutually exclusive"):
            open_cloud_request.read_request_body(args)

    def test_data_file_and_multipart_field_are_mutually_exclusive(self) -> None:
        args = argparse.Namespace(
            data_file="request.json",
            multipart_file=[],
            multipart_field=["name=value"],
            content_type=None,
        )

        with self.assertRaisesRegex(ValueError, "mutually exclusive"):
            open_cloud_request.read_request_body(args)

    def test_multipart_content_type_cannot_be_overridden(self) -> None:
        args = argparse.Namespace(
            data_file=None,
            multipart_file=["files=thumbnail.png"],
            multipart_field=[],
            content_type="multipart/form-data; boundary=unsafe",
        )

        with self.assertRaisesRegex(ValueError, "generated automatically"):
            open_cloud_request.read_request_body(args)

    def test_hand_built_multipart_body_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            body_path = Path(directory, "request.multipart")
            body_path.write_bytes(b"unsafe")
            args = argparse.Namespace(
                data_file=str(body_path),
                multipart_file=[],
                multipart_field=[],
                content_type="multipart/form-data; boundary=manual",
            )

            with self.assertRaisesRegex(ValueError, "Use multipart options"):
                open_cloud_request.read_request_body(args)

    def test_raw_body_defaults_to_json(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            body_path = Path(directory, "request.json")
            body_path.write_bytes(b'{"ok":true}')
            args = argparse.Namespace(
                data_file=str(body_path),
                multipart_file=[],
                multipart_field=[],
                content_type=None,
            )

            body, content_type = open_cloud_request.read_request_body(args)

        self.assertEqual(body, b'{"ok":true}')
        self.assertEqual(content_type, "application/json")


def request_args(**overrides: object) -> argparse.Namespace:
    values: dict[str, object] = {
        "method": "POST",
        "url": "https://apis.roblox.com/developer-products/v2/universes/1/developer-products",
        "required_scope": ["developer-product:write"],
        "data_file": None,
        "content_type": None,
        "multipart_file": [],
        "multipart_field": [],
        "apply": False,
        "accept": "application/json",
        "output": None,
        "timeout": 5.0,
        "project_dotenv": False,
    }
    values.update(overrides)
    return argparse.Namespace(**values)


class FakeResponse:
    status = 200

    def __init__(self, body: bytes) -> None:
        self.body = body

    def read(self) -> bytes:
        return self.body

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *exc: object) -> None:
        return None


class WorkingDirectoryTestCase(unittest.TestCase):
    """Run each test in an empty directory with the key variable unset."""

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        previous = Path.cwd()
        os.chdir(self.directory)
        self.addCleanup(os.chdir, previous)
        environment = mock.patch.dict(os.environ)
        environment.start()
        self.addCleanup(environment.stop)
        os.environ.pop(open_cloud_request.API_KEY_ENV, None)


class CredentialCheckTests(WorkingDirectoryTestCase):
    def test_check_reports_presence_without_printing_the_key(self) -> None:
        os.environ[open_cloud_request.API_KEY_ENV] = "env-key"
        status, result = self.check_credential()

        self.assertEqual(status, 0)
        self.assertTrue(result["configured"])
        self.assertIsNone(result["credentials_url"])
        self.assertEqual(result["environment_variable"], open_cloud_request.API_KEY_ENV)
        self.assertNotIn("env-key", json.dumps(result))

    def test_check_ignores_dotenv_with_missing_or_empty_environment(self) -> None:
        Path(".env").write_text("ROBLOX_OPEN_CLOUD_API_KEY=file-key\n", encoding="utf-8")
        for value in (None, ""):
            with self.subTest(value=value):
                if value is None:
                    os.environ.pop(open_cloud_request.API_KEY_ENV, None)
                else:
                    os.environ[open_cloud_request.API_KEY_ENV] = value
                status, result = self.check_credential()
                self.assertEqual(status, 2)
                self.assertFalse(result["configured"])
                self.assertEqual(result["environment_variable"], open_cloud_request.API_KEY_ENV)

    def check_credential(self, *, project_dotenv: bool = False) -> tuple[int, dict[str, object]]:
        stdout = io.StringIO()
        with mock.patch.object(open_cloud_request.sys, "stdout", stdout):
            argv = ["--project-dotenv", "check"] if project_dotenv else ["check"]
            status = open_cloud_request.check_command(open_cloud_request.build_parser().parse_args(argv))
        return status, json.loads(stdout.getvalue())

    def test_project_dotenv_uses_main_checkout_from_linked_worktree(self) -> None:
        def git(*args: str) -> None:
            run(["git", *args], check=True, capture_output=True)

        git("init", "-q", "-b", "main", "project")
        git("-C", "project", "-c", "user.name=Test", "-c", "user.email=test@example.test",
            "commit", "-q", "--allow-empty", "-m", "Initial")
        linked = self.directory / "linked worktree"
        git("-C", "project", "worktree", "add", "-q", "-b", "linked", str(linked))
        main = self.directory / "project"
        main_dotenv = main / ".env"
        main_dotenv.write_text(f"{open_cloud_request.API_KEY_ENV}=main-key\n", encoding="utf-8")
        (linked / ".env").write_text(f"{open_cloud_request.API_KEY_ENV}=linked-key\n", encoding="utf-8")

        for cwd in (main, linked):
            with self.subTest(cwd=cwd.name):
                os.chdir(cwd)
                status, result = self.check_credential(project_dotenv=True)
                self.assertEqual(status, 0)
                self.assertTrue(result["configured"])
                self.assertNotIn("main-key", json.dumps(result))

        args = request_args(method="GET", project_dotenv=True, output=str(self.directory / "response.json"))
        for env_key, expected in (("", "main-key"), ("env-key", "env-key")):
            with self.subTest(from_environment=bool(env_key)), mock.patch.object(
                open_cloud_request, "open_request", return_value=FakeResponse(b"{}")
            ) as request, mock.patch.object(open_cloud_request.sys, "stderr", io.StringIO()):
                os.environ[open_cloud_request.API_KEY_ENV] = env_key
                self.assertEqual(open_cloud_request.request_command(args), 0)
                self.assertEqual(request.call_args.args[0].get_header("X-api-key"), expected)

        os.environ.pop(open_cloud_request.API_KEY_ENV, None)
        main_dotenv.unlink()
        self.assertEqual(self.check_credential(project_dotenv=True)[0], 2)

    def test_project_dotenv_does_not_read_an_arbitrary_parent_or_other_repository(self) -> None:
        outside = self.directory / "outside"
        outside.mkdir()
        (self.directory / ".env").write_text(f"{open_cloud_request.API_KEY_ENV}=parent-key\n", encoding="utf-8")
        run(["git", "init", "-q", "repo"], check=True, capture_output=True)
        repo = self.directory / "repo"
        (repo / ".env").write_text(f"{open_cloud_request.API_KEY_ENV}=other-key\n", encoding="utf-8")
        os.chdir(outside)
        os.environ["GIT_DIR"] = str(repo / ".git")
        os.environ["GIT_WORK_TREE"] = str(repo)
        self.assertEqual(self.check_credential(project_dotenv=True)[0], 2)

        os.environ.pop("GIT_DIR")
        os.environ.pop("GIT_WORK_TREE")

        run(["git", "init", "-q", str(outside)], check=True, capture_output=True)
        self.assertEqual(self.check_credential(project_dotenv=True)[0], 2)

        run(["git", "init", "-q", "--bare", "bare.git"], cwd=self.directory, check=True, capture_output=True)
        os.chdir(self.directory / "bare.git")
        Path(".env").write_text(f"{open_cloud_request.API_KEY_ENV}=bare-key\n", encoding="utf-8")
        self.assertEqual(self.check_credential(project_dotenv=True)[0], 2)

    def test_missing_or_empty_key_blocks_reads_and_applied_mutations(self) -> None:
        Path(".env").write_text("ROBLOX_OPEN_CLOUD_API_KEY=file-key\n", encoding="utf-8")
        for method in ("GET", "POST"):
            for value in (None, ""):
                stderr = io.StringIO()
                with self.subTest(method=method, value=value), mock.patch.object(
                    open_cloud_request, "open_request"
                ) as open_request, mock.patch.object(open_cloud_request.sys, "stderr", stderr):
                    if value is None:
                        os.environ.pop(open_cloud_request.API_KEY_ENV, None)
                    else:
                        os.environ[open_cloud_request.API_KEY_ENV] = value
                    status = open_cloud_request.request_command(request_args(method=method, apply=method == "POST"))

                    self.assertEqual(status, 2)
                    open_request.assert_not_called()
                    self.assertEqual(json.loads(stderr.getvalue())["error"], "credential_missing")


class ApplyGateTests(WorkingDirectoryTestCase):
    def test_mutation_without_apply_prints_plan_and_sends_nothing(self) -> None:
        stdout = io.StringIO()
        args = request_args(multipart_field=["name=Gem pack", "price=25"])
        with mock.patch.object(open_cloud_request, "open_request") as open_request, mock.patch.object(
            open_cloud_request.sys, "stdout", stdout
        ):
            status = open_cloud_request.request_command(args)

        self.assertEqual(status, 0)
        open_request.assert_not_called()
        plan = json.loads(stdout.getvalue())
        self.assertFalse(plan["applied"])
        self.assertFalse(plan["credential_configured"])
        self.assertEqual(plan["content_type"], "multipart/form-data")
        self.assertEqual(
            plan["multipart_fields"],
            [{"name": "name", "value": "Gem pack"}, {"name": "price", "value": "25"}],
        )

    def test_mutation_with_apply_sends_the_key_in_the_header(self) -> None:
        os.environ[open_cloud_request.API_KEY_ENV] = "env-key"
        output = self.directory / "response.json"
        args = request_args(apply=True, output=str(output))
        with mock.patch.object(
            open_cloud_request, "open_request", return_value=FakeResponse(b"{}")
        ) as open_request, mock.patch.object(open_cloud_request.sys, "stderr", io.StringIO()):
            status = open_cloud_request.request_command(args)

        self.assertEqual(status, 0)
        request = open_request.call_args.args[0]
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.get_header("X-api-key"), "env-key")

    def test_abbreviated_apply_flag_is_rejected(self) -> None:
        parser = open_cloud_request.build_parser()
        base = ["request", "--method", "POST", "--url", "https://apis.roblox.com/x", "--required-scope", "s"]
        for flag in ("--ap", "--app", "--appl"):
            with self.subTest(flag=flag), self.assertRaises(SystemExit), mock.patch.object(
                open_cloud_request.sys, "stderr", io.StringIO()
            ):
                parser.parse_args([*base, flag])

        self.assertTrue(parser.parse_args([*base, "--apply"]).apply)

    def test_get_is_sent_without_apply(self) -> None:
        os.environ[open_cloud_request.API_KEY_ENV] = "env-key"
        output = self.directory / "response.json"
        args = request_args(method="GET", required_scope=["developer-product:read"], output=str(output))
        with mock.patch.object(
            open_cloud_request, "open_request", return_value=FakeResponse(b"[]")
        ) as open_request, mock.patch.object(open_cloud_request.sys, "stderr", io.StringIO()):
            status = open_cloud_request.request_command(args)

        self.assertEqual(status, 0)
        open_request.assert_called_once()
        self.assertEqual(output.read_bytes(), b"[]")

    def test_documented_read_only_post_is_sent_without_apply(self) -> None:
        os.environ[open_cloud_request.API_KEY_ENV] = "env-key"
        body = self.directory / "query.json"
        body.write_text("{}", encoding="utf-8")
        cases = (
            ("https://apis.roblox.com/analytics-query-api/v1/universes/123/metrics", "universe.analytics:read"),
            ("https://apis.roblox.com/analytics-benchmark/v1/universes/123/benchmarks", "universe.analytics:read"),
            ("https://apis.roblox.com/toolbox-service/v2/assets:search", "creator-store-product:read"),
            ("https://catalog.roblox.com/v1/catalog/items/details", "marketplace.item:read"),
        )
        for url, scope in cases:
            with self.subTest(url=url), mock.patch.object(
                open_cloud_request, "open_request", return_value=FakeResponse(b"{}")
            ) as open_request, mock.patch.object(open_cloud_request.sys, "stderr", io.StringIO()):
                status = open_cloud_request.request_command(
                    request_args(
                        url=url,
                        required_scope=[scope],
                        data_file=str(body),
                        content_type="application/json",
                        output=str(self.directory / "response.json"),
                    )
                )

                self.assertEqual(status, 0)
                open_request.assert_called_once()

    def test_post_beside_a_read_only_operation_still_needs_apply(self) -> None:
        os.environ[open_cloud_request.API_KEY_ENV] = "env-key"
        cases = (
            "https://apis.roblox.com/analytics-query-api/v1/universes/123/metrics/extra",
            "https://apis.roblox.com/analytics-query-api/v1/universes/123%2Fx/metrics",
            "https://apis.roblox.com/v1/catalog/items/details",
            "https://catalog.roblox.com/toolbox-service/v2/assets:search",
        )
        for url in cases:
            stdout = io.StringIO()
            with self.subTest(url=url), mock.patch.object(
                open_cloud_request, "open_request"
            ) as open_request, mock.patch.object(open_cloud_request.sys, "stdout", stdout):
                status = open_cloud_request.request_command(request_args(url=url))

                self.assertEqual(status, 0)
                open_request.assert_not_called()
                self.assertFalse(json.loads(stdout.getvalue())["applied"])

    def test_apply_on_a_read_is_rejected_without_sending(self) -> None:
        os.environ[open_cloud_request.API_KEY_ENV] = "env-key"
        cases = (
            request_args(method="GET", required_scope=["developer-product:read"], apply=True),
            request_args(url="https://apis.roblox.com/toolbox-service/v2/assets:search", apply=True),
        )
        for args in cases:
            stderr = io.StringIO()
            with self.subTest(method=args.method), mock.patch.object(
                open_cloud_request, "open_request"
            ) as open_request, mock.patch.object(open_cloud_request.sys, "stderr", stderr):
                status = open_cloud_request.request_command(args)

                self.assertEqual(status, 1)
                open_request.assert_not_called()
                self.assertIn("without --apply", json.loads(stderr.getvalue())["message"])


class HostTests(WorkingDirectoryTestCase):
    def test_key_is_sent_to_a_documented_host_outside_apis(self) -> None:
        os.environ[open_cloud_request.API_KEY_ENV] = "env-key"
        url = "https://badges.roblox.com/v1/universes/1/free-badges-quota"
        args = request_args(method="GET", url=url, output=str(self.directory / "response.json"))
        with mock.patch.object(
            open_cloud_request, "open_request", return_value=FakeResponse(b"5")
        ) as open_request, mock.patch.object(open_cloud_request.sys, "stderr", io.StringIO()):
            self.assertEqual(open_cloud_request.request_command(args), 0)

        request = open_request.call_args.args[0]
        self.assertEqual(request.full_url, url)
        self.assertEqual(request.get_header("X-api-key"), "env-key")

    def test_other_hosts_never_receive_the_key(self) -> None:
        os.environ[open_cloud_request.API_KEY_ENV] = "env-key"
        cases = (
            "https://auth.roblox.com/v1/x",
            "https://roblox.com/v1/x",
            "https://badges.roblox.com.example.com/v1/x",
            "https://evilbadges.roblox.com/v1/x",
            "https://badges.roblox.com@example.com/v1/x",
            "https://badges.roblox.com:8443/v1/x",
            "http://badges.roblox.com/v1/x",
        )
        for url in cases:
            with self.subTest(url=url), mock.patch.object(
                open_cloud_request, "open_request"
            ) as open_request, mock.patch.object(open_cloud_request.sys, "stderr", io.StringIO()):
                self.assertEqual(open_cloud_request.request_command(request_args(method="GET", url=url)), 1)
                open_request.assert_not_called()


class RequestFailureTests(WorkingDirectoryTestCase):
    def test_get_distinguishes_certificate_failure_from_network_and_http_failures(self) -> None:
        os.environ[open_cloud_request.API_KEY_ENV] = "env-key"
        args = request_args(method="GET", required_scope=["developer-product:read"])
        certificate_failure = ssl.SSLCertVerificationError(1, "test certificate validation failure")
        cases = (
            (urllib.error.URLError(certificate_failure), "tls_certificate_verification", None),
            (certificate_failure, "tls_certificate_verification", None),
            (urllib.error.URLError(ConnectionResetError()), None, None),
            (urllib.error.HTTPError(args.url, 403, "Forbidden", {}, io.BytesIO()), "authorization", 403),
        )

        for error, problem, status in cases:
            stderr = io.StringIO()
            with self.subTest(error=type(error).__name__, problem=problem), mock.patch.object(
                open_cloud_request, "open_request", side_effect=error
            ) as request, mock.patch.object(open_cloud_request.sys, "stderr", stderr):
                self.assertEqual(open_cloud_request.request_command(args), 1)

            request.assert_called_once()
            result = json.loads(stderr.getvalue())
            self.assertEqual(result.get("problem"), problem)
            self.assertEqual(result.get("status"), status)
            if problem == "tls_certificate_verification":
                self.assertIn("SSL_CERT_FILE", result["tls_guidance"])
            else:
                self.assertNotIn("tls_guidance", result)


class IntrospectTests(WorkingDirectoryTestCase):
    def test_key_travels_only_in_the_body_and_is_redacted_from_the_response(self) -> None:
        os.environ[open_cloud_request.API_KEY_ENV] = "env-key"
        output = self.directory / "introspect.json"
        args = argparse.Namespace(output=str(output), timeout=5.0, project_dotenv=False)
        response = FakeResponse(b'{"name":"dev","echo":"env-key","scopes":[]}')
        with mock.patch.object(open_cloud_request, "open_request", return_value=response) as open_request, mock.patch.object(
            open_cloud_request.sys, "stderr", io.StringIO()
        ):
            status = open_cloud_request.introspect_command(args)

        self.assertEqual(status, 0)
        request = open_request.call_args.args[0]
        self.assertEqual(request.full_url, "https://apis.roblox.com/api-keys/v1/introspect")
        self.assertIsNone(request.get_header("X-api-key"))
        self.assertEqual(json.loads(request.data), {"apiKey": "env-key"})
        self.assertNotIn(b"env-key", output.read_bytes())

    def test_missing_key_stops_before_sending(self) -> None:
        args = argparse.Namespace(output=None, timeout=5.0, project_dotenv=False)
        with mock.patch.object(open_cloud_request, "open_request") as open_request, mock.patch.object(
            open_cloud_request.sys, "stderr", io.StringIO()
        ):
            status = open_cloud_request.introspect_command(args)

        self.assertEqual(status, 2)
        open_request.assert_not_called()


if __name__ == "__main__":
    unittest.main()

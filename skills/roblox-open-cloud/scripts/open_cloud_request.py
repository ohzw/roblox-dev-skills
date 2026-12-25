#!/usr/bin/env python3
"""Call Roblox Open Cloud without passing the API key on the command line."""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import re
import secrets
import ssl
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API_KEY_ENV = "ROBLOX_OPEN_CLOUD_API_KEY"
CREDENTIALS_URL = "https://create.roblox.com/dashboard/credentials?activeTab=ApiKeysTab"
INTROSPECT_URL = "https://apis.roblox.com/api-keys/v1/introspect"
# Hosts with at least one operation that accepts `roblox-api-key` in the official OpenAPI document.
# The key is sent only to these hosts; add one only after confirming that in the document, never a wildcard.
ALLOWED_HOSTS = frozenset(
    {
        "apis.roblox.com",
        "badges.roblox.com",
        "catalog.roblox.com",
        "friends.roblox.com",
        "gameinternationalization.roblox.com",
        "groups.roblox.com",
        "inventory.roblox.com",
        "itemconfiguration.roblox.com",
        "locale.roblox.com",
        "localizationtables.roblox.com",
        "thumbnails.roblox.com",
        "translationroles.roblox.com",
        "twostepverification.roblox.com",
    }
)
ALLOWED_METHODS = frozenset({"GET", "POST", "PUT", "PATCH", "DELETE"})
MAX_ERROR_BODY_BYTES = 1_048_576
USER_AGENT = "roblox-open-cloud-skill/1"
DOTENV_LINE = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$")
# POST operations that only read: every scope in the official OpenAPI document is `:read` and the documented
# effect is a lookup. They are sent without --apply like GET; extend only after checking both.
READ_ONLY_OPERATIONS = (
    "apis.roblox.com/ads-management/v1/audience-estimates",
    "apis.roblox.com/ads-management/v1/billing-accounts/{id}/ad-credit-conversions:preview",
    "apis.roblox.com/ads-management/v1/campaign-recommendations",
    "apis.roblox.com/ads-management/v1/campaigns:batchGetStatus",
    "apis.roblox.com/ads-management/v1/performance-estimates",
    "apis.roblox.com/analytics-benchmark/v1/universes/{universeId}/benchmarks",
    "apis.roblox.com/analytics-query-api/v1/universes/{universeId}/dimension-values",
    "apis.roblox.com/analytics-query-api/v1/universes/{universeId}/metrics",
    "apis.roblox.com/cloud-authentication/v1/canUseApiKeys",
    "apis.roblox.com/cloud/v2/universes/{universe}/memory-store/hash-maps/{hash-map}/items:batchGet",
    "apis.roblox.com/creator-asset-tooling-api/v1/dependencies",
    "apis.roblox.com/creator-asset-tooling-api/v1/status",
    "apis.roblox.com/creator-settings/v1/notifications/settings",
    "apis.roblox.com/developer-products/v2/universes/{universeId}/developer-products/creator:batchGet",
    "apis.roblox.com/experience-guidelines-api/experience-guidelines/get-age-recommendation",
    "apis.roblox.com/experience-guidelines-service/v2beta1/detailed-guidelines",
    "apis.roblox.com/experience-subscriptions/v1/experiences/{experienceId}/experience-subscriptions/analytics",
    "apis.roblox.com/game-passes/v1/universes/{universeId}/game-passes/creator:batchGet",
    "apis.roblox.com/game-update-notifications/v1/filter",
    "apis.roblox.com/look-api/v1/looks/preview",
    "apis.roblox.com/look-api/v1/looks/purchase-details",
    "apis.roblox.com/material-generation/v2/get-uploaded-material",
    "apis.roblox.com/ownership-transfer/v1/transfers/invalidTargets",
    "apis.roblox.com/packages-api/v1/canPublish",
    "apis.roblox.com/packages-api/v1/packages/assets/versions/metadata/get",
    "apis.roblox.com/packages-api/v1/packages/assets/versions/notes/get",
    "apis.roblox.com/place-annotations-service/v1/get-channel-preference",
    "apis.roblox.com/place-annotations-service/v1/get-place-preference",
    "apis.roblox.com/price-experimentation-api/v2/universes/{universeId}/product-transaction-volumes:batchGet",
    "apis.roblox.com/toolbox-service/v2/assets:search",
    "apis.roblox.com/universe-analytics-insights/v2/universes/{universeId}/insights/metrics-summary",
    "apis.roblox.com/universe-session-metadata-service/v1/universes/{universeId}/play-sessions/query",
    "catalog.roblox.com/v1/catalog/items/details",
    "catalog.roblox.com/v1/topic/get-topics",
    "friends.roblox.com/v1/user/following-exists",
    "itemconfiguration.roblox.com/v1/creations/get-asset-details",
    "localizationtables.roblox.com/v1/localization-table/tables/{tableId}/entries/translation-feedback",
)
READ_ONLY_PATTERN = re.compile(
    "|".join(re.sub(r"\\\{.+?\\\}", "[A-Za-z0-9_-]+", re.escape(operation)) for operation in READ_ONLY_OPERATIONS)
)


class NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: ANN001
        raise urllib.error.HTTPError(req.full_url, code, "Redirect blocked", headers, fp)


def emit_json(payload: dict[str, object], *, stream=None) -> None:  # noqa: ANN001
    stream = stream or sys.stdout
    json.dump(payload, stream, ensure_ascii=False)
    stream.write("\n")


def project_dotenv_key() -> str | None:
    try:
        env = {name: value for name, value in os.environ.items() if name not in {"GIT_DIR", "GIT_COMMON_DIR", "GIT_WORK_TREE"}}
        git = subprocess.run(
            ["git", "worktree", "list", "--porcelain", "-z"],
            check=True, capture_output=True, text=True, encoding="utf-8", env=env,
        )
        main = git.stdout.partition("\0\0")[0].split("\0")
        if not main[0].startswith("worktree ") or "bare" in main[1:]:
            return None
        text = (Path(main[0][len("worktree "):]) / ".env").read_text(encoding="utf-8-sig")
    except (OSError, subprocess.CalledProcessError, ValueError):
        return None

    value = None
    for line in text.splitlines():
        match = DOTENV_LINE.match(line)
        if match is None or match[1] != API_KEY_ENV:
            continue
        value = match[2].strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        else:
            value = re.sub(r"\s+#.*$", "", value).strip()
    return value or None


def credential(project_dotenv: bool) -> str | None:
    value = os.environ.get(API_KEY_ENV)
    if value:
        return value
    return project_dotenv_key() if project_dotenv else None


def check_command(args: argparse.Namespace) -> int:
    configured = credential(args.project_dotenv) is not None
    emit_json(
        {
            "configured": configured,
            "environment_variable": API_KEY_ENV,
            "credentials_url": CREDENTIALS_URL if not configured else None,
        }
    )
    return 0 if configured else 2


def report_missing_credential() -> int:
    emit_json(
        {
            "error": "credential_missing",
            "configured": False,
            "environment_variable": API_KEY_ENV,
            "credentials_url": CREDENTIALS_URL,
        },
        stream=sys.stderr,
    )
    return 2


def validate_url(value: str) -> str:
    parsed = urllib.parse.urlsplit(value)
    if parsed.scheme != "https":
        raise ValueError("Only HTTPS URLs are allowed")
    if parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError(
            f"{parsed.hostname} is not a documented API-key host; allowed: {', '.join(sorted(ALLOWED_HOSTS))}"
        )
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("Credentials in URLs are not allowed")
    if parsed.port not in (None, 443):
        raise ValueError("Only the default HTTPS port is allowed")
    if parsed.fragment:
        raise ValueError("URL fragments are not sent to APIs and are not allowed")
    return urllib.parse.urlunsplit(parsed)


def read_body(path_value: str | None) -> bytes | None:
    if path_value is None:
        return None
    path = Path(path_value)
    if not path.is_file():
        raise ValueError(f"Request body file does not exist: {path}")
    return path.read_bytes()


def parse_multipart_file(value: str) -> tuple[str, Path]:
    field, separator, path_value = value.partition("=")
    if not separator or not field or not path_value:
        raise ValueError("Multipart files must use FIELD=PATH")
    if any(character in field for character in '\r\n"'):
        raise ValueError("Multipart field names cannot contain quotes or line breaks")
    path = Path(path_value)
    if not path.is_file():
        raise ValueError(f"Multipart file does not exist: {path}")
    if any(character in path.name for character in "\r\n"):
        raise ValueError("Multipart filenames cannot contain line breaks")
    return field, path


def parse_multipart_field(value: str) -> tuple[str, str]:
    field, separator, field_value = value.partition("=")
    if not separator or not field:
        raise ValueError("Multipart fields must use FIELD=VALUE")
    if any(character in field for character in '\r\n"'):
        raise ValueError("Multipart field names cannot contain quotes or line breaks")
    return field, field_value


def quote_multipart_value(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def build_multipart_body(files: list[str], fields: list[str]) -> tuple[bytes, str]:
    boundary = f"roblox-open-cloud-{secrets.token_hex(24)}"
    body = bytearray()
    for value in fields:
        field, field_value = parse_multipart_field(value)
        body.extend(f"--{boundary}\r\n".encode("ascii"))
        body.extend(f'Content-Disposition: form-data; name="{quote_multipart_value(field)}"\r\n\r\n'.encode("utf-8"))
        body.extend(field_value.encode("utf-8"))
        body.extend(b"\r\n")
    for value in files:
        field, path = parse_multipart_file(value)
        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        body.extend(f"--{boundary}\r\n".encode("ascii"))
        body.extend(
            (
                'Content-Disposition: form-data; '
                f'name="{quote_multipart_value(field)}"; '
                f'filename="{quote_multipart_value(path.name)}"\r\n'
            ).encode("utf-8")
        )
        body.extend(f"Content-Type: {content_type}\r\n\r\n".encode("ascii"))
        body.extend(path.read_bytes())
        body.extend(b"\r\n")
    body.extend(f"--{boundary}--\r\n".encode("ascii"))
    return bytes(body), f"multipart/form-data; boundary={boundary}"


def read_request_body(args: argparse.Namespace) -> tuple[bytes | None, str | None]:
    if args.data_file is not None and (args.multipart_file or args.multipart_field):
        raise ValueError("--data-file and multipart options are mutually exclusive")
    if args.multipart_file or args.multipart_field:
        if args.content_type is not None:
            raise ValueError("--content-type is generated automatically for multipart requests")
        return build_multipart_body(args.multipart_file, args.multipart_field)
    body = read_body(args.data_file)
    if body is None:
        return None, None
    content_type = args.content_type or "application/json"
    if content_type.partition(";")[0].strip().lower() == "multipart/form-data":
        raise ValueError("Use multipart options instead of a hand-built multipart body")
    return body, content_type


def redact(data: bytes, secret: str) -> bytes:
    secret_bytes = secret.encode("utf-8")
    return data.replace(secret_bytes, b"[REDACTED]") if secret_bytes else data


def write_response(data: bytes, output: str | None) -> None:
    if output is None:
        sys.stdout.buffer.write(data)
        if data and not data.endswith(b"\n"):
            sys.stdout.buffer.write(b"\n")
        return
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(data)


def open_request(request: urllib.request.Request, timeout: float):  # noqa: ANN201
    opener = urllib.request.build_opener(
        NoRedirectHandler(),
        urllib.request.HTTPSHandler(context=ssl.create_default_context()),
    )
    return opener.open(request, timeout=timeout)


def send(
    request: urllib.request.Request,
    key: str,
    *,
    required_scopes: list[str],
    output: str | None,
    timeout: float,
) -> int:
    method = request.get_method()
    url = request.full_url
    try:
        with open_request(request, timeout) as response:
            response_body = redact(response.read(), key)
            write_response(response_body, output)
            emit_json(
                {
                    "ok": True,
                    "status": response.status,
                    "method": method,
                    "url": url,
                    "required_scopes": required_scopes,
                    "output": output,
                },
                stream=sys.stderr,
            )
            return 0
    except urllib.error.HTTPError as error:
        error_body = redact(error.read(MAX_ERROR_BODY_BYTES), key)
        if error_body:
            sys.stderr.buffer.write(error_body)
            if not error_body.endswith(b"\n"):
                sys.stderr.buffer.write(b"\n")
        error_result: dict[str, object] = {
            "ok": False,
            "status": error.code,
            "method": method,
            "url": url,
            "error": "http_error",
            "required_scopes": required_scopes,
        }
        error_result["credential_present"] = True
        if error.code == 401:
            error_result["problem"] = "authentication"
            error_result["credential_guidance"] = {
                "action": "verify the existing key status and expiration; regenerate only if invalid",
                "do_not_claim": "credential missing or environment variable unset",
                "credentials_url": CREDENTIALS_URL,
            }
        if error.code == 403:
            error_result["problem"] = "authorization"
            error_result["permission_guidance"] = {
                "required_scopes": required_scopes,
                "credentials_url": CREDENTIALS_URL,
                "action": "edit permissions or restrictions on the existing configured key",
                "do_not_suggest": [
                    "create a new key",
                    "set or re-enter the environment variable",
                    "restart the agent",
                ],
                "verify": [
                    "selected API system and operations",
                    "target experience or resource restrictions",
                    "accepted IP addresses",
                    "key status and expiration",
                ],
            }
        emit_json(error_result, stream=sys.stderr)
        return 1
    except (OSError, urllib.error.URLError) as error:
        return report_local_error(method, url, error)


def report_local_error(method: str, url: str, error: Exception) -> int:
    reason = error.reason if isinstance(error, urllib.error.URLError) else error
    result: dict[str, object] = {
        "ok": False,
        "method": method.upper(),
        "url": url,
        "error": type(error).__name__,
        "message": str(error),
    }
    if isinstance(reason, ssl.SSLCertVerificationError):
        result["problem"] = "tls_certificate_verification"
        result["tls_guidance"] = (
            "Check the system clock and the certificate chain. If the CA is missing, "
            "configure a trusted CA bundle for this Python runtime with SSL_CERT_FILE. "
            "Do not disable certificate verification."
        )
    emit_json(result, stream=sys.stderr)
    return 1


def dry_run_plan(
    args: argparse.Namespace,
    method: str,
    url: str,
    body: bytes | None,
    content_type: str | None,
    configured: bool,
) -> dict[str, object]:
    return {
        "applied": False,
        "method": method,
        "url": url,
        "required_scopes": args.required_scope,
        "content_type": content_type.partition(";")[0] if content_type else None,
        "body_bytes": len(body) if body is not None else 0,
        "multipart_fields": [
            {"name": field, "value": value} for field, value in map(parse_multipart_field, args.multipart_field)
        ],
        "data_file": args.data_file,
        "multipart_files": [
            {"name": field, "file": str(path)} for field, path in map(parse_multipart_file, args.multipart_file)
        ],
        "credential_configured": configured,
        "next": "Nothing was sent. Show this plan, confirm the mutation, then rerun the same command with --apply.",
    }


def is_read_only(method: str, url: str) -> bool:
    if method == "GET":
        return True
    parsed = urllib.parse.urlsplit(url)
    return method == "POST" and READ_ONLY_PATTERN.fullmatch(f"{parsed.hostname}{parsed.path}") is not None


def request_command(args: argparse.Namespace) -> int:
    try:
        method = args.method.upper()
        if method not in ALLOWED_METHODS:
            raise ValueError(f"Unsupported method: {method}")
        url = validate_url(args.url)
        body, content_type = read_request_body(args)
        if body is not None and method == "GET":
            raise ValueError("GET requests cannot include a body")
        read_only = is_read_only(method, url)
        if read_only and args.apply:
            # --apply only gates mutations; on a read it would stop for approval for nothing.
            raise ValueError(f"{method} {urllib.parse.urlsplit(url).path} only reads; rerun without --apply")
    except (OSError, ValueError) as error:
        return report_local_error(args.method, args.url, error)

    key = credential(args.project_dotenv)
    if not read_only and not args.apply:
        emit_json(dry_run_plan(args, method, url, body, content_type, key is not None))
        return 0
    if key is None:
        return report_missing_credential()

    headers = {
        "Accept": args.accept,
        "User-Agent": USER_AGENT,
        "x-api-key": key,
    }
    if content_type is not None:
        headers["Content-Type"] = content_type
    request = urllib.request.Request(url, data=body, headers=headers, method=method)
    return send(request, key, required_scopes=args.required_scope, output=args.output, timeout=args.timeout)


def introspect_command(args: argparse.Namespace) -> int:
    key = credential(args.project_dotenv)
    if key is None:
        return report_missing_credential()
    request = urllib.request.Request(
        INTROSPECT_URL,
        data=json.dumps({"apiKey": key}).encode("utf-8"),
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": USER_AGENT,
        },
        method="POST",
    )
    return send(request, key, required_scopes=[], output=args.output, timeout=args.timeout)


def build_parser() -> argparse.ArgumentParser:
    # Abbreviations are off so `--apply` must appear literally; callers gate approvals on that exact flag.
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument(
        "--project-dotenv", action="store_true",
        help="If the environment has no key, read only the main Git checkout's .env",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    check_parser = subparsers.add_parser(
        "check", help="Report credential presence without reading it out", allow_abbrev=False
    )
    check_parser.set_defaults(handler=check_command)

    request_parser = subparsers.add_parser(
        "request", help="Send an authenticated Open Cloud request", allow_abbrev=False
    )
    request_parser.add_argument("--method", required=True)
    request_parser.add_argument("--url", required=True)
    request_parser.add_argument(
        "--required-scope",
        action="append",
        required=True,
        help="Exact documented permission scope; repeat for multiple scopes",
    )
    request_parser.add_argument("--data-file")
    request_parser.add_argument("--content-type")
    request_parser.add_argument(
        "--multipart-file",
        action="append",
        default=[],
        metavar="FIELD=PATH",
        help="Binary multipart field; repeat the option for array fields",
    )
    request_parser.add_argument(
        "--multipart-field",
        action="append",
        default=[],
        metavar="FIELD=VALUE",
        help="Text multipart field; repeat for multiple form fields",
    )
    request_parser.add_argument(
        "--apply",
        action="store_true",
        help="Send a mutation; reads (GET and documented read-only operations) are sent without it and reject it",
    )
    request_parser.add_argument("--accept", default="application/json")
    request_parser.add_argument("--output")
    request_parser.add_argument("--timeout", type=float, default=30.0)
    request_parser.set_defaults(handler=request_command)

    introspect_parser = subparsers.add_parser(
        "introspect",
        help="Show the configured key's scopes, targets, and status via the official introspection endpoint",
        allow_abbrev=False,
    )
    introspect_parser.add_argument("--output")
    introspect_parser.add_argument("--timeout", type=float, default=30.0)
    introspect_parser.set_defaults(handler=introspect_command)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.handler(args)


if __name__ == "__main__":
    raise SystemExit(main())

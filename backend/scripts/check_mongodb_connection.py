"""Check MongoDB connectivity without printing credentials or the connection URI."""

from __future__ import annotations

import asyncio
import socket
import ssl
import sys
from pathlib import Path
from urllib.parse import urlsplit

import certifi
import dns.resolver
from pymongo.errors import (
    ConfigurationError,
    OperationFailure,
    ServerSelectionTimeoutError,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.core.config import get_settings  # noqa: E402
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402


def classify_timeout(error: ServerSelectionTimeoutError) -> tuple[str, str]:
    """Return a safe subtype and actionable category for a selection failure."""

    message = str(error).lower()
    if "authentication failed" in message or "bad auth" in message:
        return "AUTHENTICATION_FAILED", "Database-user credentials were rejected."
    if "dns" in message or "resolve" in message or "name or service" in message:
        return "DNS_FAILED", "DNS could not resolve the Atlas cluster."
    if "certificate_verify_failed" in message:
        return (
            "CERTIFICATE_VERIFY_FAILED",
            "Python could not validate the Atlas certificate authority.",
        )
    if "handshake operation timed out" in message:
        return (
            "TLS_HANDSHAKE_TIMEOUT",
            "The TLS handshake timed out. Check outbound firewall and antivirus rules.",
        )
    if "ssl" in message or "tls" in message:
        return (
            "TLS_NEGOTIATION_FAILED",
            "TLS negotiation failed. Check the local clock, firewall, and antivirus.",
        )
    return "ATLAS_UNREACHABLE", (
        "Atlas could not be reached. Check Network Access IP allowlisting, "
        "firewall rules, and cluster availability."
    )


def resolve_probe_host(cluster_host: str) -> tuple[str, int]:
    """Resolve one Atlas SRV target for a direct TLS diagnostic."""

    records = dns.resolver.resolve(f"_mongodb._tcp.{cluster_host}", "SRV")
    first_record = next(iter(records))
    return str(first_record.target).rstrip("."), int(first_record.port)


def probe_tls(
    host: str,
    port: int,
    ca_file: str | None = None,
    tls_version: ssl.TLSVersion | None = None,
) -> str:
    """Return a safe summary of a direct TLS handshake."""

    context = ssl.create_default_context(cafile=ca_file)
    if tls_version is not None:
        context.minimum_version = tls_version
        context.maximum_version = tls_version
    try:
        with socket.create_connection((host, port), timeout=5) as connection:
            with context.wrap_socket(connection, server_hostname=host) as tls_socket:
                return f"CONNECTED ({tls_socket.version()})"
    except ssl.SSLCertVerificationError as error:
        return f"CERTIFICATE_VERIFY_FAILED ({error.verify_message})"
    except ssl.SSLError as error:
        return f"SSL_ERROR ({error.reason or type(error).__name__})"
    except OSError as error:
        return f"NETWORK_ERROR ({type(error).__name__})"


async def check_connection() -> int:
    """Ping the configured MongoDB cluster and print only redacted diagnostics."""

    settings = get_settings()
    parsed_uri = urlsplit(settings.mongodb_uri)
    cluster_host = parsed_uri.hostname or "unparsed-host"
    client = AsyncIOMotorClient(
        settings.mongodb_uri,
        serverSelectionTimeoutMS=5_000,
    )

    print(f"MongoDB host: {cluster_host}")
    print(f"Database name: {settings.mongodb_db_name}")
    print(f"Python TLS: {ssl.OPENSSL_VERSION}")

    try:
        await client.admin.command("ping")
    except OperationFailure:
        print("Result: FAILED")
        print("Cause: Database-user credentials or permissions were rejected.")
        return 1
    except ConfigurationError:
        print("Result: FAILED")
        print("Cause: The Atlas SRV record or MongoDB URI format is invalid.")
        return 1
    except ServerSelectionTimeoutError as error:
        subtype, cause = classify_timeout(error)
        print("Result: FAILED")
        print(f"Subtype: {subtype}")
        print(f"Cause: {cause}")
        try:
            probe_host, probe_port = resolve_probe_host(cluster_host)
        except Exception as probe_error:  # noqa: BLE001
            print(f"TLS probe: DNS_ERROR ({type(probe_error).__name__})")
        else:
            print(f"TLS probe host: {probe_host}:{probe_port}")
            print(f"TLS probe with default CA: {probe_tls(probe_host, probe_port)}")
            print(
                "TLS probe with bundled CA: "
                f"{probe_tls(probe_host, probe_port, certifi.where())}"
            )
            tls_12_result = probe_tls(
                probe_host,
                probe_port,
                certifi.where(),
                ssl.TLSVersion.TLSv1_2,
            )
            print(
                "TLS 1.2 probe with bundled CA: "
                f"{tls_12_result}"
            )
        return 1
    except Exception as error:  # noqa: BLE001
        print("Result: FAILED")
        print(f"Cause: Unexpected driver error type: {type(error).__name__}")
        return 1
    finally:
        client.close()

    print("Result: CONNECTED")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(check_connection()))

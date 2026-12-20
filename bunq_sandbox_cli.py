import argparse
import json
import os
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

ENDPOINTS = {
    "mock": {
        "api": "http://localhost:8080/v1",
        "oauth_token": "http://localhost:8080/v1/token",
    },
    "sandbox": {
        "api": "https://public-api.sandbox.bunq.com/v1",
        "oauth_token": "https://api-oauth.sandbox.bunq.com/v1/token",
    },
}


def get_endpoints(live_sandbox: bool) -> dict:
    return ENDPOINTS["sandbox" if live_sandbox else "mock"]


def call_with_retry(fn, retries: int = 3, base_delay: float = 2.0, max_delay: float = 30.0):
    attempt = 0
    while True:
        try:
            return fn()
        except RuntimeError as exc:
            msg = str(exc)
            retryable = any(code in msg for code in ("HTTP 400", "HTTP 429", "HTTP 500", "HTTP 502", "HTTP 503", "HTTP 504"))
            if attempt >= retries or not retryable:
                raise
            delay = min(max_delay, base_delay * (2 ** attempt))
            print(f"[Retry] Attempt {attempt + 1} failed ({msg}). Retrying in {delay:.1f}s...")
            time.sleep(delay)
            attempt += 1


def sign_request(method: str, path: str, body: bytes, live_sandbox: bool) -> str:
    """Hook for RSA SHA-256 signing required by live bunq endpoints.

    In mock mode this returns a placeholder; for live session-authenticated calls,
    sign (method + path + headers + body) with your installation private key
    and return the base64 signature for X-Bunq-Client-Signature.
    """
    if not live_sandbox:
        return "mock-signature"
    signing_key_path = os.environ.get("BUNQ_PRIVATE_KEY_PATH")
    if not signing_key_path:
        return ""
    # Wire cryptography.hazmat.primitives.asymmetric.padding here when ready.
    return ""


def http_json(method: str, url: str, headers: dict, payload: dict | None = None) -> dict:
    body = b""
    req_headers = {
        "Content-Type": "application/json",
        "Cache-Control": "no-cache",
        "User-Agent": "oeneye-bunq-cli/0.1",
        "X-Bunq-Language": "en_US",
        "X-Bunq-Region": "de_DE",
        "X-Bunq-Client-Request-Id": str(uuid.uuid4()),
        **headers,
    }
    if payload is not None:
        body = json.dumps(payload).encode("utf-8")

    parsed = urllib.parse.urlparse(url)
    sig = sign_request(method, parsed.path, body, url.startswith("https://"))
    if sig:
        req_headers["X-Bunq-Client-Signature"] = sig

    req = urllib.request.Request(url, data=body if payload is not None else None, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {"status": resp.status}
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} from {url}: {err_body}") from exc


def exchange_oauth_token(oauth_url: str, code: str, redirect_uri: str, client_id: str, client_secret: str) -> dict:
    form = urllib.parse.urlencode({
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": redirect_uri,
        "client_id": client_id,
        "client_secret": client_secret,
    }).encode("utf-8")

    req = urllib.request.Request(
        oauth_url,
        data=form,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Token exchange failed ({exc.code}): {err_body}") from exc


def log_invoice(db_path: str, date: str, description: str, net: float, vat: float, gross: float) -> None:
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                description TEXT NOT NULL,
                net REAL NOT NULL,
                vat REAL NOT NULL,
                gross REAL NOT NULL
            )
            """
        )
        conn.execute(
            "INSERT INTO invoices (date, description, net, vat, gross) VALUES (?, ?, ?, ?, ?)",
            (date, description, net, vat, gross),
        )
        conn.commit()
    finally:
        conn.close()


def add_retry_arguments(parser):
    parser.add_argument("--retries", type=int, default=3, help="Max retry attempts")
    parser.add_argument("--backoff", type=float, default=2.0, help="Base backoff delay in seconds")
    parser.add_argument("--max-backoff", type=float, default=30.0, help="Maximum backoff delay in seconds")


def main() -> None:
    parser = argparse.ArgumentParser(description="bunq sandbox CLI")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--mock", action="store_true", help="Use local mock server (default)")
    mode.add_argument("--live-sandbox", action="store_true", help="Use live *.sandbox.bunq.com endpoints")
    parser.add_argument("--db", default="telemetry.db", help="SQLite telemetry DB path")

    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("sandbox-user")

    p_client = sub.add_parser("oauth-client")
    p_client.add_argument("--user-id", required=True)
    p_client.add_argument("--auth-token", default=os.environ.get("BUNQ_SANDBOX_AUTH_TOKEN", ""))
    p_client.add_argument("--name", default="SandboxApp")
    add_retry_arguments(p_client)

    p_cb = sub.add_parser("callback-url")
    p_cb.add_argument("--user-id", required=True)
    p_cb.add_argument("--client-id", required=True)
    p_cb.add_argument("--auth-token", default=os.environ.get("BUNQ_SANDBOX_AUTH_TOKEN", ""))
    p_cb.add_argument("--callback-url", required=True)
    add_retry_arguments(p_cb)

    p_tok = sub.add_parser("token")
    p_tok.add_argument("--code", required=True)
    p_tok.add_argument("--redirect-uri", required=True)
    p_tok.add_argument("--client-id", required=True)
    p_tok.add_argument("--client-secret", default=os.environ.get("BUNQ_CLIENT_SECRET", ""))
    add_retry_arguments(p_tok)

    p_inv = sub.add_parser("log-invoice")
    p_inv.add_argument("--date", required=True)
    p_inv.add_argument("--description", required=True)
    p_inv.add_argument("--net", type=float, required=True)
    p_inv.add_argument("--vat", type=float, required=True)
    p_inv.add_argument("--gross", type=float, required=True)

    sub.add_parser("db-summary", help="Show row count and recent invoices in telemetry.db")

    args = parser.parse_args()
    endpoints = get_endpoints(args.live_sandbox)
    api = endpoints["api"]

    if args.cmd == "sandbox-user":
        out = call_with_retry(
            lambda: http_json("POST", f"{api}/sandbox-user-person", {}),
            retries=args.retries if hasattr(args, "retries") else 3,
            base_delay=args.backoff if hasattr(args, "backoff") else 2.0,
            max_delay=args.max_backoff if hasattr(args, "max_backoff") else 30.0,
        )
        print(json.dumps(out, indent=2))
    elif args.cmd == "oauth-client":
        if not args.auth_token:
            raise SystemExit("Set BUNQ_SANDBOX_AUTH_TOKEN or pass --auth-token")
        out = call_with_retry(
            lambda: http_json(
                "POST",
                f"{api}/user/{args.user_id}/oauth-client",
                {"X-Bunq-Client-Authentication": args.auth_token},
                {"status": "ACTIVE", "display_name": args.name},
            ),
            retries=args.retries,
            base_delay=args.backoff,
            max_delay=args.max_backoff,
        )
        print(json.dumps(out, indent=2))
    elif args.cmd == "callback-url":
        if not args.auth_token:
            raise SystemExit("Set BUNQ_SANDBOX_AUTH_TOKEN or pass --auth-token")
        out = call_with_retry(
            lambda: http_json(
                "POST",
                f"{api}/user/{args.user_id}/oauth-client/{args.client_id}/callback-url",
                {"X-Bunq-Client-Authentication": args.auth_token},
                {"url": args.callback_url},
            ),
            retries=args.retries,
            base_delay=args.backoff,
            max_delay=args.max_backoff,
        )
        print(json.dumps(out, indent=2))
    elif args.cmd == "token":
        if not args.client_secret:
            raise SystemExit("Set BUNQ_CLIENT_SECRET or pass --client-secret")
        out = call_with_retry(
            lambda: exchange_oauth_token(
                endpoints["oauth_token"],
                args.code,
                args.redirect_uri,
                args.client_id,
                args.client_secret,
            ),
            retries=args.retries,
            base_delay=args.backoff,
            max_delay=args.max_backoff,
        )
        print(json.dumps(out, indent=2))
    elif args.cmd == "log-invoice":
        log_invoice(args.db, args.date, args.description, args.net, args.vat, args.gross)
        print(f"Logged invoice to {args.db}")
    elif args.cmd == "db-summary":
        conn = sqlite3.connect(args.db)
        try:
            cur = conn.cursor()
            cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='invoices'")
            if not cur.fetchone():
                print(f"No invoices table found in {args.db}")
                return
            count, total_gross = cur.execute("SELECT COUNT(*), COALESCE(SUM(gross), 0) FROM invoices").fetchone()
            rows = cur.execute(
                "SELECT id, date, description, net, vat, gross FROM invoices ORDER BY id DESC LIMIT 5"
            ).fetchall()
            print(f"Invoices: {count} | Total gross: {total_gross:.2f}")
            for r in rows:
                print(f"  #{r[0]} {r[1]} | {r[2]} | net={r[3]} vat={r[4]} gross={r[5]}")
        finally:
            conn.close()


if __name__ == "__main__":
    main()

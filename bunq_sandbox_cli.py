#!/usr/bin/env python3
# ==============================================================================
# Script Name: bunq_sandbox_cli.py
# Description: CLI utility for interacting with bunq sandbox API and mock server
# ==============================================================================

import argparse
import json
import urllib.request
import urllib.error
import urllib.parse
import uuid
import bunq_db

DEFAULT_API_BASE = "https://public-api.sandbox.bunq.com/v1"
DEFAULT_OAUTH_BASE = "https://api-oauth.sandbox.bunq.com"

MOCK_API_BASE = "http://localhost:8080/v1"
MOCK_OAUTH_BASE = "http://localhost:8080"

def get_bases(args):
    if getattr(args, "mock", False):
        return MOCK_API_BASE, MOCK_OAUTH_BASE
    return DEFAULT_API_BASE, DEFAULT_OAUTH_BASE

def api_request(url, method="GET", headers=None, data=None):
    if headers is None:
        headers = {}
    
    if "X-Bunq-Client-Request-Id" not in headers:
        headers["X-Bunq-Client-Request-Id"] = str(uuid.uuid4())
    
    req_data = None
    if data is not None:
        req_data = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=req_data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as response:
            body = response.read().decode("utf-8")
            return response.status, json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        try:
            err_json = json.loads(body)
        except:
            err_json = {"raw_error": body}
        return e.code, err_json

def cmd_sandbox_user(args):
    api_base, _ = get_bases(args)
    url = f"{api_base}/sandbox-user-person"
    headers = {"X-Bunq-Client-Request-Id": args.request_id or str(uuid.uuid4())}
    print(f"Creating bunq sandbox user person at {url}...")
    status, resp = api_request(url, method="POST", headers=headers)
    print(f"Status: {status}")
    print(json.dumps(resp, indent=2))

def cmd_oauth_client(args):
    api_base, _ = get_bases(args)
    url = f"{api_base}/user/{args.user_id}/oauth-client"
    headers = {
        "Cache-Control": "no-cache",
        "User-Agent": "oeneye-sandbox",
        "X-Bunq-Language": "en_US",
        "X-Bunq-Region": "de_DE",
        "X-Bunq-Client-Authentication": args.auth_token
    }
    payload = {
        "status": args.status,
        "display_name": args.display_name
    }
    print(f"Creating OAuth client for user {args.user_id}...")
    status, resp = api_request(url, method="POST", headers=headers, data=payload)
    print(f"Status: {status}")
    print(json.dumps(resp, indent=2))

def cmd_callback_url(args):
    api_base, _ = get_bases(args)
    url = f"{api_base}/user/{args.user_id}/oauth-client/{args.client_id}/callback-url"
    headers = {
        "Cache-Control": "no-cache",
        "User-Agent": "oeneye-sandbox",
        "X-Bunq-Language": "en_US",
        "X-Bunq-Region": "de_DE",
        "X-Bunq-Client-Authentication": args.auth_token
    }
    payload = {"url": args.callback_url}
    print(f"Adding callback URL for client {args.client_id}...")
    status, resp = api_request(url, method="POST", headers=headers, data=payload)
    print(f"Status: {status}")
    print(json.dumps(resp, indent=2))

def cmd_token(args):
    _, oauth_base = get_bases(args)
    url = f"{oauth_base}/v1/token"
    post_data = urllib.parse.urlencode({
        "grant_type": args.grant_type,
        "code": args.code,
        "redirect_uri": args.redirect_uri,
        "client_id": args.client_id,
        "client_secret": args.client_secret
    }).encode("utf-8")
    
    req = urllib.request.Request(url, data=post_data, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")
    try:
        with urllib.request.urlopen(req) as response:
            body = response.read().decode("utf-8")
            print(f"Status: {response.status}")
            print(json.dumps(json.loads(body), indent=2))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        print(f"HTTP Error Status: {e.code}")
        print(body)

def cmd_log_invoice(args):
    bunq_db.init_db()
    bunq_db.insert_invoice(
        date=args.date,
        isbn=args.isbn,
        description=args.description,
        status=args.status,
        gateway=args.gateway,
        net=args.net,
        vat=args.vat,
        gross=args.gross,
        channel=args.channel,
        entity=args.entity,
        n_cage=args.n_cage
    )
    print(f"Successfully logged invoice item: {args.description} ({args.gross} EUR)")

def main():
    parser = argparse.ArgumentParser(description="bunq Sandbox CLI Manager")
    parser.add_argument("--mock", action="store_true", help="Use local mock sandbox server (http://localhost:8080)")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # sandbox-user
    p_user = subparsers.add_parser("sandbox-user", help="Create sandbox user person")
    p_user.add_argument("--request-id", help="Optional X-Bunq-Client-Request-Id")
    p_user.set_defaults(func=cmd_sandbox_user)

    # oauth-client
    p_client = subparsers.add_parser("oauth-client", help="Create OAuth client")
    p_client.add_argument("--user-id", required=True, help="User ID")
    p_client.add_argument("--auth-token", required=True, help="API key / Auth token")
    p_client.add_argument("--display-name", default="SandboxApp", help="Display name")
    p_client.add_argument("--status", default="ACTIVE", help="Status (ACTIVE/BLOCKED)")
    p_client.set_defaults(func=cmd_oauth_client)

    # callback-url
    p_cb = subparsers.add_parser("callback-url", help="Add OAuth client callback URL")
    p_cb.add_argument("--user-id", required=True, help="User ID")
    p_cb.add_argument("--client-id", required=True, help="Client ID")
    p_cb.add_argument("--auth-token", required=True, help="API key / Auth token")
    p_cb.add_argument("--callback-url", required=True, help="Callback redirect URL")
    p_cb.set_defaults(func=cmd_callback_url)

    # token
    p_tok = subparsers.add_parser("token", help="Exchange authorization code for token")
    p_tok.add_argument("--grant-type", default="authorization_code", help="Grant type")
    p_tok.add_argument("--code", required=True, help="Authorization code")
    p_tok.add_argument("--redirect-uri", required=True, help="Redirect URI")
    p_tok.add_argument("--client-id", required=True, help="Client ID")
    p_tok.add_argument("--client-secret", required=True, help="Client secret")
    p_tok.set_defaults(func=cmd_token)

    # log-invoice
    p_inv = subparsers.add_parser("log-invoice", help="Log invoice into telemetry.db via bunq_db")
    p_inv.add_argument("--date", required=True, help="Invoice date (YYYY-MM-DD)")
    p_inv.add_argument("--isbn", default="", help="ISBN")
    p_inv.add_argument("--description", required=True, help="Item description")
    p_inv.add_argument("--status", default="PAID", help="Runtime status")
    p_inv.add_argument("--gateway", default="bunq", help="Payment gateway")
    p_inv.add_argument("--net", type=float, required=True, help="Net amount EUR")
    p_inv.add_argument("--vat", type=float, required=True, help="VAT amount EUR")
    p_inv.add_argument("--gross", type=float, required=True, help="Total amount EUR")
    p_inv.add_argument("--channel", default="RETAIL", help="Channel")
    p_inv.add_argument("--entity", default="Fieldberry Group", help="Entity")
    p_inv.add_argument("--n-cage", default=None, help="N cage")
    p_inv.set_defaults(func=cmd_log_invoice)

    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()

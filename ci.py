#!/usr/bin/env python3
import argparse
import secrets
import sys

import requests


def check(condition, message):
    if not condition:
        raise SystemExit(f"FAIL: {message}")


def main():
    parser = argparse.ArgumentParser(description="Portal auth/menu smoke test")
    parser.add_argument("--base-url", default="http://localhost:8080")
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")
    session = requests.Session()

    protected = session.get(f"{base_url}/services", allow_redirects=False)
    check(protected.status_code in (302, 303), "/services should redirect")
    check("/login" in protected.headers.get("Location", ""),
          "/services should redirect to login")

    username = f"ci-{secrets.token_hex(4)}@example.com"
    password = "DemoAppMe!987"

    register = session.post(
        f"{base_url}/register",
        data={
            "username": username,
            "password": password,
            "submit_button": "register",
        },
        allow_redirects=True,
    )
    check(register.status_code == 200, "register should complete")

    login = session.post(
        f"{base_url}/login",
        data={
            "username": username,
            "password": password,
            "submit_button": "login",
        },
        allow_redirects=True,
    )
    check(login.status_code == 200, "login should complete")
    check("Log out" in login.text, "menu should show Log out after login")
    check("Services" in login.text, "menu should show protected links")
    check("Log in" not in login.text, "menu should not show Log in after login")

    services = session.get(f"{base_url}/services")
    check(services.status_code == 200, "/services should load after login")
    check("Unauthorized" not in services.text, "/services should not be unauthorized")

    print(f"PASS: auth/menu smoke test passed for {base_url}")


if __name__ == "__main__":
    try:
        main()
    except requests.RequestException as exc:
        sys.exit(f"FAIL: request error: {exc}")

#!/usr/bin/env python3
import argparse
import re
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

    reset_session = requests.Session()
    reset_request = reset_session.post(
        f"{base_url}/reset",
        data={"email": username, "submit_button": "send_reset"},
        allow_redirects=True,
    )
    check(reset_request.status_code == 200, "reset request should complete")
    check("Password reset email is disabled" in reset_request.text,
          "reset should be disabled when SMTP is not configured")
    check(not re.search(r"/reset\?reset_token=[A-Za-z0-9]+", reset_request.text),
          "reset should not expose tokens when SMTP is disabled")

    services = session.get(f"{base_url}/services")
    check(services.status_code == 200, "/services should load after login")
    check("Unauthorized" not in services.text, "/services should not be unauthorized")

    add_app = session.post(
        f"{base_url}/services",
        data={"submit_button": "add_app1"},
        allow_redirects=True,
    )
    check(add_app.status_code == 200, "Add App1 should complete")
    check("/api/demo/app1" in add_app.text, "Services should show local App1 demo URL")

    demo_api = session.get(f"{base_url}/api/demo/app1")
    check(demo_api.status_code == 200, "App1 demo API should load")
    check(demo_api.json().get("service") == "app1", "App1 demo API should return JSON")

    graphs = session.get(f"{base_url}/graphs")
    check(graphs.status_code == 200, "/graphs should load after login")
    check("echarts.init" in graphs.text, "/graphs should render ECharts demo")
    check("Highcharts" not in graphs.text, "/graphs should not load Highcharts")

    for i in range(20):
        home = session.get(f"{base_url}/?use_li=True")
        check(home.status_code == 200, f"home reload {i} should return 200")
        check("Hello," in home.text, f"home reload {i} should stay logged in")
        check("Please <a href=\"/register\">Register</a>" not in home.text,
              f"home reload {i} should not show anonymous prompt")
        check("Log out" in home.text, f"home reload {i} should show Log out")

    fresh = requests.Session()
    fresh_services = fresh.get(f"{base_url}/services", allow_redirects=False)
    check(fresh_services.status_code in (302, 303),
          "fresh /services should redirect after another user logged in")
    check("/login" in fresh_services.headers.get("Location", ""),
          "fresh /services should still redirect to login")

    print(f"PASS: auth/menu smoke test passed for {base_url}")


if __name__ == "__main__":
    try:
        main()
    except requests.RequestException as exc:
        sys.exit(f"FAIL: request error: {exc}")

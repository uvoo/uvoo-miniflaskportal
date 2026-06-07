#!/usr/bin/env python3
import json
import subprocess
import sys


ALLOWED_LICENSES = {
    "Apache Software License",
    "Apache-2.0",
    "BSD License",
    "BSD",
    "BSD-2-Clause",
    "BSD-3-Clause",
    "Historical Permission Notice and Disclaimer (HPND)",
    "ISC License (ISCL)",
    "ISC",
    "MIT License",
    "MIT",
    "Mozilla Public License 2.0 (MPL 2.0)",
    "MPL-2.0",
    "PSF-2.0",
    "Python Software Foundation License",
    "Python Software Foundation",
    "The Unlicense (Unlicense)",
}

REVIEWED_LICENSE_EXCEPTIONS = {
    "dominate": "LGPLv3 transitive UI helper used by bootstrap-flask.",
    "psycopg2-binary": "LGPL/libpq-linked PostgreSQL runtime driver.",
}

BLOCKED_KEYWORDS = (
    "AGPL",
    "LGPL",
    "GPL",
    "Proprietary",
    "UNKNOWN",
)


def main() -> int:
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "piplicenses",
            "--format=json",
            "--with-license-file",
        ],
        check=True,
        text=True,
        capture_output=True,
    )
    packages = json.loads(result.stdout)

    failures = []
    for package in packages:
        name = package.get("Name", "")
        license_name = (package.get("License") or "").strip()

        if name.lower() in {"pip", "setuptools", "wheel", "pip-licenses"}:
            continue

        if any(keyword in license_name for keyword in BLOCKED_KEYWORDS):
            if name.lower() in REVIEWED_LICENSE_EXCEPTIONS:
                continue
            failures.append((name, license_name))
            continue

        license_parts = {
            part.strip()
            for part in license_name.replace(";", ",")
            .replace(" OR ", ",")
            .replace(" AND ", ",")
            .split(",")
            if part.strip()
        }
        if not license_parts or not all(part in ALLOWED_LICENSES for part in license_parts):
            failures.append((name, license_name or "UNKNOWN"))

    if failures:
        print("Dependency license check failed:")
        for name, license_name in sorted(failures):
            print(f"  {name}: {license_name}")
        return 1

    print(f"Dependency license check passed for {len(packages)} installed packages.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

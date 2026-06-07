# License Audit

This project is licensed under Apache-2.0. Runtime dependencies keep their own
licenses.

Run the local helper from the repository root:

```bash
make license-check
```

The helper installs the Python runtime dependencies from `portal/requirements.txt`
into a clean local `.venv-license`, runs `pip-licenses`, and fails when it finds
unknown, GPL, AGPL, proprietary, unreviewed LGPL, or otherwise unapproved license
strings.

The default policy allows common permissive licenses that are typically
compatible with Apache-2.0 distribution, including Apache-2.0, MIT, BSD, ISC,
HPND, MPL-2.0, Python Software Foundation, PSF-2.0, and Unlicense.

Reviewed non-permissive runtime dependencies:

- `dominate`: LGPLv3 transitive UI helper used by `bootstrap-flask`.
- `psycopg2-binary`: LGPL/libpq-linked PostgreSQL runtime driver.

The previous `envtpl` dependency was removed because it is GPLv3 and this app
only needed it for a small config-template rendering step.

Before adding copied third-party files, generated assets, examples, or templates,
record their source and license. Do not add GPL, AGPL, LGPL, proprietary, or
unknown-license code unless the licensing implications have been reviewed.

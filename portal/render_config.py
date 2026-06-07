#!/usr/bin/env python3
import os
from pathlib import Path

from jinja2 import Environment, FileSystemLoader


def main() -> None:
    app_dir = Path(__file__).resolve().parent
    env = Environment(loader=FileSystemLoader(app_dir), autoescape=False)
    template = env.get_template("config.yaml.tpl")
    rendered = template.render(**os.environ)
    (app_dir / "config.yaml").write_text(rendered, encoding="utf-8")


if __name__ == "__main__":
    main()

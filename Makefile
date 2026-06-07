PYTHON ?= python3
VENV ?= .venv
PY := $(VENV)/bin/python
PIP := $(VENV)/bin/pip
LICENSE_VENV ?= .venv-license
LICENSE_PY := $(LICENSE_VENV)/bin/python
LICENSE_PIP := $(LICENSE_VENV)/bin/pip

IMAGE ?= ghcr.io/jeremybusk/uvoo-miniflaskportal
VERSION ?=
DOCKER_CONTEXT ?= portal
DOCKERFILE ?= portal/Dockerfile

.PHONY: help venv install check syntax-check license-check helm-lint docker-build release require-version require-clean

help:
	@printf '%s\n' \
		'Targets:' \
		'  make check                 Run local CI checks' \
		'  make license-check         Audit Python dependency licenses' \
		'  make docker-build          Build the portal Docker image' \
		'  make release VERSION=vX.Y.Z Run checks, tag, and push a release tag'

venv:
	@test -x "$(PY)" || $(PYTHON) -m venv "$(VENV)"
	@$(PIP) install --upgrade pip setuptools wheel

install: venv
	@$(PIP) install -r portal/requirements.txt

check: syntax-check license-check helm-lint docker-build

syntax-check: install
	@$(PY) -m compileall -q ci.py portal/render_config.py portal/portal portal/migrations

license-check:
	@$(PYTHON) -m venv --clear "$(LICENSE_VENV)"
	@$(LICENSE_PIP) install --upgrade pip setuptools wheel
	@$(LICENSE_PIP) install -r portal/requirements.txt pip-licenses
	@$(LICENSE_PY) scripts/license_check.py

helm-lint:
	@helm lint portal/charts/portal

docker-build:
	@docker build -f "$(DOCKERFILE)" -t "$(IMAGE):local" "$(DOCKER_CONTEXT)"

require-version:
	@test -n "$(VERSION)" || { echo 'VERSION is required, for example: make release VERSION=v0.1.0'; exit 1; }
	@printf '%s' "$(VERSION)" | grep -Eq '^v[0-9]+\.[0-9]+\.[0-9]+([-.][0-9A-Za-z.-]+)?$$' || { echo 'VERSION must look like v1.2.3'; exit 1; }

require-clean:
	@git diff --quiet
	@git diff --cached --quiet

release: require-version require-clean check
	@git tag -a "$(VERSION)" -m "Release $(VERSION)"
	@git push origin "$(VERSION)"

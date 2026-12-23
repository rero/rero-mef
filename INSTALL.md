<!--
SPDX-FileCopyrightText: Fondation RERO+
SPDX-License-Identifier: AGPL-3.0-or-later
-->

# Installation

You need to install `uv`, it will handle the virtual environment creation for the project
in order to sandbox the Python environment, as well as manage the dependency installation,
among other things.

Copy `.env.example` to `.env`: it gives the project host ports of its own, so
that several projects run side by side, and the application reads its endpoints
from the same file. Do it before starting the services, which take the standard
ports without it:

```console
$ cp .env.example .env
```

Start all dependent services using docker compose (this will start PostgreSQL,
OpenSearch 2, RabbitMQ and Redis):

```console
$ docker compose up -d
```

For local work, `docker-compose-extra.yml` adds Flower, OpenSearch Dashboards,
Redis Insight and Mailpit:

```console
$ docker compose -f docker-compose.yml -f docker-compose-extra.yml up -d
```

The tests ignore `.env` and expect the services on the standard ports. They
delete the tables and the indices, so give them a stack of their own, next to the
development one:

```console
$ uv run poe test_services_up
$ uv run poe run_tests
$ uv run poe test_services_down
```

Without `.env`, the development stack takes the standard ports and the tests
erase its data. The test stacks of the projects share these ports: run one at a
time.

> **Note**
> Make sure you have [enough virtual memory](https://opensearch.org/docs/latest/opensearch/install/docker/)
> for OpenSearch in Docker:
>
> ```shell
> # Linux
> $ sysctl -w vm.max_map_count=262144
>
> # macOS
> # Docker Desktop: Settings > Resources > Advanced > set vm.max_map_count=262144
> ```

Next, bootstrap the instance (this will install all Python dependencies and
generate the development certificate):

```console
$ uv run poe bootstrap
```

Next, create database tables, search indexes and message queues:

```console
$ uv run poe setup
```

## Running

Start the REST API server and the celery worker:

```console
$ uv run poe server
```

rero-mef only serves the REST API (`/api/...`) and the JSON schemas
(`/schemas/...`). The user interface is the separate
[rero-mef-ui](https://github.com/rero/rero-mef-ui) application. When its
repository is next to this one, or at the path given by the `MEF_UI_PATH`
environment variable, the command starts it too:

- the user interface listens on <https://localhost:5070> and proxies `/api` and
  `/schemas` to the API;
- the API listens on the next port, <https://localhost:5071>.

Without rero-mef-ui, or with `uv run poe server --no_ui`, the API runs alone on
<https://localhost:5070>. Set `FLASK_RUN_PORT` in `.env` to use another port.

The server runs over HTTPS and reads its certificate from `.certs/`, which the
bootstrap generates. The pair is never versioned; regenerate it at any time
with:

```console
$ uv run poe gen-certs
```

It is self-signed, so a browser warns about the unknown issuer. Install
[mkcert](https://github.com/FiloSottile/mkcert) and run `mkcert -install` once
before generating, and the certificate is trusted instead. To start without
TLS altogether, use `uv run poe server --non_secure`.

Start a Python shell:

```console
$ uv run poe console
```

## Upgrading

To upgrade an existing instance, update the mappings of the indices and the
database, then follow the steps of the release notes:

```console
$ uv run invenio rero search index update-mapping
$ uv run invenio alembic upgrade
```

## Testing

Run the test suite via the provided script:

```console
$ uv run poe run_tests
```

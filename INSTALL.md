<!--
SPDX-FileCopyrightText: Fondation RERO+
SPDX-License-Identifier: AGPL-3.0-or-later
-->

# Installation

You need to install `uv`, it will handle the virtual environment creation for the project
in order to sandbox the Python environment, as well as manage the dependency installation,
among other things.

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

The host ports default to the standard ones. To run several projects side
by side, copy `.env.example` to `.env` and set other ports there: the
application reads its endpoints from the same file. The tests ignore it.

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
[rero-mef-ui](https://github.com/rero/rero-mef-ui) application: to run it
against this server, set the `target` of its `proxy.conf.json` to
`https://localhost:5002` (with `"secure": false` for the self-signed
certificate) and start it with `pnpm start`.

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

# SPDX-FileCopyrightText: Fondation RERO+
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Views tests."""

import os
import time

import pytest
from invenio_db import db

from rero_mef.agents import AgentMefRecord
from rero_mef.concepts import ConceptMefRecord
from rero_mef.utils import (
    JsonWriter,
    advisory_lock,
    get_mefs_endpoints,
    number_records_in_file,
    read_json_record,
)


def test_get_mefs_endpoints(app):
    """Test get MEF endpoints."""
    endpoints = get_mefs_endpoints()
    assert endpoints[0]["mef_class"] == AgentMefRecord
    assert endpoints[1]["mef_class"] == ConceptMefRecord


def test_json_writer(tmpdir):
    """Test JsonWriter."""
    temp_file_name = os.path.join(tmpdir, "test.json")
    with JsonWriter(temp_file_name) as temp_file:
        temp_file.write({"pid": "1"})
        temp_file.write({"pid": "2"})
    assert number_records_in_file(temp_file_name, "json") == 2
    for idx, record in enumerate(read_json_record(open(temp_file_name)), 1):
        assert record.get("pid") == str(idx)


def test_advisory_lock(app):
    """A lock is refused while it is held, and free again afterwards."""
    if db.engine.dialect.name != "postgresql":
        pytest.skip("Advisory locks need PostgreSQL")

    with advisory_lock("test") as locked, advisory_lock("test") as again, advisory_lock("other") as other:
        assert (locked, again, other) == (True, False, True)

    # The server frees the lock when it notices the closed connection, shortly after.
    for _ in range(50):
        with advisory_lock("test") as locked:
            if locked:
                break
        time.sleep(0.1)
    assert locked

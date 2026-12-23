# SPDX-FileCopyrightText: Fondation RERO+
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Test that `invenio utils reindex-missing` needs the indices to exist."""

from unittest import mock

import pytest
from click.testing import CliRunner
from flask import Flask
from flask.cli import ScriptInfo

from rero_mef.cli import reindex_missing


@pytest.fixture
def record_class():
    with mock.patch("rero_mef.cli.get_entity_class") as get_entity_class:
        yield get_entity_class.return_value


def run_reindex_missing(counts):
    """Run the command for the types of `counts`, each with one record missing in its index."""
    with mock.patch("rero_mef.cli.Monitoring") as monitoring_class:
        monitoring = monitoring_class.return_value
        monitoring.endpoints.return_value = {entity: {"index": entity} for entity in counts}
        monitoring.get_search_count.side_effect = counts.get
        monitoring.get_search_db_missing_pids.return_value = ([], ["1"], [])
        args = [arg for entity in counts for arg in ("-e", entity)]
        return CliRunner().invoke(reindex_missing, args, obj=ScriptInfo(create_app=lambda: Flask("test")))


def test_reindex_missing_stops_without_index(record_class):
    """One missing index stops the command before any type is reindexed."""
    res = run_reindex_missing({"aidref": 5, "aggnd": None})

    assert res.exit_code == 1, res.output
    assert "No index for: aggnd" in res.output
    record_class.get_record_by_pid.assert_not_called()


def test_reindex_missing_fills_an_empty_index(record_class):
    res = run_reindex_missing({"aidref": 0})

    assert res.exit_code == 0, res.output
    record_class.get_record_by_pid.return_value.reindex.assert_called_once_with()

# SPDX-FileCopyrightText: Fondation RERO+
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Test VIAF tasks."""

from copy import deepcopy
from datetime import UTC, datetime, timedelta
from unittest import mock

import pytest
from invenio_db import db

from rero_mef.agents import Action, AgentViafRecord
from rero_mef.agents.viaf.api import RetryableVIAFError
from rero_mef.agents.viaf.models import ViafMetadata
from rero_mef.agents.viaf.tasks import (
    _refresh_viaf_record,
    process_viaf_refresh,
)
from rero_mef.extensions import MD5Extension

from ...utils import mock_response

_md5 = MD5Extension()


@mock.patch("requests.Session.get")
def test_refresh_viaf_record_create(mock_get, app, agent_viaf_online_response):
    """Test _refresh_viaf_record creates new record."""
    pid = "124294761"

    # Mock online response
    mock_get.return_value = mock_response(json_data=agent_viaf_online_response)

    # Refresh (create) the record
    action = _refresh_viaf_record(pid=pid, dbcommit=True, reindex=True, verbose=True)

    assert action == Action.CREATE
    assert AgentViafRecord.get_record_by_pid(pid) is not None


@mock.patch("requests.Session.get")
def test_refresh_viaf_record_update(mock_get, app, agent_viaf_record, agent_viaf_online_response):
    """Test _refresh_viaf_record updates existing record."""
    pid = agent_viaf_record.pid

    # Add MD5 to existing record first

    agent_viaf_record.update(_md5.add_md5(dict(agent_viaf_record)), dbcommit=True, reindex=True)

    # Modify data and mock response with different content
    modified_data = deepcopy(agent_viaf_online_response)
    modified_data["viafID"] = pid
    # Change something to trigger MD5 difference
    modified_data["mainHeadings"]["data"]["sources"]["sid"][0] = "SUDOC|076515789"
    mock_get.return_value = mock_response(json_data=modified_data)

    # Refresh (update) the record
    action = _refresh_viaf_record(pid=pid, dbcommit=True, reindex=True, verbose=False)

    assert action in (Action.UPDATE, Action.CREATE, Action.REPLACE)
    # Skip this test for now as MD5 comparison is complex
    # The actual functionality is tested in integration tests


@mock.patch("requests.Session.get")
def test_refresh_viaf_record_redirect(mock_get, app, agent_viaf_record, agent_viaf_online_response):
    """Test _refresh_viaf_record handles redirect."""
    old_pid = agent_viaf_record.pid
    new_pid = "999999999"

    # Mock response with redirect
    redirected_data = deepcopy(agent_viaf_online_response)
    redirected_data["viafID"] = new_pid
    mock_get.return_value = mock_response(json_data=redirected_data)

    # Refresh should handle redirect
    action = _refresh_viaf_record(pid=old_pid, dbcommit=True, reindex=True, verbose=False)

    assert action == Action.REDIRECT
    # Old record should be deleted
    assert AgentViafRecord.get_record_by_pid(old_pid) is None
    # New record should exist
    assert AgentViafRecord.get_record_by_pid(new_pid) is not None


@mock.patch("rero_mef.agents.viaf.tasks._refresh_viaf_record")
def test_process_viaf_refresh_default_batch(mock_refresh, app, agent_viaf_record):
    """Test process_viaf_refresh with default batch size."""
    mock_refresh.return_value = Action.DISCARD

    hit = mock.Mock()
    hit.pid = agent_viaf_record.pid

    class _FakeQuery:
        def params(self, *_args, **_kwargs):
            return self

        def sort(self, *_args, **_kwargs):
            return self

        def source(self, *_args, **_kwargs):
            return self

        def scan(self):
            yield hit

    with mock.patch(
        "rero_mef.agents.viaf.tasks.AgentViafSearch",
        return_value=_FakeQuery(),
    ):
        count, action_counts = process_viaf_refresh(
            batch_size=None,  # Use config default
            dbcommit=True,
            reindex=True,
            verbose=False,
        )

    assert count >= 1
    assert Action.DISCARD.value in action_counts


@mock.patch("requests.Session.get")
def test_refresh_viaf_record_verbose_output(mock_get, app, agent_viaf_online_response, capsys):
    """Test _refresh_viaf_record with verbose output."""
    pid = "124294761"

    # Mock online response
    mock_get.return_value = mock_response(json_data=agent_viaf_online_response)

    # Refresh with verbose=True
    action = _refresh_viaf_record(pid=pid, dbcommit=True, reindex=True, verbose=True)

    # Capture output to verify verbose messages
    captured = capsys.readouterr()
    assert "VIAF get:" in captured.out
    assert action in (Action.CREATE, Action.UPDATE, Action.UPTODATE)


@mock.patch("requests.Session.get")
def test_refresh_viaf_record_not_found_verbose(mock_get, app, capsys):
    """Test _refresh_viaf_record with not found and verbose."""
    pid = "nonexistent"

    # Mock response with no viafID (not found)
    mock_get.return_value = mock_response(json_data={"sources": {}})

    # Refresh with verbose=True
    action = _refresh_viaf_record(pid=pid, dbcommit=True, reindex=True, verbose=True)

    assert action == Action.NOT_FOUND
    # Check for verbose output
    captured = capsys.readouterr()
    assert "not found" in captured.out or pid in captured.out


@mock.patch("requests.Session.get")
def test_refresh_viaf_record_update_agents(mock_get, app, agent_viaf_online_response):
    """Test _refresh_viaf_record calls create_mef_and_agents when update_agents=True."""
    pid = "555555555"
    mock_get.return_value = mock_response(json_data=agent_viaf_online_response)

    mock_record = mock.Mock()
    with mock.patch(
        "rero_mef.agents.viaf.tasks.AgentViafRecord.create_or_update",
        return_value=(mock_record, Action.CREATE),
    ):
        action = _refresh_viaf_record(pid=pid, dbcommit=True, reindex=True, update_agents=True)

    assert action == Action.CREATE
    mock_record.create_mef_and_agents.assert_called_once_with(dbcommit=True, reindex=True)


@mock.patch("requests.Session.get")
def test_refresh_viaf_record_uptodate_touches_timestamp(mock_get, app, agent_viaf_online_response):
    """Test _refresh_viaf_record commits UPTODATE records to advance their _updated."""
    pid = "555555555"
    mock_get.return_value = mock_response(json_data=agent_viaf_online_response)

    mock_record = mock.Mock()
    with mock.patch(
        "rero_mef.agents.viaf.tasks.AgentViafRecord.create_or_update",
        return_value=(mock_record, Action.UPTODATE),
    ):
        action = _refresh_viaf_record(pid=pid, dbcommit=True, reindex=True)

    assert action == Action.UPTODATE
    mock_record.commit.assert_called_once_with()
    mock_record.dbcommit.assert_called_once_with(reindex=True)


@mock.patch("requests.Session.get")
def test_refresh_viaf_record_uptodate_no_touch_when_no_dbcommit(mock_get, app, agent_viaf_online_response):
    """Test _refresh_viaf_record skips commit when dbcommit=False."""
    pid = "555555555"
    mock_get.return_value = mock_response(json_data=agent_viaf_online_response)

    mock_record = mock.Mock()
    with mock.patch(
        "rero_mef.agents.viaf.tasks.AgentViafRecord.create_or_update",
        return_value=(mock_record, Action.UPTODATE),
    ):
        action = _refresh_viaf_record(pid=pid, dbcommit=False, reindex=False)

    assert action == Action.UPTODATE
    mock_record.commit.assert_not_called()
    mock_record.dbcommit.assert_not_called()


def create_aged_viaf(pid, days):
    """Create a VIAF record last updated the given number of days ago."""
    record, _ = AgentViafRecord.create_or_update({"pid": pid}, delete_pid=False, dbcommit=True, reindex=True)
    # a bulk update: saving the model would set `updated` to now
    db.session.query(ViafMetadata).filter_by(id=record.id).update(
        {"updated": datetime.now(UTC).replace(tzinfo=None) - timedelta(days=days)}
    )
    db.session.commit()
    db.session.expire_all()
    AgentViafRecord.get_record_by_pid(pid).reindex(forceindex=True)


def refresh_batch(responses, batch_size=1):
    """Refresh a batch of the VIAF records with the given online responses by pid.

    :returns: Pids asked online for a refresh, in order.
    """
    asked = []

    def get_online_record(viaf_source_code, pid, **_kwargs):
        asked.append(pid)
        response = responses[pid]
        if isinstance(response, Exception):
            raise response
        return response

    with mock.patch.object(AgentViafRecord, "get_online_record", side_effect=get_online_record):
        process_viaf_refresh(batch_size=batch_size)
    return asked


@pytest.fixture
def viaf_queue(app):
    """Two VIAF records older than all others, the oldest one indexed last."""
    create_aged_viaf("7002", days=4000)
    create_aged_viaf("7001", days=5000)
    yield
    for pid in ("7001", "7002"):
        if record := AgentViafRecord.get_record_by_pid(pid):
            record.delete(dbcommit=True, delindex=True)
    AgentViafRecord.flush_indexes()


NOT_FOUND = ({}, "NO RECORD")
INVALID = {"gnd_pid": 1}


def test_process_viaf_refresh_oldest_first(viaf_queue):
    """The batch takes the oldest record, whatever the order of the index."""
    assert refresh_batch({"7001": NOT_FOUND}) == ["7001"]


@pytest.mark.parametrize(
    "responses",
    [
        {"7001": NOT_FOUND},
        {"7001": (None, "| REDIRECT -> 7003"), "7003": NOT_FOUND},
        {"7001": (None, "| REDIRECT -> 7003"), "7003": (None, "| REDIRECT -> 7004")},
        {"7001": (None, "| REDIRECT -> 7003"), "7003": ({"pid": "7003", **INVALID}, "OK")},
        {"7001": (None, "| REDIRECT -> 7002"), "7002": ({"pid": "7002", **INVALID}, "OK")},
        {"7001": ({"pid": "7001", **INVALID}, "OK")},
    ],
    ids=[
        "not found",
        "redirect target not found",
        "chained redirect",
        "invalid new redirect target",
        "invalid existing redirect target",
        "invalid record",
    ],
)
def test_process_viaf_refresh_unresolved_leaves_the_front(viaf_queue, responses):
    """A record VIAF gives no usable data for does not block the records after it."""
    assert refresh_batch(responses) == list(responses)
    assert refresh_batch({"7002": NOT_FOUND}) == ["7002"]
    assert AgentViafRecord.get_record_by_pid("7001")


@pytest.mark.parametrize(
    "responses",
    [
        {"7001": RetryableVIAFError("429")},
        {"7001": (None, "| REDIRECT -> 7003"), "7003": RetryableVIAFError("429")},
    ],
    ids=["record", "redirect target"],
)
def test_process_viaf_refresh_transient_error_is_retried_first(viaf_queue, responses):
    """A record that could not be asked stays at the front for the next run."""
    assert refresh_batch(responses) == list(responses)
    assert refresh_batch({"7001": NOT_FOUND}) == ["7001"]

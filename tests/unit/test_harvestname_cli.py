# SPDX-FileCopyrightText: Fondation RERO+
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Test the exit code of `invenio oaiharvester harvestname`.

The cronjobs only show a failed harvest when the command exits non-zero.
"""

from contextlib import nullcontext
from unittest import mock

import pytest
from click.testing import CliRunner
from flask import Flask
from flask.cli import ScriptInfo

from rero_mef.cli import harvestname


def run_harvestname(count, locked=True):
    task = mock.Mock(return_value=(count, {}, {}))
    script_info = ScriptInfo(create_app=lambda: Flask("test"))
    with (
        mock.patch("rero_mef.cli.obj_or_import_string", return_value=task),
        mock.patch("rero_mef.cli.advisory_lock", return_value=nullcontext(locked)) as lock,
    ):
        res = CliRunner().invoke(harvestname, ["-n", "concepts.gnd"], obj=script_info)
    lock.assert_called_once_with("harvest:concepts.gnd")
    assert task.called == locked
    return res


@pytest.mark.parametrize("count", [3, 0])
def test_harvestname_success_prints_count(count):
    res = run_harvestname(count)

    assert res.exit_code == 0, res.output
    assert f"Count: {count}" in res.output


def test_harvestname_failure_exits_non_zero():
    res = run_harvestname(-1)

    assert res.exit_code == 1, res.output
    assert "Harvest concepts.gnd failed" in res.output
    assert "Count:" not in res.output


def test_harvestname_stops_while_its_source_is_harvested():
    res = run_harvestname(3, locked=False)

    assert res.exit_code == 1, res.output
    assert "another one is still running" in res.output


def test_harvestname_enqueue_uses_the_registered_task():
    script_info = ScriptInfo(create_app=lambda: Flask("test"))
    with mock.patch("rero_mef.cli.task_harvest_records.delay") as delay:
        res = CliRunner().invoke(harvestname, ["-n", "concepts.gnd", "-k"], obj=script_info)

    assert res.exit_code == 0, res.output
    assert delay.call_args.kwargs["name"] == "concepts.gnd"

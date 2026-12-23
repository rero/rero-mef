# SPDX-FileCopyrightText: Fondation RERO+
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Test the scheduled tasks."""

from importlib.metadata import entry_points
from unittest import mock

import pytest
from invenio_records_rest.utils import obj_or_import_string

from rero_mef.api import Action
from rero_mef.config import CELERY_BEAT_SCHEDULE
from rero_mef.tasks import harvest_records

HARVESTS = {name: entry for name, entry in CELERY_BEAT_SCHEDULE.items() if name.startswith("harvest-")}


@pytest.mark.parametrize("entry", CELERY_BEAT_SCHEDULE.values(), ids=CELERY_BEAT_SCHEDULE)
def test_scheduled_task_is_loaded_by_the_worker(entry):
    """The worker only knows the tasks of the modules stated as entry points."""
    module = entry["task"].rpartition(".")[0]

    assert module in {entry_point.value for entry_point in entry_points(group="invenio_celery.tasks")}
    assert obj_or_import_string(entry["task"]).name == entry["task"]


@pytest.mark.parametrize("entry", HARVESTS.values(), ids=HARVESTS)
def test_scheduled_harvest_runs_its_source(entry):
    result = (1, {Action.UPDATE: 1}, {Action.UPDATE: 1})
    source = f"rero_mef.{entry['kwargs']['name']}.tasks.process_records_from_dates"
    with mock.patch(source, return_value=result) as process_records:
        assert harvest_records(**entry["kwargs"]) == result

    process_records.assert_called_once_with(test_md5=True, viaf_online=True)


def test_harvest_result_is_not_stored():
    """The counts are keyed by `Action`, which the JSON result backend refuses."""
    assert harvest_records.ignore_result


def test_failed_harvest_fails_the_task():
    with (
        mock.patch("rero_mef.agents.gnd.tasks.process_records_from_dates", return_value=(-1, {}, {})),
        pytest.raises(RuntimeError, match=r"agents\.gnd"),
    ):
        harvest_records("agents.gnd")

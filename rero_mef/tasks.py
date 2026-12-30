# SPDX-FileCopyrightText: Fondation RERO+
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Celery tasks to index records."""

import click
from celery import shared_task
from flask import current_app
from invenio_records_rest.utils import obj_or_import_string
from rero_invenio_base.modules.monitoring import set_timestamp

from .api import Action, EntityIndexer
from .stale import ASSOCIATION_PAIRS, TYPE_CONFLICT_SOURCES, audit, audit_type_conflicts, repair
from .stale import repair_type_conflicts as repair_type_conflict_records
from .utils import advisory_lock, get_entity_class


@shared_task(ignore_result=True)
def process_bulk_queue(version_type=None, search_bulk_kwargs=None, stats_only=True):
    """Process bulk indexing queue.

    :param str version_type: Search version type.
    :param dict search_bulk_kwargs: Passed to :func:`search:search.helpers.bulk`.
    :param boolean stats_only: if `True` only report number of
    successful/failed operations instead of just number of successful and a list of error responses. Note: You can start
    multiple versions of this task.
    """
    return EntityIndexer(version_type=version_type).process_bulk_queue(
        search_bulk_kwargs=search_bulk_kwargs, stats_only=stats_only
    )


@shared_task(ignore_result=True)
def harvest_records(name, **kwargs):
    """Harvest an OAI source, and fail the task when the harvest failed.

    The harvest is skipped while another one of the same source is still running.

    :param name: Name of the OAI source, `agents.gnd` for instance.
    :param kwargs: Arguments of the `process_records_from_dates` of the source.
    :returns: Tuple (count, action counts, MEF action counts), None when skipped.
    :raises RuntimeError: When the harvest failed.
    """
    process_records = obj_or_import_string(f"rero_mef.{name}.tasks:process_records_from_dates")
    with advisory_lock(f"harvest:{name}") as locked:
        if not locked:
            current_app.logger.warning(f"Harvest {name} skipped: the previous one is still running")
            return None
        count, action_count, mef_action_count = process_records(**kwargs)
    if count < 0:
        raise RuntimeError(f"Harvest {name} failed")
    return count, action_count, mef_action_count


@shared_task
def create_or_update(idx, record, entity, dbcommit=True, reindex=True, test_md5=False, verbose=False):
    """Create or update record task.

    :param index: index of record
    :param record: record data to use
    :param agent: agent to use
    :param dbcommit: db commit or not
    :param reindex: reindex or not
    :param test_md5: test md5 or not
    :param verbose: verbose or not
    :returns: id type, pid or id, agent action, MEF action
    """
    entity_class = get_entity_class(entity)
    pid = record.get("pid")
    record, agent_action = entity_class.create_or_update(
        data=record, dbcommit=dbcommit, reindex=reindex, test_md5=test_md5
    )
    if record is None:
        # Already deleted at the source and never held here, so nothing was written.
        if verbose:
            click.echo(f"{idx:<10} {entity:<6} {'pid:':<5} {pid!s:<25} {agent_action.name}")
        return "pid:", str(pid), agent_action
    entities = current_app.config.get("RERO_ENTITIES", [])
    mef_record = None
    if entity in entities and agent_action in (
        Action.CREATE,
        Action.UPDATE,
        Action.REPLACE,
    ):
        mef_record, mef_actions = record.create_or_update_mef(dbcommit=dbcommit, reindex=reindex)
    rec_id = record.get("pid")
    id_type = "pid:"
    if not rec_id:
        id_type = "uuid:"
        rec_id = record.id
    if verbose:
        msg = f"{idx:<10} {entity:<6} {id_type:<5} {rec_id:<25} {agent_action.name}"
        if mef_record:
            for mef_pid, mef_action in mef_actions.items():
                msg = f"{msg} | mef: {mef_pid} {mef_action.name}"
        click.echo(msg)
    return id_type, str(rec_id), agent_action


@shared_task
def delete(idx, pid, entity, dbcommit=True, delindex=True, verbose=False):
    """Delete record task.

    :param index: index of record
    :param pid: pid to delete
    :param agent: agent to use
    :param dbcommit: db commit or not
    :param delindex: delete index or not
    :param verbose: verbose or not
    :returns: action
    """
    entity_class = get_entity_class(entity)
    if entity_record := entity_class.get_record_by_pid(pid):
        entity_record.delete(dbcommit=dbcommit, delindex=delindex)
        if verbose:
            msg = f"{idx:<10} {entity:<6} pid: {pid:<25} DELETED"
            click.echo(msg)
        return "DELETED: {entity} {pid}"
    msg = f"{idx:<10} {entity:<6} pid: {pid:<25} NOT FOUND"
    if verbose:
        click.secho(msg, fg="yellow")
    current_app.logger.warning(msg)
    return f"DELETE NOT FOUND: {entity} {pid}"


@shared_task(ignore_result=True)
def repair_stale_associations(dry_run=False, verbose=False):
    """Repair the MEF records whose association the rules no longer support.

    A harvest reprocesses the record that changed, never the records that
    depended on it, so a link stays stored after a second record starts
    claiming its identifier. This finds those and rebuilds the MEF record of
    the side that owns the decision. See :mod:`rero_mef.stale`.

    :param dry_run: Only report what would be repaired.
    :param verbose: Echo every record.
    :returns: Dict entity type -> number of stale associations found.
    """
    found = {}
    repaired = {}
    for own_type, other_type, mef_type in ASSOCIATION_PAIRS:
        divergent = audit(own_type, other_type, mef_type)
        found[own_type] = len(divergent)
        repaired[own_type] = 0
        if not divergent:
            continue
        message = f"STALE ASSOCIATIONS: {own_type} {len(divergent)}"
        if dry_run:
            current_app.logger.info(f"{message} (dry run)")
            continue
        current_app.logger.info(message)
        repaired[own_type] = repair(own_type, divergent, verbose=verbose)
    set_timestamp("repair_stale_associations", found=found, repaired=repaired, dry_run=dry_run)
    return found


@shared_task(ignore_result=True)
def repair_type_conflicts(dry_run=False, verbose=False):
    """Repair the MEF records whose `type_conflict` flag the redirects no longer support.

    The flag is computed when the MEF record is indexed, from the record its source redirects to, so it goes stale
    when that target is loaded later, changes type or is deleted. See :mod:`rero_mef.stale`.

    :param dry_run: Only report what would be repaired.
    :param verbose: Log every record.
    :returns: Dict MEF record type -> number of stale flags found.
    """
    found = {}
    repaired = {}
    for mef_type in TYPE_CONFLICT_SOURCES:
        divergent = audit_type_conflicts(mef_type)
        found[mef_type] = len(divergent)
        repaired[mef_type] = 0
        if not divergent:
            continue
        message = f"STALE TYPE CONFLICTS: {mef_type} {len(divergent)}"
        if dry_run:
            current_app.logger.info(f"{message} (dry run)")
            continue
        current_app.logger.info(message)
        repaired[mef_type] = repair_type_conflict_records(mef_type, divergent, verbose=verbose)
    set_timestamp("repair_type_conflicts", found=found, repaired=repaired, dry_run=dry_run)
    return found

# SPDX-FileCopyrightText: Fondation RERO+
# SPDX-License-Identifier: AGPL-3.0-or-later

"""API for manipulating MEF records."""

import hashlib
from copy import deepcopy
from datetime import UTC, datetime
from functools import cached_property

from dateutil import parser
from flask import current_app
from invenio_search.engine import dsl

from .api import Action, EntityIndexer, EntityRecord
from .utils import generate, get_entity_class, get_entity_search_class, progressbar

# Fields injected by before_record_index signal handlers (entity,
# sort_authorized_access_point, pid_numeric, type_conflict) or by
# MD5Extension (md5) that are internal bookkeeping and were never meant to
# be part of a MEF record's public representation -- consumers validating
# against a strict additionalProperties: false schema reject them.
_INDEX_ONLY_FIELDS = frozenset({"entity", "md5", "pid_numeric", "sort_authorized_access_point", "type_conflict"})


class EntityMefRecord(EntityRecord):
    """Mef entity class."""

    minter = None
    fetcher = None
    provider = None
    model_cls = None
    viaf_cls = None
    search = None
    mef_type = ""

    def update(self, data, commit=False, dbcommit=False, reindex=False):
        """Update data for record.

        :param data: a dict data to update the record.
        :param commit: if True push the db transaction.
        :param dbcommit: make the change effective in db.
        :param reindex: reindex the record.
        :returns: the modified record
        """
        return super().update(data=data, commit=commit, dbcommit=dbcommit, reindex=reindex)

    @classmethod
    def get_mef(cls, entity_pid, entity_name, pid_only=False):
        """Get MEF record by entity pid value.

        :param entity_pid: Entity pid.
        :param entity_name: Name of entity (pid_type).
        :param pid_only: return pid only or the complete record.
        :returns: pid or record
        """
        key = f"{entity_name}.pid"
        if entity_name == "viaf":
            key = "viaf_pid"
        query = (
            cls.search()
            .filter("term", **{key: entity_pid})
            .params(preserve_order=True)
            .sort({"_updated": {"order": "desc"}})
        )
        if pid_only:
            mef_records = [hit.pid for hit in (query.source(["pid"]).scan())]
        else:
            mef_records = [cls.get_record(hit.meta.id) for hit in query.scan()]
        if len(mef_records) > 1:
            mef_pids = mef_records if pid_only else [mef.pid for mef in mef_records]
            current_app.logger.error(f"MULTIPLE MEF FOUND FOR: {entity_name} {entity_pid} | mef: {', '.join(mef_pids)}")
        return mef_records

    @classmethod
    def resolve_multiple(cls, record, mef_records, dbcommit=False, reindex=False):
        """Reduce the MEF records holding one entity to the single one that keeps it.

        Only one MEF record is supposed to hold an entity, but the two sides of an association do not always agree
        on it: a source that links to a partner the partner itself refuses builds a second record. Once two exist
        nothing could get back to one, because a lookup that finds no single record falls through to creating yet
        another, one more on every rebuild of that entity. The oldest record keeps the entity, which is the one
        anything downstream has been reading it from; the others give up its reference and are deleted when it was
        the last thing they held.

        :param record: Entity record all of them hold.
        :param mef_records: MEF records holding it.
        :param dbcommit: Commit changes to DB.
        :param reindex: Reindex records.
        :returns: The MEF record keeping the entity and the actions taken on the others.
        """
        kept, *surplus = sorted(mef_records, key=lambda mef_record: (mef_record.created, mef_record.pid))
        actions = {}
        for mef_record in surplus:
            _, actions[mef_record.pid] = mef_record.delete_ref(record, dbcommit=dbcommit, reindex=reindex)
        resolved = ", ".join(f"{pid} {action.value}" for pid, action in actions.items())
        current_app.logger.warning(
            f"MULTIPLE MEF RESOLVED FOR: {record.name} {record.pid} | kept: {kept.pid} | {resolved}"
        )
        return kept, actions

    @classmethod
    def get_all_pids_without_entities_and_viaf(cls):
        """Get all pids for records without entities and VIAF pids.

        :returns: Generator of MEF pids without entity links and without VIAF.
        """
        must_not = [dsl.Q("exists", field="viaf_pid")]
        must_not.extend(dsl.Q("exists", field=entity) for entity in cls.entities)
        query = cls.search().filter("bool", must_not=must_not)
        for hit in query.source("pid").scan():
            yield hit.pid

    @classmethod
    def get_all_pids_without_viaf(cls):
        """Get all pids for records without VIAF pid.

        :returns: Generator of MEF pids without VIAF pid.
        """
        query = cls.search().exclude("exists", field="viaf_pid")
        for pid_type in current_app.config.get(cls.mef_type, []):
            query = query.filter("bool", should=[dsl.Q("exists", field=pid_type)])
        for hit in query.source("pid").scan():
            yield hit.pid

    @classmethod
    def get_multiple_missing_pids(cls, record_types=None, verbose=False):
        """Get entity pids with multiple MEF records.

        :params record_types: Record types (pid_types).
        :param verbose: Verbose.
        :param before: Get multiple MEF before x minutes (default 1 minute).
        :returns: pids, multiple pids, missing pids.
        """
        pids = {}
        multiple_pids = {}
        missing_pids = {}
        none_pids = {}
        entities = {}
        sources = ["pid"]
        for record_type in record_types or []:
            try:
                entity_class = get_entity_class(record_type)
                entities[record_type] = {
                    "name": entity_class.name,
                    "search": get_entity_search_class(record_type)(),
                }
                pids[record_type] = {}
                multiple_pids[record_type] = {}
                missing_pids[record_type] = []
                none_pids[record_type] = []
                sources.append(f"{entity_class.name}.pid")
            except Exception:
                current_app.logger.error(f"Record type not found: {record_type}")

        if not entities:
            return pids, multiple_pids, missing_pids, none_pids

        # Get the pids of the MEF records holding one of the types
        mef_search = cls.search().filter(
            "bool", should=[dsl.Q("exists", field=info["name"]) for info in entities.values()], minimum_should_match=1
        )
        date = datetime.now(UTC)
        progress = progressbar(
            items=mef_search.source(sources).params(size=10000).scan(),
            length=mef_search.count(),
            verbose=verbose,
        )
        for hit in progress:
            data = hit.to_dict()
            mef_pid = data["pid"]
            for record_type, info in entities.items():
                if entity_data := data.get(info["name"]):
                    if entity_pid := entity_data.get("pid"):
                        pids[record_type].setdefault(entity_pid, []).append(mef_pid)
                        if len(pids[record_type][entity_pid]) > 1:
                            multiple_pids[record_type][entity_pid] = pids[record_type][entity_pid]
                    else:
                        none_pids[record_type].append(mef_pid)
        # Get all entities pids and compare with MEF pids
        for record_type, info in entities.items():
            entity_search = info["search"].filter("range", _created={"lte": date})
            progress = progressbar(
                items=entity_search.source("pid").params(size=10000).scan(),
                length=entity_search.count(),
                verbose=verbose,
            )
            for hit in progress:
                pid = hit.pid
                if not pids[record_type].pop(pid, None):
                    missing_pids[record_type].append(pid)
            # the scans follow no order, the results are sorted for stable reports
            missing_pids[record_type].sort()
            none_pids[record_type].sort()
            for mef_pids in multiple_pids[record_type].values():
                mef_pids.sort()
        return pids, multiple_pids, missing_pids, none_pids

    @classmethod
    def get_deleted(cls, missing_pids, from_date):
        """Get deleted records."""
        # find deleted pids.
        for missing_pid in missing_pids:
            missing = {"pid": missing_pid}
            mef = cls.get_record_by_pid(missing_pid, with_deleted=True)
            if mef is None:
                yield missing
            elif mef == {}:
                # MEF was deleted!
                missing["_created"] = mef.created.isoformat()
                missing["_updated"] = mef.updated.isoformat()
                if from_date:
                    if mef.updated >= parser.isoparse(from_date):
                        yield missing
                else:
                    yield missing

    @classmethod
    def get_updated(cls, data):
        """Get latest Mef record for pid_type and pid.

        :param pid_type: pid type to use.
        :param pid: pid to use..
        :returns: latest record.
        """
        search = cls.search().params(preserve_order=True).sort({"pid": {"order": "asc"}})
        deleted = []
        if from_date := data.get("from_date"):
            search = search.filter("range", _updated={"gte": from_date})
        if pids := data.get("pids"):
            search = search.filter("terms", pid=pids)
            # Resolve the posted pids with a single search: clients chunk by
            # thousands, and a count per pid made that many round trips. The index states a pid as a string,
            # whatever the client posted, so both sides are read as one.
            found = {str(hit.pid) for hit in cls.search().filter("terms", pid=pids).source(["pid"]).scan()}
            missing_pids = [pid for pid in pids if str(pid) not in found]
        else:
            # Get all deleted pids.
            missing_pids = cls.get_all_deleted_pids(from_date=data.get("from_date"))

        if not data.get("resolve"):
            search = search.source(["pid", "deleted", "_created", "_updated"])
        deleted = cls.get_deleted(missing_pids, from_date)
        return generate(search, deleted, exclude_fields=_INDEX_ONLY_FIELDS)

    @classmethod
    def get_latest(cls, pid_type, pid, _visited=None):
        """Get latest Mef record for pid_type and pid.

        :param pid_type: pid type to use.
        :param pid: pid to use.
        :param _visited: set of already-seen (pid_type, pid) pairs used to
            break redirect cycles.
        :returns: latest record.
        """
        visited = _visited or set()
        key = (pid_type, pid)
        if key in visited:
            return {}
        visited.add(key)
        search = cls.search().filter({"term": {f"{pid_type}.pid": pid}})
        if search.count() == 0:
            return {}
        data = next(search.scan()).to_dict()
        new_pid = None
        if (relation_pid := data.get(pid_type, {}).get("relation_pid")) and relation_pid["type"] == "redirect_to":
            new_pid = relation_pid["value"]
        if not new_pid and pid_type == "idref":
            # Find a newer record whose relation_pid redirects_from this one
            # (the IDREF convention: the pointer lives on the new record,
            # not on this one). Runs regardless of whether this record has
            # its own redirect_from pointer (documenting where it came
            # from), since that says nothing about whether it was in turn
            # superseded. Iterate every match rather than just the first: a
            # record can be both redirected_to (by an older one) and
            # redirected_from (by a newer one) at once, so the first hit
            # isn't necessarily the one with the redirect_from pointer.
            reverse = cls.search().filter("term", idref__relation_pid__value=pid)
            for hit in reverse.scan():
                hit_data = hit.to_dict()
                hit_rel = hit_data.get("idref", {}).get("relation_pid", {})
                if hit_rel.get("type") == "redirect_from" and (candidate := hit_data.get("idref", {}).get("pid")):
                    new_pid = candidate
                    break
        if new_pid:
            return cls.get_latest(pid_type=pid_type, pid=new_pid, _visited=visited)
        for field in _INDEX_ONLY_FIELDS:
            data.pop(field, None)
        return data

    @property
    def is_empty(self):
        """Check whether the record links no entity and no VIAF record.

        This is what :meth:`get_all_pids_without_entities_and_viaf` selects, so the orphan cleanup and the
        deletion below agree on what counts as a record describing nothing.

        :returns: True when no entity ref and no VIAF pid are left.
        """
        return not self.get("viaf_pid") and not any(self.get(entity) for entity in self.entities)

    def replace_or_delete(self, dbcommit=False, reindex=False):
        """Store the record, or delete it when nothing is left in it.

        A MEF record whose last entity has gone, deleted or moved to the record of the entity it was linked to,
        describes nothing. Keeping it would strand one empty record per entity that goes, and only a separate
        orphan cleanup would ever get rid of them.

        :param dbcommit: Commit changes to DB.
        :param reindex: Reindex record.
        :returns: The stored record, or None when it was deleted.
        """
        if self.is_empty:
            # `delete` flushes the indexes itself when asked to drop the record from them.
            self.delete(force=True, dbcommit=dbcommit, delindex=reindex)
            return None
        replaced = self.replace(data=self, dbcommit=dbcommit, reindex=reindex)
        if reindex:
            self.flush_indexes()
        return replaced

    def delete_ref(self, record, dbcommit=False, reindex=False):
        """Delete $ref from record.

        :param record: Record to delete the $ref.
        :param dbcommit: Commit changes to DB.
        :param reindex: Reindex record.
        :returns: Modified record and executed action.
        """
        action = Action.DISCARD
        if self.pop(record.name, None):
            action = Action.DELETE
            self.replace_or_delete(dbcommit=dbcommit, reindex=reindex)
        return self, action

    @property
    def ref_pids(self):
        """Get ref pids from $ref."""
        ref_pids = {}
        for entity_name in self.entities:
            if ref := self.get(entity_name):
                ref_pids[entity_name] = ref["$ref"].split("/")[-1]
        return ref_pids

    def get_entities_pids(self):
        """Get entities pids."""
        entities = []
        entity_types = current_app.config.get(f"RERO_{self.mef_type}", [])
        for entity_type in entity_types:
            record_class = get_entity_class(entity_type)
            name = record_class.name
            if name in self:
                entities.append(
                    {
                        "record_class": record_class,
                        # Get pid from $ref URL
                        "pid": self.get(name).get("$ref").split("/")[-1],
                    }
                )
        return entities

    def get_entities_records(self):
        """Get entities records."""
        entities_records = []
        for entity in self.get_entities_pids():
            record_class = entity["record_class"]
            if entity_record := record_class.get_record_by_pid(entity["pid"]):
                entities_records.append(entity_record)
        return entities_records

    @cached_property
    def http_validators(self):
        """ETag and last-modified date covering this record and its sources.

        The MEF record only holds ``$ref`` links, so its own revision does not change when a linked source does.

        :returns: Tuple (etag, updated).
        """
        sources = self.get_entities_records()
        parts = [str(self.revision_id), *sorted(f"{rec.name}:{rec.pid}:{rec.revision_id}" for rec in sources)]
        etag = hashlib.sha1("|".join(parts).encode()).hexdigest()
        return etag, max([self.updated, *(rec.updated for rec in sources)])

    def replace_refs(self):
        """Replace $ref with real data."""
        data = super().replace_refs()
        data["sources"] = [
            entity for entity in self.entities if (entity_data := data.get(entity)) and not entity_data.get("status")
        ]
        return data

    def add_information(self, resolve=False, sources=False):
        """Add information to record.

        Sources will be also added if resolve is True.
        :param resolve: resolve $refs
        :param sources: Add sources information to record
        :returns: record
        """
        replace_refs_data = type(self)(deepcopy(self).replace_refs())
        data = replace_refs_data if resolve else deepcopy(self)
        my_sources = []
        for entity in self.entities:
            if entity_data := data.get(entity):
                # we got a error status in data
                if entity_data.get("status"):
                    data.pop(entity)
                    current_app.logger.error(
                        f"MEF replace refs {data.get('pid')} {entity}"
                        f" status: {entity_data.get('status')}"
                        f" {entity_data.get('message')}"
                    )
                else:
                    my_sources.append(entity)
        for entity in self.entities:
            if metadata := replace_refs_data.get(entity, {}).get("metadata"):
                data[entity] = metadata
        if my_sources and (resolve or sources):
            data["sources"] = my_sources
        for field in _INDEX_ONLY_FIELDS:
            data.pop(field, None)
        return data


class MefIndexer(EntityIndexer):
    """Shared indexer for MEF aggregation records (agents/concepts/places).

    Defaults ``index``/``doc_type`` from the indexer's ``record_cls``, so
    subclasses only need to set that one class attribute.
    """

    def bulk_index(self, record_id_iterator, index=None, doc_type=None):
        """Bulk index records.

        :param record_id_iterator: Iterator yielding record UUIDs.
        :param index: Index name (optional).
        :param doc_type: Document type (optional).
        """
        super().bulk_index(
            record_id_iterator,
            index=index or self.record_cls.search.Meta.index,
            doc_type=doc_type or self.record_cls.provider.pid_type,
        )

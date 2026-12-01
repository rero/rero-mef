# SPDX-FileCopyrightText: Fondation RERO+
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Default configuration for RERO MEF.

You overwrite and set instance-specific configuration by either:

- Configuration file: ``<virtualenv prefix>/var/instance/invenio.cfg``
- Environment variables: ``APP_<variable name>``
"""

from __future__ import absolute_import, print_function

from datetime import timedelta

from celery.schedules import crontab
from invenio_records_rest.facets import terms_filter
from sentry_sdk.scrubber import DEFAULT_DENYLIST, EventScrubber

from .agents import AgentViafRecord
from .agents.gnd.models import AgentGndIdentifier
from .agents.idref.models import AgentIdrefIdentifier
from .agents.rero.models import AgentReroIdentifier
from .agents.viaf.models import ViafIdentifier
from .concepts.idref.models import ConceptIdrefIdentifier
from .concepts.rero.models import ConceptReroIdentifier
from .filter import (
    all_mef_entity_filter,
    and_terms_filter,
    any_relation_pid_filter,
    date_range_filter,
    exists_filter,
    type_conflict_filter,
)
from .marctojson.do_gnd_agent import Transformation as AgentGndTransformation
from .marctojson.do_gnd_concepts import Transformation as ConceptGndTransformation
from .marctojson.do_gnd_places import Transformation as PlaceGndTransformation
from .marctojson.do_idref_agent import Transformation as AgentIdrefTransformation
from .marctojson.do_idref_concepts import Transformation as ConceptIdrefTransformation
from .marctojson.do_idref_places import Transformation as PlaceIdrefTransformation
from .marctojson.do_rero_agent import Transformation as AgentReroTransformation
from .marctojson.do_rero_concepts import Transformation as ConceptReroTransformation
from .models import MefIdentifier
from .places.gnd.models import PlaceGndIdentifier
from .places.idref.models import PlaceIdrefIdentifier

# Rate limiting
# =============
#: Storage for ratelimiter.
RATELIMIT_STORAGE_URI = "redis://localhost:6379/3"
RATELIMIT_DEFAULT = "5000/second"
RATELIMIT_ENABLED = False

# I18N
# ====
#: Default language
BABEL_DEFAULT_LANGUAGE = "en"
#: Default time zone
BABEL_DEFAULT_TIMEZONE = "Europe/Zurich"
#: Other supported languages (do not include the default language in list).
I18N_LANGUAGES = [
    # ('fr', _('French'))
]

_MEF_SORT_OPTIONS = {
    "relevance": {"title": "Relevance", "fields": ["_score"]},
    "authorized_access_point": {
        "title": "Authorized access point",
        # Pre-computed at index time by enrich_mef_data — no Painless script needed.
        "fields": ["sort_authorized_access_point"],
    },
    "date_changed": {"title": "Date changed", "fields": ["_updated"]},
    "date_created": {"title": "Date created", "fields": ["_created"]},
    "pid": {
        "title": "PID",
        # Pre-computed at index time as a long — no Painless script needed.
        "fields": ["pid_numeric"],
    },
    "type": {"title": "Type", "fields": ["type"]},
}

RECORDS_REST_SORT_OPTIONS = {
    "all_mef": _MEF_SORT_OPTIONS,
    "mef": _MEF_SORT_OPTIONS,
    "concepts_mef": _MEF_SORT_OPTIONS,
    "places_mef": _MEF_SORT_OPTIONS,
}

RECORDS_REST_DEFAULT_SORT = {
    "all_mef": {
        "query": "-relevance",
        "noquery": "date_changed",
    },
    "mef": {
        "query": "-relevance",
        "noquery": "date_changed",
    },
    "concepts_mef": {
        "query": "-relevance",
        "noquery": "date_changed",
    },
    "places_mef": {
        "query": "-relevance",
        "noquery": "date_changed",
    },
}

# Email configuration
# ===================
#: Email address for support.
SUPPORT_EMAIL = "software@rero.ch"
#: Disable email sending by default.
MAIL_SUPPRESS_SEND = True

# Accounts
# ========
#: Email address used as sender of account registration emails.
SECURITY_EMAIL_SENDER = SUPPORT_EMAIL
#: Email subject for account registration emails.
SECURITY_EMAIL_SUBJECT_REGISTER = "Welcome to RERO MEF!"
#: Redis session storage URL.
ACCOUNTS_SESSION_REDIS_URL = "redis://localhost:6379/1"

# OAuth2 configuration
# =====================
#: Disable the OAuthlib URL-encoding patch from invenio-oauth2server to avoid
#: the startup RuntimeWarning with the current dependency stack.
OAUTH2SERVER_ALLOWED_URLENCODE_CHARACTERS = ""

# Celery configuration
# ====================

BROKER_URL = "amqp://guest:guest@localhost:5672/"
#: URL of message broker for Celery (default is RabbitMQ).
CELERY_BROKER_URL = "amqp://guest:guest@localhost:5672/"
#: URL of backend for result storage (default is Redis).
CELERY_RESULT_BACKEND = "redis://localhost:6379/2"
#: Scheduler keeping the tasks in the database, switched on and off with `invenio rero scheduler`.
CELERY_BEAT_SCHEDULER = "rero_invenio_base.modules.scheduler.DatabaseScheduler"
#: Scheduled tasks configuration (aka cronjobs).
CELERY_BEAT_SCHEDULE = {
    # We can not run scheduled bulk indexing during initial setup.
    # 'indexer': {
    #     'task': 'rero_mef.tasks.process_bulk_queue',
    #     'schedule': timedelta(minutes=5),
    # },
    "accounts": {
        "task": "invenio_accounts.tasks.clean_session_table",
        "schedule": timedelta(minutes=60),
    },
    # A harvest only reprocesses the record that changed, so a link stays stored after a second record starts
    # claiming its identifier. The harvests run three times a day, so the audit runs daily too; it costs three index
    # scans and repairs only what diverges, nothing when the file is clean. 00:00 UTC is the one quiet window: after
    # the last concept harvest of the day (concepts_idref 19:30 UTC, concepts_gnd 18:30) and an hour before rero-ils
    # pulls from us, its `celery.sync-entities` running daily at 01:00 UTC. A repair landing after that pull would
    # sit here unseen for a day.
    "repair-stale-associations": {
        "task": "rero_mef.tasks.repair_stale_associations",
        "schedule": crontab(minute=0, hour=0),
    },
    # The same for the `type_conflict` flag, which a harvest leaves stale when it brings the target of a redirect
    # after the MEF record pointing to it. It only reads the redirecting records, so it ends well before 01:00 UTC.
    "repair-type-conflicts": {
        "task": "rero_mef.tasks.repair_type_conflicts",
        "schedule": crontab(minute=30, hour=0),
    },
    "search-monitor": {
        "task": "rero_invenio_base.modules.monitoring.tasks.index_search_stats",
        "schedule": timedelta(minutes=1),
    },
    # The OAI harvests, switched off until the data is loaded: `invenio rero scheduler enable-tasks -n <name>`. Each
    # runs three times a day, six hours apart, in an hour of its own from 04:30 to 21:30 UTC: never with the other
    # source of its type and outside the backups (02:00-04:00 UTC). The agents go first, away from the VIAF refresh.
    **{
        f"harvest-{name.replace('.', '-')}": {
            "task": f"rero_mef.{name}.tasks.process_records_from_dates",
            "schedule": crontab(minute=30, hour=hours),
            "kwargs": {"test_md5": True, "viaf_online": True},
            "enabled": False,
        }
        for name, hours in (
            ("agents.gnd", "4,10,16"),
            ("agents.idref", "5,11,17"),
            ("concepts.gnd", "6,12,18"),
            ("concepts.idref", "7,13,19"),
            ("places.gnd", "8,14,20"),
            ("places.idref", "9,15,21"),
        )
    },
    # Refreshes the oldest VIAF records within the daily quota of viaf.org. It updates the agents, so it runs between
    # the last agent harvest of the day (17:30 UTC) and the first of the next (04:30 UTC).
    "viaf-refresh": {
        "task": "rero_mef.agents.viaf.tasks.process_viaf_refresh",
        "schedule": crontab(minute=0, hour=22),
        "kwargs": {"batch_size": 1200, "update_agents": True},
        "enabled": False,
    },
}
CELERY_BROKER_HEARTBEAT = 0
#: Override invenio-celery msgpack defaults — JSON is accepted by Kombu without
#: explicit content-type trust and is required for Flower to inspect tasks.
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
INDEXER_BULK_REQUEST_TIMEOUT = 60

# Database
# ========
#: Database URI including user and password
SQLALCHEMY_DATABASE_URI = "postgresql+psycopg2://rero-mef:rero-mef@localhost/rero-mef"

# JSONSchemas
# ===========
#: Hostname used in URLs for local JSONSchemas.
JSONSCHEMAS_URL_SCHEME = "https"
JSONSCHEMAS_HOST = "mef.rero.ch"
JSONSCHEMAS_REPLACE_REFS = True
JSONSCHEMAS_LOADER_CLS = "rero_mef.jsonschemas.utils.JsonLoader"

# Flask configuration
# ===================
# See details on
# http://flask.pocoo.org/docs/0.12/config/#builtin-configuration-values

#: Secret key - each installation (dev, production, ...) needs a separate key.
#: It should be changed before deploying.
SECRET_KEY = "CHANGE_ME"
#: Max upload size for form data via application/mulitpart-formdata.
MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # 100 MiB
#: Sets cookie with the secure flag by default
SESSION_COOKIE_SECURE = True
#: Since HAProxy and Nginx route all requests no matter the host header
#: provided, the allowed hosts variable is set to localhost. In production it
#: should be set to the correct host and it is strongly recommended to only
#: route correct hosts to the application.
TRUSTED_HOSTS = ["localhost", "127.0.0.1"]
#: Headers set by the proxies in front of the application server: the client
#: address (load balancer and nginx), the scheme and the `/api` prefix that
#: nginx strips.
PROXYFIX_CONFIG = {"x_for": 2, "x_proto": 1, "x_prefix": 1}

# OAI-PMH
# =======
OAISERVER_ID_PREFIX = "oai:mef.rero.ch:"

# Overlap in days for OAI harvesting (subtract from lastrun)
RERO_MEF_OAI_LASTRUN_OVERLAP = 1  # days
# How many times to retry the harvest request
RERO_MEF_OAI_RETRIES = 10

# Debug
# =====
# Flask-DebugToolbar is by default enabled when the application is running in
# debug mode. More configuration options are available at
# https://flask-debugtoolbar.readthedocs.io/en/latest/#configuration

#: Switches off incept of redirects by Flask-DebugToolbar.
DEBUG_TB_INTERCEPT_REDIRECTS = False

# ========
RERO_MEF_BULK_CHUNK_COUNT = 100000

TRANSFORMATION = {
    "aggnd": AgentGndTransformation,
    "aidref": AgentIdrefTransformation,
    "agrero": AgentReroTransformation,
    "corero": ConceptReroTransformation,
    "cidref": ConceptIdrefTransformation,
    "cognd": ConceptGndTransformation,
    "pidref": PlaceIdrefTransformation,
    "plgnd": PlaceGndTransformation,
}

IDENTIFIERS = {
    "mef": MefIdentifier,
    "viaf": ViafIdentifier,
    "aggnd": AgentGndIdentifier,
    "aidref": AgentIdrefIdentifier,
    "agrero": AgentReroIdentifier,
    "comef": MefIdentifier,
    "corero": ConceptReroIdentifier,
    "cidref": ConceptIdrefIdentifier,
    "pidref": PlaceIdrefIdentifier,
    "plgnd": PlaceGndIdentifier,
}

RERO_MEF_APP_BASE_URL = "https://mef.rero.ch"
#: OpenSearch Dashboards receiving the MEF dashboard (`invenio utils dashboards`).
RERO_MEF_DASHBOARDS_URL = "http://localhost:5601"
RERO_MEF_VIAF_BASE_URL = "http://www.viaf.org"
RERO_MEF_VIAF_CONNECT_TIMEOUT = 2
RERO_MEF_VIAF_READ_TIMEOUT = 4
RERO_MEF_VIAF_TOTAL_TIMEOUT = 8
RERO_MEF_VIAF_RETRIES = 0
RERO_MEF_VIAF_REQUEST_DELAY = 5
RERO_MEF_VIAF_REQUEST_JITTER = 2
RERO_MEF_VIAF_RETRY_AFTER_DEFAULT = 5
RERO_MEF_VIAF_RETRY_AFTER_MAX = 3600
RERO_MEF_AGENTS_GND_GET_RECORD = (
    "https://services.dnb.de/sru/authorities"
    "?version=1.1&operation=searchRetrieve&query=idn%3D{id}"
    "&recordSchema=MARC21-xml"
)
SEARCH_CLIENT_CONFIG = dict(
    timeout=60,
    max_retries=5,
)

#: OAI harvest retries. Every harvest task reads `RERO_OAI_RETRIES`, which was never defined, so sickle got
#: `max_retries=0` and retried nothing. IdRef and GND both answer 429 once a harvest runs long enough.
RERO_OAI_RETRIES = 5
#: 429 too many requests, 503 unavailable, 423 locked. Sickle only retries 503 unless told otherwise.
RERO_OAI_RETRY_STATUS_CODES = [423, 429, 503]
#: Seconds to wait when the response states no `Retry-After`.
RERO_OAI_RETRY_AFTER = 60
#: Sentry sends the local variables of a failure, the OAI parameters with the GND access token among them. Its
#: default scrubber neither knows that key nor looks into nested dictionaries.
LOGGING_SENTRY_INIT_KWARGS = {
    "event_scrubber": EventScrubber(denylist=[*DEFAULT_DENYLIST, "accesstoken", "access_token"], recursive=True)
}

MAX_RESULT_WINDOW = 100000000
#: Largest page of the REST search endpoints. Whole exports go through `/updated` or deep paging.
RERO_MEF_REST_MAX_SIZE = 1000
# REST API Configuration
# ======================
RECORDS_REST_ENDPOINTS = dict(
    mef=dict(
        pid_type="mef",
        pid_minter="mef_id",
        pid_fetcher="mef_id",
        search_class="rero_mef.agents.mef.api:AgentMefSearch",
        indexer_class="rero_mef.agents.mef.api:AgentMefIndexer",
        record_class="rero_mef.agents.mef.api:AgentMefRecord",
        search_index="mef",
        record_serializers={
            "application/json": "rero_mef.agents.mef.serializers:json_agent_mef_response",
        },
        search_serializers={
            "application/json": "rero_mef.agents.mef.serializers:json_agent_mef_search",
        },
        search_factory_imp="rero_mef.query:rest_search_factory",
        list_route="/agents/mef/",
        item_route="agents/mef/<pid(mef, record_class='rero_mef.agents.mef.api:AgentMefRecord'):pid_value>",
        default_media_type="application/json",
        max_result_window=MAX_RESULT_WINDOW,
        error_handlers={},
    ),
    viaf=dict(
        pid_type="viaf",
        pid_minter="viaf_id",
        pid_fetcher="viaf_id",
        search_class="rero_mef.agents.viaf.api:AgentViafSearch",
        indexer_class="rero_mef.agents.viaf.api:AgentViafIndexer",
        record_class="rero_mef.agents.viaf.api:AgentViafRecord",
        search_index="viaf",
        record_serializers={
            "application/json": "rero_mef.agents.viaf.serializers"
            ":json_agent_viaf_response",
        },
        search_serializers={
            "application/json": "rero_mef.agents.viaf.serializers"
            ":json_agent_viaf_search",
        },
        search_factory_imp="rero_mef.query:rest_search_factory",
        list_route="/agents/viaf/",
        item_route="/agents/viaf/<pid(viaf, record_class='rero_mef.agents.viaf.api:AgentViafRecord'):pid_value>",
        default_media_type="application/json",
        max_result_window=MAX_RESULT_WINDOW,
        error_handlers={},
    ),
    aggnd=dict(
        pid_type="aggnd",
        pid_minter="agent_gnd_id",
        pid_fetcher="agent_gnd_id",
        search_class="rero_mef.agents.gnd.api:AgentGndSearch",
        indexer_class="rero_mef.agents.gnd.api:AgentGndIndexer",
        record_class="rero_mef.agents.gnd.api:AgentGndRecord",
        search_index="agents_gnd",
        record_serializers={
            "application/json": "rero_mef.agents.serializers:json_agent_response",
        },
        search_serializers={
            "application/json": "rero_mef.agents.serializers:json_agent_search",
        },
        search_factory_imp="rero_mef.query:rest_search_factory",
        list_route="/agents/gnd/",
        item_route="/agents/gnd/<pid(aggnd, record_class='rero_mef.agents.gnd.api:AgentGndRecord'):pid_value>",
        default_media_type="application/json",
        max_result_window=MAX_RESULT_WINDOW,
        error_handlers={},
    ),
    aidref=dict(
        pid_type="aidref",
        pid_minter="agent_idref_id",
        pid_fetcher="agent_idref_id",
        search_class="rero_mef.agents.idref.api:AgentIdrefSearch",
        indexer_class="rero_mef.agents.idref.api:AgentIdrefIndexer",
        record_class="rero_mef.agents.idref.api:AgentIdrefRecord",
        search_index="agents_idref",
        record_serializers={
            "application/json": "rero_mef.agents.serializers:json_agent_response",
        },
        search_serializers={
            "application/json": "rero_mef.agents.serializers:json_agent_search",
        },
        search_factory_imp="rero_mef.query:rest_search_factory",
        list_route="/agents/idref/",
        item_route="/agents/idref/<pid(aidref, record_class='rero_mef.agents.idref.api:AgentIdrefRecord'):pid_value>",
        default_media_type="application/json",
        max_result_window=MAX_RESULT_WINDOW,
        error_handlers={},
    ),
    agrero=dict(
        pid_type="agrero",
        pid_minter="agent_rero_id",
        pid_fetcher="agent_rero_id",
        search_class="rero_mef.agents.rero.api:AgentReroSearch",
        indexer_class="rero_mef.agents.rero.api:AgentReroIndexer",
        record_class="rero_mef.agents.rero.api:AgentReroRecord",
        search_index="agents_rero",
        record_serializers={
            "application/json": "rero_mef.agents.serializers:json_agent_response",
        },
        search_serializers={
            "application/json": "rero_mef.agents.serializers:json_agent_search",
        },
        search_factory_imp="rero_mef.query:rest_search_factory",
        list_route="/agents/rero/",
        item_route="/agents/rero/<pid(agrero, record_class='rero_mef.agents.rero.api:AgentReroRecord'):pid_value>",
        default_media_type="application/json",
        max_result_window=MAX_RESULT_WINDOW,
        error_handlers={},
    ),
    comef=dict(
        pid_type="comef",
        pid_minter="concept_mef_id",
        pid_fetcher="concept_mef_id",
        search_class="rero_mef.concepts.mef.api:ConceptMefSearch",
        indexer_class="rero_mef.concepts.mef.api:ConceptMefIndexer",
        record_class="rero_mef.concepts.mef.api:ConceptMefRecord",
        search_index="concepts_mef",
        record_serializers={
            "application/json": "rero_mef.concepts.mef.serializers:json_concept_mef_response",
        },
        search_serializers={
            "application/json": "rero_mef.concepts.mef.serializers:json_concept_mef_search",
        },
        search_factory_imp="rero_mef.query:rest_search_factory",
        list_route="/concepts/mef/",
        item_route="/concepts/mef/<pid(comef, record_class='rero_mef.concepts.mef.api:ConceptMefRecord'):pid_value>",
        default_media_type="application/json",
        max_result_window=MAX_RESULT_WINDOW,
        error_handlers={},
    ),
    corero=dict(
        pid_type="corero",
        pid_minter="concept_rero_id",
        pid_fetcher="concept_rero_id",
        search_class="rero_mef.concepts.rero.api:ConceptReroSearch",
        indexer_class="rero_mef.concepts.rero.api:ConceptReroIndexer",
        record_class="rero_mef.concepts.rero.api:ConceptReroRecord",
        search_index="concepts_rero",
        record_serializers={
            "application/json": "rero_mef.concepts.serializers:json_concept_response",
        },
        search_serializers={
            "application/json": "rero_mef.concepts.serializers:json_concept_search",
        },
        search_factory_imp="rero_mef.query:rest_search_factory",
        list_route="/concepts/rero/",
        item_route=(
            "/concepts/rero/<pid(corero, record_class='rero_mef.concepts.rero.api:ConceptReroRecord'):pid_value>"
        ),
        default_media_type="application/json",
        max_result_window=MAX_RESULT_WINDOW,
        error_handlers={},
    ),
    cidref=dict(
        pid_type="cidref",
        pid_minter="concept_idref_id",
        pid_fetcher="concept_idref_id",
        search_class="rero_mef.concepts.idref.api:ConceptIdrefSearch",
        indexer_class="rero_mef.concepts.idref.api:ConceptIdrefIndexer",
        record_class="rero_mef.concepts.idref.api:ConceptIdrefRecord",
        search_index="concepts_idref",
        record_serializers={
            "application/json": "rero_mef.concepts.serializers"
            ":json_concept_response",
        },
        search_serializers={
            "application/json": "rero_mef.concepts.serializers:json_concept_search",
        },
        search_factory_imp="rero_mef.query:rest_search_factory",
        list_route="/concepts/idref/",
        item_route=(
            "/concepts/idref/<pid(cidref, record_class='rero_mef.concepts.idref.api:ConceptIdrefRecord'):pid_value>"
        ),
        default_media_type="application/json",
        max_result_window=MAX_RESULT_WINDOW,
        error_handlers={},
    ),
    cognd=dict(
        pid_type="cognd",
        pid_minter="concept_gnd_id",
        pid_fetcher="concept_gnd_id",
        search_class="rero_mef.concepts.gnd.api:ConceptGndSearch",
        indexer_class="rero_mef.concepts.gnd.api:ConceptGndIndexer",
        record_class="rero_mef.concepts.gnd.api:ConceptGndRecord",
        search_index="concepts_gnd",
        record_serializers={
            "application/json": "rero_mef.concepts.serializers:json_concept_response",
        },
        search_serializers={
            "application/json": "rero_mef.concepts.serializers:json_concept_search",
        },
        search_factory_imp="rero_mef.query:rest_search_factory",
        list_route="/concepts/gnd/",
        item_route="/concepts/gnd/<pid(cognd, record_class='rero_mef.concepts.gnd.api:ConceptGndRecord'):pid_value>",
        default_media_type="application/json",
        max_result_window=MAX_RESULT_WINDOW,
        error_handlers={},
    ),
    plmef=dict(
        pid_type="plmef",
        pid_minter="place_mef_id",
        pid_fetcher="place_mef_id",
        search_class="rero_mef.places.mef.api:PlaceMefSearch",
        indexer_class="rero_mef.places.mef.api:PlaceMefIndexer",
        record_class="rero_mef.places.mef.api:PlaceMefRecord",
        search_index="places_mef",
        record_serializers={
            "application/json": "rero_mef.places.mef.serializers:json_place_mef_response",
        },
        search_serializers={
            "application/json": "rero_mef.places.mef.serializers:json_place_mef_search",
        },
        search_factory_imp="rero_mef.query:rest_search_factory",
        list_route="/places/mef/",
        item_route="/places/mef/<pid(plmef, record_class='rero_mef.places.mef.api:PlaceMefRecord'):pid_value>",
        default_media_type="application/json",
        max_result_window=MAX_RESULT_WINDOW,
        error_handlers={},
    ),
    pidref=dict(
        pid_type="pidref",
        pid_minter="place_idref_id",
        pid_fetcher="place_idref_id",
        search_class="rero_mef.places.idref.api:PlaceIdrefSearch",
        indexer_class="rero_mef.places.idref.api:PlaceIdrefIndexer",
        record_class="rero_mef.places.idref.api:PlaceIdrefRecord",
        search_index="places_idref",
        record_serializers={
            "application/json": "rero_mef.places.serializers:json_place_response",
        },
        search_serializers={
            "application/json": "rero_mef.places.serializers:json_place_search",
        },
        search_factory_imp="rero_mef.query:rest_search_factory",
        list_route="/places/idref/",
        item_route="/places/idref/<pid(pidref, record_class='rero_mef.places.idref.api:PlaceIdrefRecord'):pid_value>",
        default_media_type="application/json",
        max_result_window=MAX_RESULT_WINDOW,
        error_handlers={},
    ),
    plgnd=dict(
        pid_type="plgnd",
        pid_minter="place_gnd_id",
        pid_fetcher="place_gnd_id",
        search_class="rero_mef.places.gnd.api:PlaceGndSearch",
        indexer_class="rero_mef.places.gnd.api:PlaceGndIndexer",
        record_class="rero_mef.places.gnd.api:PlaceGndRecord",
        search_index="places_gnd",
        record_serializers={
            "application/json": "rero_mef.places.serializers:json_place_response",
        },
        search_serializers={
            "application/json": "rero_mef.places.serializers:json_place_search",
        },
        search_factory_imp="rero_mef.query:rest_search_factory",
        list_route="/places/gnd/",
        item_route="/places/gnd/<pid(plgnd, record_class='rero_mef.places.gnd.api:PlaceGndRecord'):pid_value>",
        default_media_type="application/json",
        max_result_window=MAX_RESULT_WINDOW,
        error_handlers={},
    ),
)

RERO_AGENTS = ["aidref", "aggnd", "agrero"]

RERO_CONCEPTS = ["cidref", "corero", "cognd"]

RERO_PLACES = ["pidref", "plgnd"]

RERO_ENTITIES = RERO_AGENTS + RERO_CONCEPTS + RERO_PLACES

RECORDS_JSON_SCHEMA = {
    "plmef": "/places_mef/mef-place-v0.0.1.json",
    "pidref": "/places_idref/idref-place-v0.0.1.json",
    "plgnd": "/places_gnd/gnd-place-v0.0.1.json",
    "corero": "/concepts_rero/rero-concept-v0.0.1.json",
    "cidref": "/concepts_idref/idref-concept-v0.0.1.json",
    "cognd": "/concepts_gnd/gnd-concept-v0.0.1.json",
    "comef": "/concepts_mef/mef-concept-v0.0.1.json",
    "aggnd": "/agents_gnd/gnd-agent-v0.0.1.json",
    "agrero": "/agents_rero/rero-agent-v0.0.1.json",
    "aidref": "/agents_idref/idref-agent-v0.0.1.json",
    "mef": "/mef/mef-v0.0.1.json",
    "viaf": "/viaf/viaf-v0.0.1.json",
}

RECORDS_REST_FACETS = dict(
    all_mef=dict(
        aggs=dict(
            entity=dict(terms=dict(field="entity", size=3)),
            type=dict(terms=dict(field="type", size=30)),
            source=dict(terms=dict(field="sources", size=30)),
            authorized_access_point=dict(
                terms=dict(field="authorized_access_point", size=30)
            ),
            deleted=dict(filter=dict(exists=dict(field="deleted"))),
            country_associated=dict(
                terms=dict(field="gnd.country_associated", size=30)
            ),
            creation_date=dict(
                date_histogram=dict(
                    field="_created",
                    calendar_interval="day",
                    format="yyyy-MM-dd",
                    order={"_key": "desc"},
                    min_doc_count=1,
                )
            ),
            update_date=dict(
                date_histogram=dict(
                    field="_updated",
                    calendar_interval="day",
                    format="yyyy-MM-dd",
                    order={"_key": "desc"},
                    min_doc_count=1,
                )
            ),
        ),
        filters=dict(
            entity=all_mef_entity_filter(),
            type=terms_filter("type"),
            source=and_terms_filter("sources"),
            authorized_access_point=terms_filter("authorized_access_point"),
            country_associated=terms_filter("gnd.country_associated"),
            deleted=exists_filter("deleted"),
            type_conflict=type_conflict_filter(),
            has_relation=any_relation_pid_filter(),
            rero_double=terms_filter("rero.pid"),
            creation_date=date_range_filter("_created"),
            update_date=date_range_filter("_updated"),
        ),
    ),
    mef=dict(
        aggs=dict(
            type=dict(terms=dict(field="type", size=30)),
            source=dict(terms=dict(field="sources", size=30)),
            authorized_access_point=dict(
                terms=dict(field="authorized_access_point", size=30)
            ),
            deleted=dict(filter=dict(exists=dict(field="deleted"))),
            country_associated=dict(
                terms=dict(field="gnd.country_associated", size=30)
            ),
            creation_date=dict(
                date_histogram=dict(
                    field="_created",
                    calendar_interval="day",
                    format="yyyy-MM-dd",
                    order={"_key": "desc"},
                    min_doc_count=1,
                )
            ),
            update_date=dict(
                date_histogram=dict(
                    field="_updated",
                    calendar_interval="day",
                    format="yyyy-MM-dd",
                    order={"_key": "desc"},
                    min_doc_count=1,
                )
            ),
        ),
        filters=dict(
            type=terms_filter("type"),
            source=and_terms_filter("sources"),
            authorized_access_point=terms_filter("authorized_access_point"),
            country_associated=terms_filter("gnd.country_associated"),
            deleted=exists_filter("deleted"),
            type_conflict=type_conflict_filter(),
            rero_double=terms_filter("rero.pid"),
            creation_date=date_range_filter("_created"),
            update_date=date_range_filter("_updated"),
        ),
    ),
    viaf=dict(aggs=AgentViafRecord.aggregations(), filters=AgentViafRecord.filters()),
    agents_gnd=dict(
        aggs=dict(
            type=dict(terms=dict(field="type", size=30)),
            deleted=dict(filter=dict(exists=dict(field="deleted"))),
            identifiedBy_source=dict(terms=dict(field="identifiedBy.source", size=30)),
        ),
        filters=dict(
            type=terms_filter("type"),
            deleted=exists_filter("deleted"),
            identifiedBy_source=terms_filter("identifiedBy.source"),
        ),
    ),
    agents_idref=dict(
        aggs=dict(
            type=dict(terms=dict(field="type", size=30)),
            deleted=dict(filter=dict(exists=dict(field="deleted"))),
            identifiedBy_source=dict(terms=dict(field="identifiedBy.source", size=30)),
        ),
        filters=dict(
            type=terms_filter("type"),
            deleted=exists_filter("deleted"),
            identifiedBy_source=terms_filter("identifiedBy.source"),
        ),
    ),
    agents_rero=dict(
        aggs=dict(
            type=dict(terms=dict(field="type", size=30)),
            deleted=dict(filter=dict(exists=dict(field="deleted"))),
            identifiedBy_source=dict(terms=dict(field="identifiedBy.source", size=30)),
        ),
        filters=dict(
            type=terms_filter("type"),
            deleted=exists_filter("deleted"),
            identifiedBy_source=terms_filter("identifiedBy.source"),
        ),
    ),
    concepts_mef=dict(
        aggs=dict(
            type=dict(terms=dict(field="type", size=30)),
            source=dict(terms=dict(field="sources", size=30)),
            authorized_access_point=dict(
                terms=dict(field="authorized_access_point", size=30)
            ),
            deleted=dict(filter=dict(exists=dict(field="deleted"))),
            creation_date=dict(
                date_histogram=dict(
                    field="_created",
                    calendar_interval="day",
                    format="yyyy-MM-dd",
                    order={"_key": "desc"},
                    min_doc_count=1,
                )
            ),
            update_date=dict(
                date_histogram=dict(
                    field="_updated",
                    calendar_interval="day",
                    format="yyyy-MM-dd",
                    order={"_key": "desc"},
                    min_doc_count=1,
                )
            ),
        ),
        filters=dict(
            type=terms_filter("type"),
            source=and_terms_filter("sources"),
            authorized_access_point=terms_filter("authorized_access_point"),
            deleted=exists_filter("deleted"),
            type_conflict=type_conflict_filter(),
            has_relation=any_relation_pid_filter(),
            rero_double=terms_filter("rero.pid"),
            creation_date=date_range_filter("_created"),
            update_date=date_range_filter("_updated"),
        ),
    ),
    concepts_rero=dict(
        aggs=dict(
            type=dict(terms=dict(field="type", size=30)),
            classification=dict(terms=dict(field="classification.name", size=30)),
            classificationPortion=dict(
                terms=dict(field="classification.classificationPortion", size=30)
            ),
            deleted=dict(filter=dict(exists=dict(field="deleted"))),
            identifiedBy_source=dict(terms=dict(field="identifiedBy.source", size=30)),
            association_identifier=dict(
                terms=dict(field="_association_identifier", size=30)
            ),
        ),
        filters=dict(
            type=terms_filter("type"),
            classification=terms_filter("classification.name"),
            classificationPortion=terms_filter("classification.classificationPortion"),
            deleted=exists_filter("deleted"),
            identifiedBy_source=terms_filter("identifiedBy.source"),
            association_identifier=terms_filter("_association_identifier"),
        ),
    ),
    concepts_idref=dict(
        aggs=dict(
            type=dict(terms=dict(field="type", size=30)),
            classification=dict(terms=dict(field="classification.name", size=30)),
            classificationPortion=dict(
                terms=dict(field="classification.classificationPortion", size=30)
            ),
            deleted=dict(filter=dict(exists=dict(field="deleted"))),
            identifiedBy_source=dict(terms=dict(field="identifiedBy.source", size=30)),
            association_identifier=dict(
                terms=dict(field="_association_identifier", size=30)
            ),
        ),
        filters=dict(
            type=terms_filter("type"),
            classification=terms_filter("classification.name"),
            classificationPortion=terms_filter("classification.classificationPortion"),
            deleted=exists_filter("deleted"),
            identifiedBy_source=terms_filter("identifiedBy.source"),
            association_identifier=terms_filter("_association_identifier"),
        ),
    ),
    concepts_gnd=dict(
        aggs=dict(
            type=dict(terms=dict(field="type", size=30)),
            classification=dict(terms=dict(field="classification.name", size=30)),
            classificationPortion=dict(
                terms=dict(field="classification.classificationPortion", size=30)
            ),
            deleted=dict(filter=dict(exists=dict(field="deleted"))),
            identifiedBy_source=dict(terms=dict(field="identifiedBy.source", size=30)),
            association_identifier=dict(
                terms=dict(field="_association_identifier", size=30)
            ),
        ),
        filters=dict(
            type=terms_filter("type"),
            classification=terms_filter("classification.name"),
            classificationPortion=terms_filter("classification.classificationPortion"),
            deleted=exists_filter("deleted"),
            identifiedBy_source=terms_filter("identifiedBy.source"),
            association_identifier=terms_filter("_association_identifier"),
        ),
    ),
    places_mef=dict(
        aggs=dict(
            type=dict(terms=dict(field="type", size=30)),
            source=dict(terms=dict(field="sources", size=30)),
            authorized_access_point=dict(
                terms=dict(field="authorized_access_point", size=30)
            ),
            deleted=dict(filter=dict(exists=dict(field="deleted"))),
            creation_date=dict(
                date_histogram=dict(
                    field="_created",
                    calendar_interval="day",
                    format="yyyy-MM-dd",
                    order={"_key": "desc"},
                    min_doc_count=1,
                )
            ),
            update_date=dict(
                date_histogram=dict(
                    field="_updated",
                    calendar_interval="day",
                    format="yyyy-MM-dd",
                    order={"_key": "desc"},
                    min_doc_count=1,
                )
            ),
        ),
        filters=dict(
            type=terms_filter("type"),
            source=and_terms_filter("sources"),
            authorized_access_point=terms_filter("authorized_access_point"),
            deleted=exists_filter("deleted"),
            type_conflict=type_conflict_filter(),
            has_relation=any_relation_pid_filter(),
            creation_date=date_range_filter("_created"),
            update_date=date_range_filter("_updated"),
        ),
    ),
    places_idref=dict(
        aggs=dict(
            type=dict(terms=dict(field="type", size=30)),
            classification=dict(terms=dict(field="classification.name", size=30)),
            classificationPortion=dict(
                terms=dict(field="classification.classificationPortion", size=30)
            ),
            deleted=dict(filter=dict(exists=dict(field="deleted"))),
            identifiedBy_source=dict(terms=dict(field="identifiedBy.source", size=30)),
            association_identifier=dict(
                terms=dict(field="_association_identifier", size=30)
            ),
        ),
        filters=dict(
            type=terms_filter("type"),
            classification=terms_filter("classification.name"),
            classificationPortion=terms_filter("classification.classificationPortion"),
            deleted=exists_filter("deleted"),
            identifiedBy_source=terms_filter("identifiedBy.source"),
            association_identifier=terms_filter("_association_identifier"),
        ),
    ),
    places_gnd=dict(
        aggs=dict(
            type=dict(terms=dict(field="type", size=30)),
            classification=dict(terms=dict(field="classification.name", size=30)),
            classificationPortion=dict(
                terms=dict(field="classification.classificationPortion", size=30)
            ),
            deleted=dict(filter=dict(exists=dict(field="deleted"))),
            identifiedBy_source=dict(terms=dict(field="identifiedBy.source", size=30)),
            association_identifier=dict(
                terms=dict(field="_association_identifier", size=30)
            ),
        ),
        filters=dict(
            type=terms_filter("type"),
            classification=terms_filter("classification.name"),
            classificationPortion=terms_filter("classification.classificationPortion"),
            deleted=exists_filter("deleted"),
            identifiedBy_source=terms_filter("identifiedBy.source"),
            association_identifier=terms_filter("_association_identifier"),
        ),
    ),
)

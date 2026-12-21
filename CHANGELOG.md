# Changelog

<!-- version list -->

## v2.0.2 (2026-12-21)

### Bug Fixes

- **agents**: Keep a VIAF cluster in one MEF record
  ([`16d36c1`](https://github.com/rero/rero-mef/commit/16d36c1c5d045165bd9f579722d8456a9d679af9))

- **agents**: Refresh the oldest VIAF records first
  ([`337c1ea`](https://github.com/rero/rero-mef/commit/337c1ea947bb4ee7cc5a7f9cf7f3da9f55d76840))

- **harvest**: Report failures and hide the token
  ([`0912e33`](https://github.com/rero/rero-mef/commit/0912e330645330525909de0562449be5d8c25c12))

- **harvest**: Revive records delivered live again
  ([`0fc51a2`](https://github.com/rero/rero-mef/commit/0fc51a28271cc0d7bdf8ea49851eb877fa5aa258))

- **mef**: Give entities without a MEF record one
  ([`daca414`](https://github.com/rero/rero-mef/commit/daca41451e51b223c0c10dbfd05f0eb36e09e348))

- **mef**: Reopen a dead pooled broker connection
  ([`1aa09a1`](https://github.com/rero/rero-mef/commit/1aa09a18df2081a43efa0d937ad1f3189f71bf92))

- **mef**: Repair stale type conflict flags
  ([`4b1534f`](https://github.com/rero/rero-mef/commit/4b1534f310bad77762a90c1ac30f6cbfb4a31e0d))

- **mef**: Set the all_mef alias only from the CLI
  ([`1b8c587`](https://github.com/rero/rero-mef/commit/1b8c587c495d3cbe1add7f266abacfbd7cfb2ccf))

- **oaiharvester**: Exit non-zero when a harvest fails
  ([`9f03a4d`](https://github.com/rero/rero-mef/commit/9f03a4ddd47c238cb1ec620f71b954eab15f5707))

- **tests**: Ignore .env
  ([`2088b6a`](https://github.com/rero/rero-mef/commit/2088b6a97357c9d11b7dc84ad8e74c5ecb7afc39))

### Build System

- **deps**: Bump dnspython to 2.9.2
  ([`d4666e6`](https://github.com/rero/rero-mef/commit/d4666e6c8397f012b5a88e8f1028012a4dc8aaa0))

- **docker**: Drop Dockerfile.base
  ([`0e76984`](https://github.com/rero/rero-mef/commit/0e76984247f181a4dc1e7b030f2ac9e1ab76d330))

- **docker**: Simplify the compose setup
  ([`db69309`](https://github.com/rero/rero-mef/commit/db69309c469f4a69386caeb21392938b715dbf79))

- **docker**: Use PostgreSQL 17 for development
  ([`75790cf`](https://github.com/rero/rero-mef/commit/75790cf4eb07aeafb721a16215afb7b80f0c6580))

### Chores

- **deps**: Upgrade locked dependencies
  ([`026a964`](https://github.com/rero/rero-mef/commit/026a9642867bbc73681c2661653b4c47547e0350))

- **deps**: Upgrade locked dependencies
  ([`d457ebd`](https://github.com/rero/rero-mef/commit/d457ebde4e0f6eae5c15cebfa797f36371076181))

- **docker**: Remove the unused full compose file
  ([`a076f88`](https://github.com/rero/rero-mef/commit/a076f8809e6bf600e784907dabe90626d2a32530))

- **infra**: Migrate from Elasticsearch to OpenSearch
  ([`daee419`](https://github.com/rero/rero-mef/commit/daee41929e3245bc23698e9fb106d7beaa1f56d8))

### Continuous Integration

- Bump actions/create-github-app-token from 3.2.0 to 3.4.0
  ([`6dab660`](https://github.com/rero/rero-mef/commit/6dab6607720a82b20eb5ab0ad752966dd866c47b))

- Bump astral-sh/setup-uv from 10.0.1 to 10.4.0
  ([`d42e06b`](https://github.com/rero/rero-mef/commit/d42e06b53037be12e946834d31c0b8a58bf8413d))

- Split dev and deploy tests
  ([`b9086f3`](https://github.com/rero/rero-mef/commit/b9086f326146a214f4860d239e71cca46fb292ce))

### Performance Improvements

- **mef**: Count the records without sorting them
  ([`bc44442`](https://github.com/rero/rero-mef/commit/bc44442d5d82788945e9fced3cafae8424e59ee8))

- **mef**: Speed up the multiple MEF detection
  ([`912eb3d`](https://github.com/rero/rero-mef/commit/912eb3d071f1b7208dd1310d80688bd9e1a2d893))

### Refactoring

- Use the invenio-search engine facade
  ([`9e356a3`](https://github.com/rero/rero-mef/commit/9e356a3b1632405e902cb4a213930ac87ada08ec))

### Testing

- **mef**: Close the connection after publishing
  ([`52f38ec`](https://github.com/rero/rero-mef/commit/52f38ecdc031f4455fe567e264499cdf4c71e515))

- **monitoring**: Import at the top of the module
  ([`3f20d05`](https://github.com/rero/rero-mef/commit/3f20d05efa46383ad28809a3bd89326bb6f34fd7))


## v2.0.1 (2026-11-03)

### Bug Fixes

- **mef**: Serve the schemas with their references
  ([`e2cd1b1`](https://github.com/rero/rero-mef/commit/e2cd1b173a6dc9894247a6e566aa586d0ab923cf))


## v2.0.0 (2026-11-03)

### Bug Fixes

- **docker**: Drop the forwarding headers to the UI
  ([`6b45a43`](https://github.com/rero/rero-mef/commit/6b45a437604598f8f8ab01b65903c6fe75857bcd))

- **docker**: Right-size uWSGI and nginx upstream
  ([`e119057`](https://github.com/rero/rero-mef/commit/e1190578f5ba6d9af8f1b00c0c95a16433785bfd))

- **mef**: Load the extension in the REST API
  ([`5ab56b4`](https://github.com/rero/rero-mef/commit/5ab56b494b8619d8c32a9c6cb289a3b15d0b1b77))

- **mef**: Refuse requests the API cannot answer
  ([`2229927`](https://github.com/rero/rero-mef/commit/2229927769d8667e0fda5584847722b33abd4987))

- **scripts**: Repair stale links after sample load
  ([`022a756`](https://github.com/rero/rero-mef/commit/022a75623a0464a9ec0e14a65c496393588f872e))

### Build System

- **deps**: Take invenio-oaiharvester from PyPI
  ([`8366445`](https://github.com/rero/rero-mef/commit/8366445eba3baab74d77f0fe09d68b63e5488dd4))

- **docker**: Keep local dumps out of the image
  ([`5567318`](https://github.com/rero/rero-mef/commit/5567318de5f5b0e935cdc052e6376d83cd85dd6f))

- **docker**: Serve the REST API with Granian
  ([`a57a006`](https://github.com/rero/rero-mef/commit/a57a0065635647d61ffc143a3bb995a768bbf45a))

### Chores

- **deps**: Match pip-audit exceptions to report
  ([`a78258f`](https://github.com/rero/rero-mef/commit/a78258f2eeface815d69ca38858219408c80068c))

- **deps**: Upgrade locked dependencies
  ([`903e465`](https://github.com/rero/rero-mef/commit/903e46530a26f5638e60f6628f16ef13835b9d3e))

### Code Style

- Indent the JSON files as check_json expects
  ([`e41f43e`](https://github.com/rero/rero-mef/commit/e41f43e6005a712fa3fbf997981277a9baa93c45))

### Features

- **marctojson**: Keep concept and place ids
  ([`5dcb378`](https://github.com/rero/rero-mef/commit/5dcb378309a5039b657f1cd8bb343bb47e4db1a0))

- **mef**: Expose the version in the REST API
  ([`9a78b5d`](https://github.com/rero/rero-mef/commit/9a78b5deb0fb77cdcce29b48f97553473af83950))

- **scripts**: Serve the user interface locally
  ([`2abbd1d`](https://github.com/rero/rero-mef/commit/2abbd1d4dfb9d92a558d8d0a6a02aeb1ae8b7d54))

### Refactoring

- Hand the user interface to rero-mef-ui
  ([`2ed71d7`](https://github.com/rero/rero-mef/commit/2ed71d787f7fda74b68b2f62f40c8bde9115a6d9))


## v1.1.2 (2026-10-18)

### Bug Fixes

- **mef**: Stop deleted records from linking
  ([`5c531c2`](https://github.com/rero/rero-mef/commit/5c531c2d0521620a0b9513f81cc53841714bc4d3))


## v1.1.1 (2026-10-12)

### Bug Fixes

- **agents**: Drop the dead data.rero.ch links
  ([`92b72aa`](https://github.com/rero/rero-mef/commit/92b72aa6967156f9a5053f514a6186d4810e21cd))

- **harvest**: Keep lastrun when a harvest fails
  ([`7fe6d8f`](https://github.com/rero/rero-mef/commit/7fe6d8fec4e180bed57d096ebeb71037be2df7f2))

### Chores

- **deps**: Upgrade locked dependencies
  ([`70d0a21`](https://github.com/rero/rero-mef/commit/70d0a21e16b4f0797af699c5345a3a4ef397753f))


## v1.1.0 (2026-10-06)

### Bug Fixes

- Update invenio-cache and adapt variables
  ([`4087551`](https://github.com/rero/rero-mef/commit/4087551896a800e8048a4e543e837c8c8656edbd))

- **certificates**: Generate instead of versioning
  ([`c80be9c`](https://github.com/rero/rero-mef/commit/c80be9cadbdea776cf13e2490954694d59b31587))

- **harvest**: Delete what the source no longer names
  ([`1544b2b`](https://github.com/rero/rero-mef/commit/1544b2ba32bf9152e24f840a6d8e4726f2ba1027))

- **mef**: Keep one MEF record per entity
  ([`16c432e`](https://github.com/rero/rero-mef/commit/16c432eb8232d716ec6a4da25b8bdfc3d9014713))

- **tests**: Keep a run on the stack the tests serve
  ([`b1d4349`](https://github.com/rero/rero-mef/commit/b1d4349c619f9c1d8e1f6d5ee8fa5236a30f0e00))

### Build System

- **deps**: Run python-semantic-release through uvx
  ([`c2046f7`](https://github.com/rero/rero-mef/commit/c2046f71d32119931f06b6114a20eec6155e979f))

- **docker**: Set LANG to C.UTF-8
  ([`2310461`](https://github.com/rero/rero-mef/commit/23104616cc75dcb1162855b1a0bf4beed6c670e7))

### Chores

- **deps**: Upgrade locked dependencies
  ([`60b4b0a`](https://github.com/rero/rero-mef/commit/60b4b0a242526065ee0ed3940280840c5f2c2e4d))

- **deps**: Upgrade locked dependencies
  ([`c8546a4`](https://github.com/rero/rero-mef/commit/c8546a4023eeb09bb955df8885e727ded2d57127))

- **docker**: Remove the unused postgres image
  ([`108fe18`](https://github.com/rero/rero-mef/commit/108fe18732abdffd73ea0c88616875d44e27e525))

### Code Style

- **ruff**: Set line-length to 120 and reformat
  ([`7a54ff3`](https://github.com/rero/rero-mef/commit/7a54ff3420bd17c7c9850e63a79b6bfb96b08640))

### Continuous Integration

- Bump astral-sh/setup-uv from 10.0.0 to 10.0.1
  ([`896f42d`](https://github.com/rero/rero-mef/commit/896f42d05925d0af537c1295ef30b0fda3418ced))

- Bump pinned action digests
  ([`c7b50de`](https://github.com/rero/rero-mef/commit/c7b50de755b9f08aea302e05038f996d49bc6a09))

### Documentation

- Add Claude commit and review capabilities
  ([`c523c95`](https://github.com/rero/rero-mef/commit/c523c9568b225b1db3fb3da0a280a415f5ca4e91))

- Keep only non-derivable rules in CLAUDE.md
  ([`ecee438`](https://github.com/rero/rero-mef/commit/ecee43891d9f086e5754b8ef1a4634dc741f6b43))

### Features

- **concepts**: Link on the normalised BNF number
  ([`eb699ff`](https://github.com/rero/rero-mef/commit/eb699ff526e30f93696e10a0994ecfa8c98a7be6))

- **concepts**: Rebuild the concept MEF records
  ([`7220b5d`](https://github.com/rero/rero-mef/commit/7220b5d16e9fde5cab6d1f07d2f02cacee98341d))

### Performance Improvements

- **docker**: Speed up the dev and test stack
  ([`2d91fe3`](https://github.com/rero/rero-mef/commit/2d91fe30fe03b8aeb4b78c2a461e9586489a9686))

- **setup**: Group the commands into batches
  ([`b7d8382`](https://github.com/rero/rero-mef/commit/b7d83823b48c5ba42aae3f18567ca583ec8b67d5))

### Refactoring

- **lint**: Clear new ruff 0.16 findings
  ([`f935559`](https://github.com/rero/rero-mef/commit/f9355590fffe2e32a242c5cb2308e52f2a97372d))

- **scripts**: Source the shared message helpers
  ([`9a31de6`](https://github.com/rero/rero-mef/commit/9a31de6ad12c253e86b169687c80cfa8e6b248bb))


## v1.0.5 (2026-07-14)

### Bug Fixes

- **mef**: Sort relevance descending, not ascending
  ([`a6b3490`](https://github.com/rero/rero-mef/commit/a6b349066020713bdcaa5527159e4da996918eef))


## v1.0.4 (2026-07-13)

### Refactoring

- **mef**: Dedupe MEF helpers, restore UI redirect nav links
  ([`d0003fb`](https://github.com/rero/rero-mef/commit/d0003fb8302aed036f3cca82de7113f969b00c68))


## v1.0.3 (2026-07-09)

### Bug Fixes

- **mef**: Resolve redirects via any linked source, not just one
  ([`c254dc4`](https://github.com/rero/rero-mef/commit/c254dc41b6ba88803b7b7c73a404e1e05e87c61c))


## v1.0.2 (2026-07-07)

### Bug Fixes

- **extensions**: Handle dangling $ref in DeletedStateExtension
  ([`572c69c`](https://github.com/rero/rero-mef/commit/572c69c657c88af2064deaa8217163a6a50249e2))

### Build System

- Remove upper pin for invenio-search-ui
  ([`dff0315`](https://github.com/rero/rero-mef/commit/dff0315395589b50472075fdce94420c54c6322a))


## v1.0.1 (2026-06-22)

### Continuous Integration

- **release**: Bump version.py on release and pin invenio-search-ui
  ([`72cd91e`](https://github.com/rero/rero-mef/commit/72cd91eaa1e1690d8656ac1b6bf6fb0a251b9fab))


## v1.0.0 (2026-06-22)

### Bug Fixes

- **ES mappings**: Adds relation_pid
  ([`f66239f`](https://github.com/rero/rero-mef/commit/f66239fc495ac3c3d0490cfe6a79e6d8cb05fdf0))

- **monitoring**: Apply time_delta cutoff consistently to ES and DB queries
  ([`6aff798`](https://github.com/rero/rero-mef/commit/6aff798cc5438ec9bc984687c11060ff8d78fe86))

### Chores

- Convert docs to markdown and clean up files
  ([`9b291a0`](https://github.com/rero/rero-mef/commit/9b291a0e3a60d5abd5d3ebfe66fe8e951a5efd88))

- **deps**: Update dependencies
  ([`843652b`](https://github.com/rero/rero-mef/commit/843652bc636a37b3cb54022e6efd51d420b9b979))

- **deps**: Update uv.lock dependency pins
  ([`bfba72f`](https://github.com/rero/rero-mef/commit/bfba72f2cb9f6a9ccc1edd89184be3af4d01f522))

- **deps**: Upgrade to Python 3.14
  ([`5bf6dfd`](https://github.com/rero/rero-mef/commit/5bf6dfdb6abc5b1375204dd3057d1a4aa0894a73))

### Code Style

- Replace verbose license headers with SPDX tags
  ([`32a6c6b`](https://github.com/rero/rero-mef/commit/32a6c6b34c8bed615d261ccb4631e6db8b9de51d))

### Continuous Integration

- Add automatic release workflow
  ([`b332e86`](https://github.com/rero/rero-mef/commit/b332e86369ba8d11763bcfbf31f3122a163cba52))

- Bump actions/checkout from 6.0.3 to 7.0.0
  ([`4d5b5a3`](https://github.com/rero/rero-mef/commit/4d5b5a39cab79627111f24110e13658871787a6b))

- Bump actions/setup-node from 6.3.0 to 6.4.0
  ([`4f820e7`](https://github.com/rero/rero-mef/commit/4f820e7082bff993edca19a2e78f108726886309))

### Features

- **docs**: Comprehensive docstring updates and improvements
  ([`8ceac7a`](https://github.com/rero/rero-mef/commit/8ceac7a90a5d2924ef781652e59cbff556b63665))

- **extensions**: Add record extensions package
  ([`017580c`](https://github.com/rero/rero-mef/commit/017580c65a37f3ee34721a517cfbf9b86bd4abaf))

- **ui**: Add MEF search and preview views
  ([`850ee18`](https://github.com/rero/rero-mef/commit/850ee1836f6b081fb1c3e0df265330995ff152c2))

- **VIAF**: Add cluster refresh pipeline
  ([`58184d0`](https://github.com/rero/rero-mef/commit/58184d0ebf4e07e075cdffb76a731c0526aaa985))


## [v0.17.0](https://github.com/rero/rero-mef/tree/v0.17.0) (2025-11-06)

[Full Changelog](https://github.com/rero/rero-mef/compare/v0.16.2...v0.17.0)

**Enhancements:**

- feat(dev): add uv and ruff [#192](https://github.com/rero/rero-mef/pull/192) (by @PascalRepond)

**Changes:**

- chore: update dependencies [#188](https://github.com/rero/rero-mef/pull/188) (by @rerowep)
- chore: update dependencies and auto-assign PRs [#193](https://github.com/rero/rero-mef/pull/193) (by @PascalRepond)

## [v0.16.2](https://github.com/rero/rero-mef/tree/v0.16.2) (2025-05-01)

[Full Changelog](https://github.com/rero/rero-mef/compare/v0.16.1...v0.16.2)

**Enhancements:**

- concepts: MEF creation for one exact match [\#184](https://github.com/rero/rero-mef/pull/184) (by @rerowep)

**Other changes:**

- invenio: new version [\#180](https://github.com/rero/rero-mef/pull/180) (by @rerowep)
- chore: update dependencies [\#179](https://github.com/rero/rero-mef/pull/179) (by @rerowep)

## [v0.16.1](https://github.com/rero/rero-mef/tree/v0.16.1) (2024-11-21)

[Full Changelog](https://github.com/rero/rero-mef/compare/v0.16.0...v0.16.1)

**Fixes:**

- places, concepts: correct MEF creations/updates [\#175](https://github.com/rero/rero-mef/pull/175) (by @rerowep)
- places, concepts: GND closeMatch corrections [\#174](https://github.com/rero/rero-mef/pull/174) (by @rerowep)

## [v0.16.0](https://github.com/rero/rero-mef/tree/v0.16.0) (2024-10-29)

[Full Changelog](https://github.com/rero/rero-mef/compare/v0.15.0...v0.16.0)

**New features:**

- concepts: Add GND [\#170](https://github.com/rero/rero-mef/pull/170) (by @rerowep)
- places: add GND [\#169](https://github.com/rero/rero-mef/pull/169) (by @rerowep)

**Enhancements:**

- agents concepts places: add other identifiers [\#167](https://github.com/rero/rero-mef/pull/167) (by @rerowep)

## [v0.15.0](https://github.com/rero/rero-mef/tree/v0.15.0) (2024-06-13)

[Full Changelog](https://github.com/rero/rero-mef/compare/v0.14.0...v0.15.0)

**Enhancements:**

- agent: remove bf:Agent [\#158](https://github.com/rero/rero-mef/pull/158) (by @rerowep)

**Fixes:**

- mef: corrects deleted [\#162](https://github.com/rero/rero-mef/pull/162) (by @rerowep)
- concepts: correct type [\#161](https://github.com/rero/rero-mef/pull/161) (by @rerowep)
- api: fix sources filter [\#149](https://github.com/rero/rero-mef/pull/149) (by @rerowep)

**Other changes:**

- pytest use black [\#164](https://github.com/rero/rero-mef/pull/164) (by @rerowep)
- dependencies: fix security issues [\#163](https://github.com/rero/rero-mef/pull/163) (by @rerowep)
- dependencies: fix security issues [\#157](https://github.com/rero/rero-mef/pull/157) (by @rerowep)
- dependencies: fix security issues [\#154](https://github.com/rero/rero-mef/pull/154) (by @rerowep)

## [v0.14.0](https://github.com/rero/rero-mef/tree/v0.14.0) (2023-09-06)

[Full Changelog](https://github.com/rero/rero-mef/compare/v0.12.0...v0.14.0)

**New features:**

- places: new resource bf:Place [\#145](https://github.com/rero/rero-mef/pull/145) (by @rerowep)
- concepts: Add bf:Temporal [\#140](https://github.com/rero/rero-mef/pull/140) (by @rerowep)

**Enhancements:**

- chore: update services on home page [\#144](https://github.com/rero/rero-mef/pull/144) (by @Garfield-fr)

**Fixes:**

- fix: logo on header [\#146](https://github.com/rero/rero-mef/pull/146) (by @Garfield-fr)
- viaf: fix update [\#143](https://github.com/rero/rero-mef/pull/143) (by @rerowep)
- indexer: fix bulk indexing [\#139](https://github.com/rero/rero-mef/pull/139) (by @rerowep)
- concept: change bf:Concept to bf:Topic [\#138](https://github.com/rero/rero-mef/pull/138) (by @rerowep)

## [v0.12.0](https://github.com/rero/rero-mef/tree/v0.12.0) (2023-07-25)

[Full Changelog](https://github.com/rero/rero-mef/compare/v0.11.0...v0.12.0)

**Enhancements:**

- contributions concepts: type and identifiedBy [\#131](https://github.com/rero/rero-mef/pull/131) (by @rerowep)
- concepts: unified pid [\#132](https://github.com/rero/rero-mef/pull/132) (by @rerowep)
- VIAF: add sources [\#123](https://github.com/rero/rero-mef/pull/123) (by @rerowep)

**Fixes:**

- VIAF: fixes [\#136](https://github.com/rero/rero-mef/pull/136) (by @rerowep)
- dependencies: fix security issues [\#130](https://github.com/rero/rero-mef/pull/130) (by @rerowep)
- concepts: fix MEF links [\#133](https://github.com/rero/rero-mef/pull/133) (by @rerowep)

## [v0.11.0](https://github.com/rero/rero-mef/tree/v0.11.0) (2023-03-16)

[Full Changelog](https://github.com/rero/rero-mef/compare/v0.10.0...v0.11.0)

**Changes:**

- agents GND: Get online record by SRU [\#124](https://github.com/rero/rero-mef/pull/124) (by @rerowep)
- agents: fix MEF and VIAF [\#117](https://github.com/rero/rero-mef/pull/117) (by @rerowep)
- agents: fix gnd person [\#121](https://github.com/rero/rero-mef/pull/121) (by @rerowep)
- dependencies: update the dependencies lock file [\#115](https://github.com/rero/rero-mef/pull/115) (by @rerowep)
- MEF: fix get updated [\#119](https://github.com/rero/rero-mef/pull/119) (by @rerowep)
- fix dnb redirect to [\#116](https://github.com/rero/rero-mef/pull/116) (by @rerowep)
- dependencies: update the dependencies lock file [\#109](https://github.com/rero/rero-mef/pull/109) (by @rerowep)
- agents, concepts: better changed api [\#114](https://github.com/rero/rero-mef/pull/114) (by @rerowep)
- cli : fix wait_empty_tasks [\#112](https://github.com/rero/rero-mef/pull/112) (by @rerowep)
- dojson: fix error logging [\#111](https://github.com/rero/rero-mef/pull/111) (by @rerowep)
- idref: fix agent IdRef redirection [\#110](https://github.com/rero/rero-mef/pull/110) (by @rerowep)

## [v0.10.0](https://github.com/rero/rero-mef/tree/v0.10.0) (2022-09-19)

[Full Changelog](https://github.com/rero/rero-mef/compare/v0.9.0...v0.10.0)

**Merged pull requests:**

- agents: better create_mef_and_agents [\#107](https://github.com/rero/rero-mef/pull/107) (by @rerowep)
- api: fix updated [\#106](https://github.com/rero/rero-mef/pull/106) (by @rerowep)
- MEF: REST API latest and updated [\#105](https://github.com/rero/rero-mef/pull/105) (by @rerowep)
- concepts: add idref [\#96](https://github.com/rero/rero-mef/pull/96) (by @rerowep)
- dependencies: update the dependencies lock file [\#104](https://github.com/rero/rero-mef/pull/104) (by @rerowep)
- indexer: better code [\#87](https://github.com/rero/rero-mef/pull/87) (by @rerowep)
- dependencies: update the dependencies lock file [\#95](https://github.com/rero/rero-mef/pull/95) (by @rerowep)
- entities: save old date if deleted [\#101](https://github.com/rero/rero-mef/pull/101) (by @rerowep)
- various: better UTC times [\#102](https://github.com/rero/rero-mef/pull/102) (by @rerowep)
- monitoring: varius changes [\#99](https://github.com/rero/rero-mef/pull/99) (by @rerowep)
- concepts: fix create_mef [\#98](https://github.com/rero/rero-mef/pull/98) (by @rerowep)
- tests: add record fixtures [\#100](https://github.com/rero/rero-mef/pull/100) (by @jma)
- alembic: inital branch [\#97](https://github.com/rero/rero-mef/pull/97) (by @rerowep)
- mef: reindex during entities reindexing [\#90](https://github.com/rero/rero-mef/pull/90) (by @rerowep)
- dojson: fix parentheses with spaces [\#93](https://github.com/rero/rero-mef/pull/93) (by @rerowep)
- tests: fix pytest-invenio>1.4.11 [\#94](https://github.com/rero/rero-mef/pull/94) (by @rerowep)
- templates: update footer and front page links [\#92](https://github.com/rero/rero-mef/pull/92) (by @PascalRepond)
- dojson: fix script code [\#89](https://github.com/rero/rero-mef/pull/89) (by @rerowep)

## [v0.9.0](https://github.com/rero/rero-mef/tree/v0.9.0) (2022-06-14)

[Full Changelog](https://github.com/rero/rero-mef/compare/v0.8.0...v0.9.0)

- Fix handling of agents that have been deleted from source [\#79](https://github.com/rero/rero-mef/pull/79)
and [\#84](https://github.com/rero/rero-mef/pull/84) (by @rerowep)
- Fix authorized access points [\#83](https://github.com/rero/rero-mef/pull/83) (by @rerowep)
- Update dependencies [\#82](https://github.com/rero/rero-mef/pull/82) (by @rerowep)
- Upgrade Poetry to `>=1.1.0` [\#78](https://github.com/rero/rero-mef/pull/78) (by @rerowep)

## [v0.8.0](https://github.com/rero/rero-mef/tree/v0.8.0) (2022-02-08)

[Full Changelog](https://github.com/rero/rero-mef/compare/v0.7.0...v0.8.0)

**Merged pull requests:**

- security: Add configuration. [\#75](https://github.com/rero/rero-mef/pull/75) ([rerowep](https://github.com/rerowep))
- dependencies: update the dependencies lock file [\#74](https://github.com/rero/rero-mef/pull/74) ([rerowep](https://github.com/rerowep))
- agent GND: fix selection for organisation/person [\#72](https://github.com/rero/rero-mef/pull/72) ([rerowep](https://github.com/rerowep))
- indexer: update mapping [\#70](https://github.com/rero/rero-mef/pull/70) ([rerowep](https://github.com/rerowep))
- concepts: add MEF [\#69](https://github.com/rero/rero-mef/pull/69) ([rerowep](https://github.com/rerowep))
- agents: improve the CLI [\#68](https://github.com/rero/rero-mef/pull/68) ([rerowep](https://github.com/rerowep))
- records: rename classes [\#67](https://github.com/rero/rero-mef/pull/67) ([rerowep](https://github.com/rerowep))
- harvester: use MyOAIItemIterator [\#66](https://github.com/rero/rero-mef/pull/66) ([rerowep](https://github.com/rerowep))
- global: update dependencies & several improvements [\#65](https://github.com/rero/rero-mef/pull/65) ([rerowep](https://github.com/rerowep))

## [v0.7.0](https://github.com/rero/rero-mef/tree/v0.7.0) (2021-04-22)

[Full Changelog](https://github.com/rero/rero-mef/compare/v0.6.0...v0.7.0)

**Fixed bugs:**

- several: improves several things [\#63](https://github.com/rero/rero-mef/pull/63) ([rerowep](https://github.com/rerowep))

**Closed issues:**

- Is the license the one we want? [\#45](https://github.com/rero/rero-mef/issues/45)

**Merged pull requests:**

- release: v0.7.0 [\#64](https://github.com/rero/rero-mef/pull/64) ([iGormilhit](https://github.com/iGormilhit))
- oai: harvesting [\#60](https://github.com/rero/rero-mef/pull/60) ([rerowep](https://github.com/rerowep))
- dependencies: upgrade invenio to version 3.4 [\#57](https://github.com/rero/rero-mef/pull/57) ([rerowep](https://github.com/rerowep))
- license: move from GPLv2 to AGPLv3 [\#56](https://github.com/rero/rero-mef/pull/56) ([rerowep](https://github.com/rerowep))

## [v0.6.0](https://github.com/rero/rero-mef/tree/v0.6.0) (2021-04-21)

[Full Changelog](https://github.com/rero/rero-mef/compare/v0.5.0...v0.6.0)

**Closed issues:**

- Is the license the one we want? [\#36](https://github.com/rero/rero-mef/issues/36)

**Merged pull requests:**

- release: v0.6.0 [\#49](https://github.com/rero/rero-mef/pull/49) ([iGormilhit](https://github.com/iGormilhit))
- dependencies: upgrade invenio to 3.4 [\#43](https://github.com/rero/rero-mef/pull/43) ([rerowep](https://github.com/rerowep))
- license: move from GPLv2 to AGPLv3 [\#42](https://github.com/rero/rero-mef/pull/42) ([rerowep](https://github.com/rerowep))

## [v0.5.0](https://github.com/rero/rero-mef/tree/v0.5.0) (2020-12-18)

[Full Changelog](https://github.com/rero/rero-mef/compare/v0.1.0a1...v0.5.0)

**Closed issues:**

- Initial Update [\#35](https://github.com/rero/rero-mef/issues/35)
- Broken links on homepage [\#28](https://github.com/rero/rero-mef/issues/28)

**Merged pull requests:**

- release: v0.5.0 [\#41](https://github.com/rero/rero-mef/pull/41) ([iGormilhit](https://github.com/iGormilhit))
- oai harvesting [\#40](https://github.com/rero/rero-mef/pull/40) ([rerowep](https://github.com/rerowep))

## [v0.1.0a1](https://github.com/rero/rero-mef/tree/v0.1.0a1) (2019-05-27)

[Full Changelog](https://github.com/rero/rero-mef/compare/072714c4e83bd2c6bafca45d87df60e9e754a6ab...v0.1.0a1)

**Implemented enhancements:**

- new cookiecutter [\#11](https://github.com/rero/rero-mef/issues/11)

**Fixed bugs:**

- Socket closed in worker [\#9](https://github.com/rero/rero-mef/issues/9)
- deduplication of uri [\#5](https://github.com/rero/rero-mef/issues/5)

**Merged pull requests:**

- fix: license update [\#12](https://github.com/rero/rero-mef/pull/12) ([Garfield-fr](https://github.com/Garfield-fr))
- Record deletion [\#7](https://github.com/rero/rero-mef/pull/7) ([rerowep](https://github.com/rerowep))
- automatic harvest [\#4](https://github.com/rero/rero-mef/pull/4) ([rerowep](https://github.com/rerowep))
- oai config [\#3](https://github.com/rero/rero-mef/pull/3) ([rerowep](https://github.com/rerowep))
- feat: ebook record dedup [\#2](https://github.com/rero/rero-mef/pull/2) ([BadrAly](https://github.com/BadrAly))
- clean: remove not necessary modules and remove view [\#1](https://github.com/rero/rero-mef/pull/1) ([Garfield-fr](https://github.com/Garfield-fr))

\* *This Changelog was automatically generated by [github_changelog_generator](https://github.com/github-changelog-generator/github-changelog-generator)*

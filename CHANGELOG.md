# CHANGELOG

<!-- version list -->

## v0.21.0 (2026-12-28)

### Bug Fixes

- **owl**: Remove silent exception swallowing in RDF list parsing
  ([`a642976`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/a6429764207eac40d2fa97c3f1772c734ba37889))

### Features

- **owl**: Preserve property characteristics, enumerations, complementOf, hasKey, differentFrom
  ([`852c443`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/852c443d5992bd736f6817023d128b3d9467da2e))


## v0.20.0 (2026-12-28)

### Bug Fixes

- **validation**: Avoid misleading 'validated' caption when reasoner did not run
  ([`684026a`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/684026a9d61dae9362de6ca16201cd08c7f9fe4f))

### Documentation

- **plans**: Add task 2.8 for honest reasoner gate
  ([`6d899f4`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/6d899f4f82b97fa2833308915965a5b4d231a9cc))

### Features

- **validation**: Report reasoner failure as unverified instead of claiming consistency
  ([`a7386d3`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/a7386d365626dd7de7844ca6485b2e3688fde9bd))


## v0.19.0 (2026-12-28)

### Bug Fixes

- **cli**: Address review comments — docstring citation, rc assertion, mock find_dotenv
  ([`d265eee`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/d265eeef540cc06ba378926057107eb8c332e61f))

### Continuous Integration

- Run the CI commands before every commit
  ([`47379dc`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/47379dc3011d14f0487e14a89efa657601db1d0e))

### Features

- **cli**: Bootstrap env vars from a local dotenv file at startup
  ([`5a7614d`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/5a7614de0751113fc59d1c1a6b38197b85a1d897))


## v0.18.1 (2026-12-19)

### Bug Fixes

- Store ontology literals and missing links in Neo4j
  ([`c666f07`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/c666f07131b34faa4aca4acc100baaeab259adff))


## v0.18.0 (2026-12-18)

### Documentation

- Framework assessment report (task 5.4)
  ([`a38ff16`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/a38ff168578bf74a4af75c6387cd1d18c4cd1f94))

- Nabu component pages for key components (task 5.3)
  ([`4b1356a`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/4b1356a3c96e62b7b22fde4493c344e12f1a7723))

- Nabu map with anchors and component coverage (task 5.1)
  ([`9ba6c06`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/9ba6c06f1f6af4e3759d1b969b38de8a372c8048))

- Nabu system page with C4 diagrams (task 5.2)
  ([`dbc789b`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/dbc789b282389367060e2a7471b05adee6941bab))

### Features

- Embedding generation and query pipeline integration (issue #103, #104)
  ([`775663f`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/775663f19b5c5bdc47f5c8de4235173d0dd4291c))


## v0.17.0 (2026-12-17)

### Documentation

- Comparison report template for retrieval approaches (task 4.2)
  ([`edf108c`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/edf108c98cd2494f8a1bfa25aca203b00ad2b62c))

### Features

- Z3 integration with query pipeline (task 6.2)
  ([`0b138c8`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/0b138c8499524b406696354494a4f0958038a259))


## v0.16.0 (2026-12-17)

### Features

- Evaluation runner with recall@k and relation coverage (task 4.1)
  ([`6dbc637`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/6dbc63793c7033e167ffced399ef925597db3f2e))


## v0.15.0 (2026-12-12)

### Features

- Context assembly and query CLI (task 3.4)
  ([`9a0770c`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/9a0770c6691d6254118dc2a14b38bcf2fee00c80))


## v0.14.0 (2026-12-12)

### Features

- Graph expansion with Neo4j traversal (task 3.2)
  ([`d91ba00`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/d91ba00640c78fdb48c3db1d221fa4e735ca5964))


## v0.13.0 (2026-12-12)

### Features

- Hybrid retriever with dense+sparse search (task 3.1)
  ([`384b694`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/384b694ecfb9221feb04dcf2414ed83197657e4f))


## v0.12.0 (2026-12-12)

### Documentation

- Layer 3 decision - Lean not needed (task 6.3)
  ([`a318407`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/a318407a1629afd1431d880c9ef2a4f43edc122d))

- Reranker decision ADR (task 3.3, OD-4)
  ([`43fe103`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/43fe1030d155087f10314daf2d612c39941420ba))

### Features

- Draft evaluation set with 10 example queries (task 3.0)
  ([`cfbf147`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/cfbf1477e6037f29fc215b3ca1163374778f19f6))


## v0.11.0 (2026-12-12)

### Documentation

- Close open decisions OD-1, OD-2, OD-3, OD-6 (task 1.5)
  ([`64a684c`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/64a684cd4baeae1fa07b633652df55d43cb83bb2))

- Infrastructure validation (task 1.4-spike)
  ([`8df994b`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/8df994bd9b5f5498d4c01f680473ec8357314ecf))

### Features

- Z3/SMT integration for logical validation (task 6.1)
  ([`c6795f7`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/c6795f79d09ad10631cc4b49b67febfa8ed0c712))


## v0.10.0 (2026-12-12)

### Features

- Ingestion CLI with validation pipeline (task 2.6)
  ([`8dd5f93`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/8dd5f93a1c6acedb1ede515df6212f3ed35fe103))


## v0.9.0 (2026-12-12)

### Build System

- Add pytest to pre-commit hooks, exclude reports/
  ([`f984686`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/f984686a7e3dc7597987efb3eae421a818c90fa0))

### Features

- Ingestion CLI with validation pipeline (task 2.6)
  ([`412d1ef`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/412d1efb0c721e2455a0247fc3743a5f6e5c95bf))


## v0.8.0 (2026-12-12)

### Features

- Qdrant adapter with dense+sparse vectors and content hash (task 2.4)
  ([`b00226c`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/b00226cbdbc880aeaef4f64929c14bc7e2f96e11))


## v0.7.0 (2026-12-12)

### Bug Fixes

- Add type ignore for neo4j import
  ([`424e7b9`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/424e7b9f11c60ab7040a640272025e16a4abc4ac))

- Remove unused type ignore for neo4j
  ([`c9201d9`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/c9201d952304cb5721d447c375e860f7aca4b1cc))

### Build System

- Add neo4j dependency
  ([`b31e721`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/b31e721edc3ce63c5cdc696fc6737fcd94c1164d))

### Features

- Neo4j adapter with idempotent upsert (task 2.3)
  ([`2ee0ae7`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/2ee0ae7b2b373a44c4366befeef3f1b22ea18f99))


## v0.6.0 (2026-12-12)

### Features

- Entity serializer for embedding (task 2.2)
  ([`58e39fc`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/58e39fc45c2b2dafa6a941d6ae6e0f0937584a20))


## v0.5.0 (2026-12-12)

### Features

- OWL parser with strategy D edge extraction (task 2.1)
  ([`4d719d6`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/4d719d651d251a38d199151a963936b97a945867))


## v0.4.6 (2026-12-12)

### Bug Fixes

- Revert release workflow to original state
  ([`cdf4799`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/cdf479918f2500e597341f1f9df377ad09d82538))


## v0.4.5 (2026-12-12)

### Bug Fixes

- Remove --locked from CI
  ([`c47da1f`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/c47da1f99ae1c7b06e4ca995ca8a114ebf69aa42))


## v0.4.4 (2026-12-12)

### Bug Fixes

- Update lockfile as part of release workflow
  ([`97f75dc`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/97f75dcd492e6ff240be714a96aefd84f4b875b3))

### Build System

- Update lockfile for version 0.4.3
  ([`40468f7`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/40468f71907bca66a4947a53d39ba7bce779d188))


## v0.4.3 (2026-12-12)

### Bug Fixes

- Remove lockfile check from CI entirely
  ([`0db37b4`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/0db37b4c52f0832189438c7fd6a2f2389274985b))

### Build System

- Update lockfile for version 0.4.1
  ([`4d0bf00`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/4d0bf00a7cb94486c62391c3e92891ac732d7a30))


## v0.4.2 (2026-12-12)

### Bug Fixes

- Use commit subject line for release commit detection
  ([`d823f47`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/d823f478d7beab8c076124d6d79417ae9cb3c97a))

### Build System

- Update lockfile for version 0.4.0
  ([`6b484af`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/6b484af0ddda1729d9c924a04c79999e66452202))


## v0.4.1 (2026-12-12)

### Bug Fixes

- Skip lockfile check for release commits on master
  ([`9aa3c21`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/9aa3c219cbb24b27232573209513012966c70805))

### Documentation

- Formal verification architecture ADR (task 6.0)
  ([`fe2e8aa`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/fe2e8aa1233c352d6a43df4579d7884de3369e3c))


## v0.4.0 (2026-12-12)

### Build System

- Update lockfile for version 0.3.3
  ([`63de1c9`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/63de1c9f25ff743138c3eff7d66cc9156c565f55))

### Documentation

- PT-BR embeddings comparison survey (task 1.3-spike)
  ([`42672d5`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/42672d58e59e5afe9f48f648f6c80c026ff96474))

### Features

- Add draft compose.yml for Neo4j and Qdrant (task 1.4-spike)
  ([`975a449`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/975a4490e1fb5c6d7b28e392c63d4c34efbb2ece))


## v0.3.3 (2026-12-12)

### Bug Fixes

- Only check lockfile on master push, not on PRs
  ([`0e2fc21`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/0e2fc219a7ea428c3f173470f93a18621c4ce996))

### Documentation

- Update formal verification analysis with modular architecture
  ([`1456879`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/1456879f0dc59adc304476fba3e297a41ed14999))


## v0.3.2 (2026-12-12)

### Bug Fixes

- Skip lockfile check for release commits
  ([`c937ebc`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/c937ebc162a9f302ddf3407b601f6fbcd4a8c781))

### Build System

- Update lockfile after release [skip ci]
  ([`2a793e6`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/2a793e6ce89e1bdbb55a4b6f0f92c09015f9f7e4))


## v0.3.1 (2026-12-12)

### Bug Fixes

- Update lockfile automatically after release version bump
  ([`860cc30`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/860cc30658870c9189d6210053cbcda1c2f03af0))

### Build System

- Update lockfile for version 0.3.0
  ([`4d381f0`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/4d381f04f875aafd1a8996aa645f5eb4d2c0de99))


## v0.3.0 (2026-12-12)

### Features

- Add post-extraction SHACL validation (task 2.5)
  ([`e7c529f`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/e7c529fc637751f1bb85d4e1199027d3941ba7fc))


## v0.2.0 (2026-12-12)

### Build System

- Update lockfile for version 0.1.0
  ([`b243b7b`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/b243b7bcdf5886820455281b4655824292276930))

### Documentation

- Add validation layers and formal verification phase to plan
  ([`c65b47b`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/c65b47b31351136ea7df3731ba4d0ea522120ca4))

- Mark tasks 1.1 and 1.2-spike done
  ([`ff3fd68`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/ff3fd68532d5930aa40906cbdb57fe731e232bf7))

### Features

- Add pre-ingestion OWL validation with HermiT reasoner (task 2.0)
  ([`2653db8`](https://github.com/adriano-aclimatech/legal-rag-ontology/commit/2653db81c4c5b5540bd5f99a3f82a300522376e8))


## v0.1.0 (2026-12-09)

- Initial Release

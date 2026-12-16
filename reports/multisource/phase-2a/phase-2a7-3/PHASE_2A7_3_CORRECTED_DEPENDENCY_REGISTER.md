# Phase 2A.7.3 - Corrected Dependency Register

## Scope

This register corrects the 121-entry archive MTG register. It uses source code, import/call evidence, archive/source SHA-256, and downstream behavior. A keyword match is not dependency evidence.

## Corrected counts

| Primary class | Count | Resolution |
|---|---:|---|
| `ACTIVE_RUNTIME_DEPENDENCY` | 16 | 14 core files plus `src/visualization/plotly_charts.py` and `src/visualization/static_charts.py` |
| `ACTIVE_TRAINING_DEPENDENCY` | 3 | Legacy MTG builder, split and multilabel suite |
| `ACTIVE_EVALUATION_DEPENDENCY` | 1 | `src/classification/multilabel.py` also evaluates legacy real/synthetic suites |
| `ACTIVE_DASHBOARD_DEPENDENCY` | 12 | Nine prior pages plus backup UI, sidebar and page 04 |
| `DERIVED_FROM_MTG` | 6 | Text-derived MTG artifacts |
| `HISTORICAL_REFERENCE` | 84 | Reports, docs, tests and historical code context |
| `UNKNOWN` | 0 | All four prior unknowns resolved |
| **Total** | **121** | Primary classification table |

The 27 active entry count is not disjoint: the runtime, training and dashboard classes describe 16+3+12=31 placements, with `src/classification/multilabel.py` counted again as active evaluation. Data dependencies are separate and include the MTG manifest, license TSV/CSV, metadata TSV, split TSV/audit and absence of verified audio.

## Key active evidence

| Path | Source SHA-256 | Line evidence | Dependency evidence |
|---|---|---|---|
| `src/config.py` | `8e7ac3926bc9672ba43551e4736220f0ecc998d1c1ddd9d05472139c845c2065` | 15-36, 75-142 | Hardcodes MTG official commit, pilot archive and platform status |
| `src/data/adapters/dataset_registry.py` | `8dceeef130dc9a854026432407090a0bbcdb6737b0aa47730ad2fe8b0f685214` | 17-26 | MTG priority-0 registration and alternate adapters |
| `src/data/adapters/mtg_adapter.py` | `f5679765017383bfd542f4fd1429fbe8dd8a0218b9696f030dbf8dbbba1efaf6` | 25-145 | Executable MTG metadata adapter with blocked-audio status |
| `src/classification/multilabel.py` | `af11d143b9d3a96aa92e6761dd48604d584e0e730bd8fd08c870d7dbc28a6d7` | 200-215, 288-293 | Real training gated by MTG platform status; MTG origin label |
| `src/preprocessing/dataset_builder.py` | `2bb198b9bf367095a5dd89832f42e5eb93b8e804b93ddf4c697f1a20ef13d82b` | 374-440 | Builds MTG metadata data origin |
| `src/validation/splits.py` | `4d25e6f5de18b4cf816367ddbb2d806805727fe38bdcf528c27448d9a6c2492` | 1-88, 94-124 | Official track/artist and audio-hash split audit implementation |
| `src/services/analytics_service.py` | `d64bee6f04618cad2a88b9f1b8d48787bc76011bb83b8d8caf108ab1df710698` | 132-138 | Real feature parquet labeled MTG pilot |
| `pages/09_Model_Evaluation.py` | `5b5ca2ce23d4ea5cd3acb30377dd261ab63106e917486691efbfde6b36d1cda9` | 26-60 | MTG blocked state and real-origin label |
| `dashboard/components/sidebar.py` | `55806f680796e71169b3a25a289d0898db11b491f2d420d9b528d0844f59d40b` | 31-36 | Sidebar hardcodes MTG source/counters |
| `dashboard/components/backup_datasets.py` | `b540253e98004075c784046c6b3f9e39fcb029ed158cfa8ed72ea837848d1559` | 66-124, 159-230, 237-296 | Cross-dataset UI is executed but compares MTG and backups explicitly |
| `pages/04_Statistical_Analysis.py` | `0210f270a092febcecc99945b450b2d523988586d443532a9ab26a8d796a481a` | 29-31 | Calls generic feature helper but warning text makes real input MTG-specific |
| `data/manifests/audio_channel_probe.json` | `95af6918aebfff64043c1dcfa1a1945ec5c34ff337b105707c701d8f389c2f48` | 1-39 | Historical MTG channel probe; not an active runtime import |

## UNKNOWN resolution

| File | Corrected classification | Evidence |
|---|---|---|
| `dashboard/components/backup_datasets.py` | `ACTIVE_DASHBOARD_DEPENDENCY` | It imports the registry, renders MTG in cross-dataset status and selects backup caches |
| `dashboard/components/sidebar.py` | `ACTIVE_DASHBOARD_DEPENDENCY` | It hardcodes MTG source, license, pilot and audio counters on startup |
| `data/manifests/audio_channel_probe.json` | `HISTORICAL_REFERENCE` | JSON is data evidence only; no source import/call found |
| `pages/04_Statistical_Analysis.py` | `ACTIVE_DASHBOARD_DEPENDENCY` | It calls `require_feature_dataset_or_preview` and contains an MTG-specific real-data block reason |

## 121-entry source/hash register

`SOURCE_SHA256` is the current source file hash. Historical rows remain evidence context, not active dependencies.

| Archive/source path | Source SHA-256 | Corrected class | Migration action |
|---|---|---|---|
| `.gitignore` | `b34527c27e7fa37ae50d2e69a06de1ed64da3b4ef2a76f39cca7c02ec3a46fda` | HISTORICAL_REFERENCE | NO_CHANGE |
| `ACCEPTANCE_CRITERIA.md` | `c39d5e0c3fdd15559c980c570bd358a88af5a3107d93866b470121985b12c349` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `app.py` | `44d5de3109a5e9a48e3d0f869fb7da58676b09180229dc55876f8c7aa3491737` | ACTIVE_RUNTIME_DEPENDENCY | REPLACE_RUNTIME_DEPENDENCY |
| `BACKUP_DATASET_AUDIT.md` | `5f92a5aef0423702b11f6ea66a7bd67d7baa24329d106b7deb5b890b12d90b67` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `BACKUP_DATASET_IMPLEMENTATION_REPORT.md` | `849bc40e2cf1eaa8237431776d9e35a159a25d141130d1f8dc113fca3f3231b0` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `configs/datasets/datasets_registry.yaml` | `4d1c7007c65897db97a9a8829cb14e4fdb1e5a10b045a89e3085d83d418d5ad6` | HISTORICAL_REFERENCE | NO_CHANGE; keep independent registry |
| `configs/project_config.yaml` | `b357f60b3a343ecaa996aaad30a145c75af875bb2805ff37af35e913ab2f7a8d` | HISTORICAL_REFERENCE | NO_CHANGE |
| `dashboard/components/backup_datasets.py` | `b540253e98004075c784046c6b3f9e39fcb029ed158cfa8ed72ea837848d1559` | ACTIVE_DASHBOARD_DEPENDENCY | REPLACE_RUNTIME_DEPENDENCY |
| `dashboard/components/sidebar.py` | `55806f680796e71169b3a25a289d0898db11b491f2d420d9b528d0844f59d40b` | ACTIVE_DASHBOARD_DEPENDENCY | REPLACE_RUNTIME_DEPENDENCY |
| `data/manifests/audio_channel_probe.json` | `95af6918aebfff64043c1dcfa1a1945ec5c34ff337b105707c701d8f389c2f48` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `data/manifests/mtg_jamendo_manifest.json` | `6b25c161ef9ed1a74229ac14116d6e923b4a274492ec62b3af5b536dad795271` | DERIVED_FROM_MTG | REQUIRE_LICENSE_REVIEW |
| `DATASET_CARD.md` | `17a6c43abcfea0f914a4ca4f773a7e5bbabbdc0bbf3b41f552b883f3b08065df` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `docs/ARCHITECTURE.md` | `74f23103f114fe526eed999c1c054c15e71bd94a34719d8a2ff9a98a53496d8a` | HISTORICAL_REFERENCE | KEEP_HISTORICAL |
| `docs/DATA_DICTIONARY.md` | `3eae6a7a3970051b4cae5f77f2ff1162f464f636007ebca38477ae952e9fcba4` | HISTORICAL_REFERENCE | KEEP_HISTORICAL |
| `docs/DEVELOPER_GUIDE.md` | `325551fc74febed92a5879f3928ccb4f483ee824e18a95ec310c108b2edd8a11` | HISTORICAL_REFERENCE | NO_CHANGE |
| `docs/LISTENER_DATA_DICTIONARY.md` | `17607829a7092b2fd82f98c87e8bac31c58c691b75f37a21f1ed6b9cacf80dda` | HISTORICAL_REFERENCE | KEEP_HISTORICAL |
| `docs/LISTENER_TRENDS_METHODOLOGY.md` | `6276d1afc7c886afe4f2150ea8b67bf5668b96b98c43f5ad6e33bac838fcb3ba` | HISTORICAL_REFERENCE | KEEP_HISTORICAL |
| `docs/MODEL_CARD.md` | `a71ff10e537d81d6cee9dc2dd3bcf0bf2d2a2628fff978579cdc75ccce653cc7` | HISTORICAL_REFERENCE | KEEP_HISTORICAL |
| `docs/MTG_DATASET_ACCESS_REQUEST.md` | `852bfe16b655182ee866df7da8e64f7856d239880eafd9126890dfb802f8980d` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `docs/MUSIC_SIMILARITY_METHODOLOGY.md` | `e4cae5462b9491a04cf38d6c3d9722660df606d7cb440b3c0191c5d769246013` | HISTORICAL_REFERENCE | KEEP_HISTORICAL |
| `docs/PHASE2_PLAN.md` | `67a7793e144b3d3bfde00a1b00bff51ecc3ef8e769f09bf535318f3552943542` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `docs/RESEARCH_FAQ.md` | `ed4b0b8bf152d606d834fe0447b6fc64c4d0da46ed7c950ef2b0150b905243c5` | HISTORICAL_REFERENCE | KEEP_HISTORICAL |
| `docs/RESEARCH_METHODOLOGY.md` | `51963462e3c8c7a9d1fc52a2fcd48589dccc2ded8d5e714a22e4313884c1d683` | HISTORICAL_REFERENCE | KEEP_HISTORICAL |
| `docs/RESEARCH_REPORT_GENERATOR.md` | `0c042c9ad664505015edae5dc03b863362211b2a00c401ae8dc55ce3bf6cd457` | HISTORICAL_REFERENCE | NO_CHANGE |
| `docs/USER_GUIDE.md` | `e20501a542376341b23b596253549d129d901626a66ac6e11b25233598bc5ce1` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `docs/VIETNAMESE_GLOSSARY.md` | `f1b5001b62ab5969fea84b903087ebbe3dc22a38eac596aa5304b5b89a571a56` | HISTORICAL_REFERENCE | KEEP_HISTORICAL |
| `ML_DESIGN.md` | `97364b89796c0581f0c9f5068e806eec42e42064d13a42879c0b349c4d07304e` | HISTORICAL_REFERENCE | KEEP_HISTORICAL |
| `notebooks/01_dataset_exploration.ipynb` | `876ab8b2990238af98cb646a2f1b514d09d96d2524bb19c1af973ed46bd5700a` | DERIVED_FROM_MTG | REGENERATE_FROM_REPLACEMENT_DATASET |
| `notebooks/02_audio_feature_analysis.ipynb` | `d547a10931e06ea1ab2a122e85e272f6dcd7e7673e00972502c9637c4fe5a30a` | HISTORICAL_REFERENCE | KEEP_HISTORICAL |
| `notebooks/03_statistical_analysis.ipynb` | `7bf536abe516eeb19c13c00de641e6e8a033f9db373abe2183007df362d6fbf7` | HISTORICAL_REFERENCE | KEEP_HISTORICAL |
| `notebooks/04_clustering_and_pca.ipynb` | `ba1a81d2bdf63a2349dd43d271d8527664464a922ad5c35e5af63177153f0916` | HISTORICAL_REFERENCE | KEEP_HISTORICAL |
| `notebooks/05_genre_classification.ipynb` | `1bb563272107f0725086da84ba24e1b7599b6f4c8e7eae4472ec7694e5c4c4b5` | HISTORICAL_REFERENCE | KEEP_HISTORICAL |
| `outputs/exports/research_provenance.json` | `87482029768b1d57435db8ddc73ce661ce253c0f369d6e68da1cc6c9ef260b35` | DERIVED_FROM_MTG | REQUIRE_PROVENANCE_REVIEW |
| `outputs/reports/clustering_report.md` | `ed5475d87221997ab0ada49a6924dffdf109b195867378a6ce847909f5afd167` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `outputs/reports/dataset_overview.md` | `77dba79c84f2926e2c91cff8195b8f2c7a4eef66f756f4102d0fa3b8cff7967f` | DERIVED_FROM_MTG | REGENERATE_FROM_REPLACEMENT_DATASET |
| `outputs/reports/exploratory_analysis.md` | `aaab17018d27db7bde1cd90e5e4fca8fc4c525f26e7e08fc6d134a2d3f5823c9` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `outputs/reports/final_research_report.html` | `95d1dbd2f6ef289b8626fac3601d871ef86d956ed1cfb4c6bdc4d80376a606b7` | DERIVED_FROM_MTG | REGENERATE_FROM_REPLACEMENT_DATASET |
| `outputs/reports/final_research_report.md` | `e751db278b2924d110947051f98723fe933f932bda1b73dfe9a76b2b045ddb1c` | DERIVED_FROM_MTG | REGENERATE_FROM_REPLACEMENT_DATASET |
| `outputs/reports/pca_report.md` | `be2794a66b8a37f652c5e45bf0a1f4a7d06c3b525fc14d7a96443b086a6b5768` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `outputs/reports/statistical_analysis.md` | `422ecff3e30afcbe63b11b9ea3bd2bfda049f969e85418f032916309858f7596` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `pages/01_Overview.py` | `6c9c8efcf70f464144d3b5a4e96b0d7d8c3ed8ee0452ed4686a6aec23a5aab27` | ACTIVE_DASHBOARD_DEPENDENCY | REPLACE_RUNTIME_DEPENDENCY |
| `pages/02_Dataset_Explorer.py` | `d2a623f4c93195978d5de4b5b8b7479d45272b46b2f9340013b6b5c0a46a9180` | ACTIVE_DASHBOARD_DEPENDENCY | REPLACE_RUNTIME_DEPENDENCY |
| `pages/03_Audio_Features.py` | `772d82eaa2fb0a80dd4d8e1f30cd0bcb5b447c1cb54860e7a821ac4ed1ec67d2` | ACTIVE_DASHBOARD_DEPENDENCY | REPLACE_RUNTIME_DEPENDENCY |
| `pages/04_Statistical_Analysis.py` | `0210f270a092febcecc99945b450b2d523988586d443532a9ab26a8d796a481a` | ACTIVE_DASHBOARD_DEPENDENCY | REPLACE_RUNTIME_DEPENDENCY |
| `pages/08_Genre_Classification.py` | `a8ff15ec7eb695dd37cfcbc62b2520336c3c537aa8f478b837fc0346f54b1818` | ACTIVE_DASHBOARD_DEPENDENCY | REPLACE_RUNTIME_DEPENDENCY |
| `pages/09_Model_Evaluation.py` | `5b5ca2ce23d4ea5cd3acb30377dd261ab63106e917486691efbfde6b36d1cda9` | ACTIVE_DASHBOARD_DEPENDENCY | REPLACE_RUNTIME_DEPENDENCY |
| `pages/11_Research_FAQ.py` | `fe095c664079b60c747524b3f2f769da0150d7d8296b49401728dcbad4b71eed` | ACTIVE_DASHBOARD_DEPENDENCY | REPLACE_RUNTIME_DEPENDENCY |
| `pages/12_Listener_Trends.py` | `8c1586017ef43943f6196701f657e61d7fd1b2dd815f95d3fad73fa86be274f7` | ACTIVE_DASHBOARD_DEPENDENCY | REPLACE_RUNTIME_DEPENDENCY |
| `pages/13_Music_Similarity.py` | `64e711940e6200477b20e972e3700d2f6060a0900c0b37d7e8f7eb8a1cb64117` | ACTIVE_DASHBOARD_DEPENDENCY | REPLACE_RUNTIME_DEPENDENCY |
| `pages/14_Research_Reports.py` | `fff077773dd0ac8d2fd32028c2eb0fc5e50d75aff62ace4d2b95538b0a0616f8` | ACTIVE_DASHBOARD_DEPENDENCY | REPLACE_RUNTIME_DEPENDENCY |
| `PROJECT_SPEC.md` | `f4ffe140ffbb89dcd5d0e239f9c8b5ebc15aea4f007f3842be2f1bc29cdf851e` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `README.md` | `cf1600b69c0528a9907e028815f4ea7a64ec205abe571999df76452673216d1d` | HISTORICAL_REFERENCE | NO_CHANGE |
| `reports/audio_validation.md` | `1ea375187f0855f570cf2172f0d03afdbd1ef5ada6f9e8be3515ce440b849c4b` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/MASTER_IMPLEMENTATION_BASELINE.md` | `4e86adc7abbc4b2aecb7841a871491a7a77c309cabf5af1e6c808abe3fcc566a` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/MASTER_IMPLEMENTATION_FINAL_REPORT.md` | `0f5dcfaf864e3a63bd5d03c65a294da7033e8acab2635178bdab581d8fb03fa8` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/metadata_audit.md` | `1c7a46976030b9fd9bbe18a80540960da408c17ebed0771d1c81a97a0325cb47` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/multisource/ARCHITECTURE_PROPOSAL.md` | `18cda2a3420f5f76021575496f5ba99063be5f88e2cb7b25f2b60bbdc8459695` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/multisource/IMPLEMENTATION_ROADMAP.md` | `ffbbcd2dbf2c82f3b0dc749017964b93e2e930ddb6b130f4eb3e59923d241367` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/multisource/LICENSE_MATRIX.md` | `d0d5b5867e6f736abbe024918c1d41f225cd7d2411dc8af65d4d5af071079b5f` | HISTORICAL_REFERENCE | REQUIRE_LICENSE_REVIEW |
| `reports/multisource/phase-2a/PHASE_2A1_REMEDIATION_REPORT.md` | `72c048fc21284b423ab958b3cd45a2562ced0ff6fcd943a7734d7943d42dab28` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/multisource/phase-2a/PHASE_2A_INDEPENDENT_REVIEW.md` | `f194ba09dbd8d9d5be827d8c238d563787b00f34286b5a0d8215382f2b34d996` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/multisource/PHASE_0_AUDIT.md` | `496df0c520639a2faeb4a1457fd2a969c1ef6cd61a7d5298b9063780ba707c9e` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/multisource/PHASE_2A_BASELINE.md` | `d5536a9360a767cfb6072b45d8db9299edecf6cc06fdad1a2d6449cb0476c341` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/multisource/RISK_REGISTER.md` | `8bbe85f7c947952715653afe5e7225deb4e2245413c356815b773aec3f061cab` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/multisource/SOURCE_AVAILABILITY_MATRIX.md` | `3d2f4fb52983602d52de51337443ff81a89b24e80c91634f210e15f0384a171c` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/multisource/STORAGE_ESTIMATES.md` | `632bfc44eb7895fb9aa6762494289f60bfb2a66aea1265632ae556aa6e419d1f` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/PHASE2_1_FINAL_REPORT.md` | `107f9675714e91f5a64d57e18c5e8fb591d150ce6818646b9f612241fe0d7594` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/PHASE2_2_FINAL_REPORT.md` | `db0a229d71ba2dedba5dd6ff5f28c55308d8e04894115ab365131d2aa42aaada` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/PHASE2_FINAL_REPORT.md` | `8a4b0c77cacfb55901a161810b91a2649c9e62d7d0db01538f239ab6d4963149` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/PHASE3_RELEASE_INTEGRATION_AUDIT.json` | `a78283c3b14a08d24bef08e2f8584b9a56f41c3ed244ecb7f0658963eaa36e1f` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/PHASE3_RELEASE_INTEGRATION_AUDIT.md` | `2db007109c699f20a5fbdd64c762c4b4a3a454a106e69237a0d46f2d45497f08` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/PHASE5_VISUAL_QA_AUDIT.json` | `d473f16c2e50fd4128a434fd2d7605080a24af104aed76c5338a9a53d0f8a57d` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/PHASE5_VISUAL_QA_AUDIT.md` | `18ef765a91a7b226e052f3d7f944728da1ec2bb8f11e19f9c0e7be94fc6f1ab1` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/PHASE6_LISTENER_TRENDS_AUDIT.json` | `65fd3112d3b12eb27ccd04b391cca621ef5eb6277162226fc9025488bbe5c78e` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/PHASE6_LISTENER_TRENDS_AUDIT.md` | `5e82e457f992375b185bf11751fe9e604612c2ccc553aeb43356dbeb986da716` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |
| `reports/PHASE7_ADVANCED_MUSIC_INTELLIGENCE_AUDIT.md` | `9fd48517b20e8f9d1e17a55ff06b2f1eae54b2a85f553e4a4fdd79e5c12f2547` | HISTORICAL_REFERENCE | REMOVE_FROM_FUTURE_RELEASE |

## Exact 121-row machine inventory

| # | Archive/source path | Source SHA-256 | Corrected class | Import/call/line evidence | Migration action |
|---:|---|---|---|---|---|
| 1 | `.gitignore` | `b34527c27e7fa37ae50d2e69a06de1ed64da3b4ef2a76f39cca7c02ec3a46fda` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 2 | `ACCEPTANCE_CRITERIA.md` | `c39d5e0c3fdd15559c980c570bd358a88af5a3107d93866b470121985b12c349` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 3 | `app.py` | `44d5de3109a5e9a48e3d0f869fb7da58676b09180229dc55876f8c7aa3491737` | ACTIVE_RUNTIME_DEPENDENCY | Executable/import or runtime call evidence | REPLACE_RUNTIME_DEPENDENCY |
| 4 | `BACKUP_DATASET_AUDIT.md` | `5f92a5aef0423702b11f6ea66a7bd67d7baa24329d106b7deb5b890b12d90b67` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 5 | `BACKUP_DATASET_IMPLEMENTATION_REPORT.md` | `849bc40e2cf1eaa8237431776d9e35a159a25d141130d1f8dc113fca3f3231b0` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 6 | `configs/datasets/datasets_registry.yaml` | `4d1c7007c65897db97a9a8829cb14e4fdb1e5a10b045a89e3085d83d418d5ad6` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 7 | `configs/project_config.yaml` | `b357f60b3a343ecaa996aaad30a145c75af875bb2805ff37af35e913ab2f7a8d` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 8 | `dashboard/components/backup_datasets.py` | `b540253e98004075c784046c6b3f9e39fcb029ed158cfa8ed72ea837848d1559` | ACTIVE_DASHBOARD_DEPENDENCY | Rendered/imported by Streamlit page or UI component | REPLACE_RUNTIME_DEPENDENCY |
| 9 | `dashboard/components/sidebar.py` | `55806f680796e71169b3a25a289d0898db11b491f2d420d9b528d0844f59d40b` | ACTIVE_DASHBOARD_DEPENDENCY | Rendered/imported by Streamlit page or UI component | REPLACE_RUNTIME_DEPENDENCY |
| 10 | `data/manifests/audio_channel_probe.json` | `95af6918aebfff64043c1dcfa1a1945ec5c34ff337b105707c701d8f389c2f48` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 11 | `data/manifests/mtg_jamendo_manifest.json` | `6b25c161ef9ed1a74229ac14116d6e923b4a274492ec62b3af5b536dad795271` | DERIVED_FROM_MTG | Generated or manifest-derived MTG artifact | REQUIRE_PROVENANCE_REVIEW / REGENERATE |
| 12 | `DATASET_CARD.md` | `17a6c43abcfea0f914a4ca4f773a7e5bbabbdc0bbf3b41f552b883f3b08065df` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 13 | `docs/ARCHITECTURE.md` | `74f23103f114fe526eed999c1c054c15e71bd94a34719d8a2ff9a98a53496d8a` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 14 | `docs/DATA_DICTIONARY.md` | `3eae6a7a3970051b4cae5f77f2ff1162f464f636007ebca38477ae952e9fcba4` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 15 | `docs/DEVELOPER_GUIDE.md` | `325551fc74febed92a5879f3928ccb4f483ee824e18a95ec310c108b2edd8a11` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 16 | `docs/LISTENER_DATA_DICTIONARY.md` | `17607829a7092b2fd82f98c87e8bac31c58c691b75f37a21f1ed6b9cacf80dda` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 17 | `docs/LISTENER_TRENDS_METHODOLOGY.md` | `6276d1afc7c886afe4f2150ea8b67bf5668b96b98c43f5ad6e33bac838fcb3ba` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 18 | `docs/MODEL_CARD.md` | `a71ff10e537d81d6cee9dc2dd3bcf0bf2d2a2628fff978579cdc75ccce653cc7` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 19 | `docs/MTG_DATASET_ACCESS_REQUEST.md` | `852bfe16b655182ee866df7da8e64f7856d239880eafd9126890dfb802f8980d` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 20 | `docs/MUSIC_SIMILARITY_METHODOLOGY.md` | `e4cae5462b9491a04cf38d6c3d9722660df606d7cb440b3c0191c5d769246013` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 21 | `docs/PHASE2_PLAN.md` | `67a7793e144b3d3bfde00a1b00bff51ecc3ef8e769f09bf535318f3552943542` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 22 | `docs/RESEARCH_FAQ.md` | `ed4b0b8bf152d606d834fe0447b6fc64c4d0da46ed7c950ef2b0150b905243c5` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 23 | `docs/RESEARCH_METHODOLOGY.md` | `51963462e3c8c7a9d1fc52a2fcd48589dccc2ded8d5e714a22e4313884c1d683` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 24 | `docs/RESEARCH_REPORT_GENERATOR.md` | `0c042c9ad664505015edae5dc03b863362211b2a00c401ae8dc55ce3bf6cd457` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 25 | `docs/USER_GUIDE.md` | `e20501a542376341b23b596253549d129d901626a66ac6e11b25233598bc5ce1` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 26 | `docs/VIETNAMESE_GLOSSARY.md` | `f1b5001b62ab5969fea84b903087ebbe3dc22a38eac596aa5304b5b89a571a56` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 27 | `ML_DESIGN.md` | `97364b89796c0581f0c9f5068e806eec42e42064d13a42879c0b349c4d07304e` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 28 | `notebooks/01_dataset_exploration.ipynb` | `876ab8b2990238af98cb646a2f1b514d09d96d2524bb19c1af973ed46bd5700a` | DERIVED_FROM_MTG | Generated or manifest-derived MTG artifact | REQUIRE_PROVENANCE_REVIEW / REGENERATE |
| 29 | `notebooks/02_audio_feature_analysis.ipynb` | `d547a10931e06ea1ab2a122e85e272f6dcd7e7673e00972502c9637c4fe5a30a` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 30 | `notebooks/03_statistical_analysis.ipynb` | `7bf536abe516eeb19c13c00de641e6e8a033f9db373abe2183007df362d6fbf7` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 31 | `notebooks/04_clustering_and_pca.ipynb` | `ba1a81d2bdf63a2349dd43d271d8527664464a922ad5c35e5af63177153f0916` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 32 | `notebooks/05_genre_classification.ipynb` | `1bb563272107f0725086da84ba24e1b7599b6f4c8e7eae4472ec7694e5c4c4b5` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 33 | `outputs/exports/research_provenance.json` | `87482029768b1d57435db8ddc73ce661ce253c0f369d6e68da1cc6c9ef260b35` | DERIVED_FROM_MTG | Generated or manifest-derived MTG artifact | REQUIRE_PROVENANCE_REVIEW / REGENERATE |
| 34 | `outputs/reports/clustering_report.md` | `ed5475d87221997ab0ada49a6924dffdf109b195867378a6ce847909f5afd167` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 35 | `outputs/reports/dataset_overview.md` | `77dba79c84f2926e2c91cff8195b8f2c7a4eef66f756f4102d0fa3b8cff7967f` | DERIVED_FROM_MTG | Generated or manifest-derived MTG artifact | REQUIRE_PROVENANCE_REVIEW / REGENERATE |
| 36 | `outputs/reports/exploratory_analysis.md` | `aaab17018d27db7bde1cd90e5e4fca8fc4c525f26e7e08fc6d134a2d3f5823c9` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 37 | `outputs/reports/final_research_report.html` | `95d1dbd2f6ef289b8626fac3601d871ef86d956ed1cfb4c6bdc4d80376a606b7` | DERIVED_FROM_MTG | Generated or manifest-derived MTG artifact | REQUIRE_PROVENANCE_REVIEW / REGENERATE |
| 38 | `outputs/reports/final_research_report.md` | `e751db278b2924d110947051f98723fe933f932bda1b73dfe9a76b2b045ddb1c` | DERIVED_FROM_MTG | Generated or manifest-derived MTG artifact | REQUIRE_PROVENANCE_REVIEW / REGENERATE |
| 39 | `outputs/reports/pca_report.md` | `be2794a66b8a37f652c5e45bf0a1f4a7d06c3b525fc14d7a96443b086a6b5768` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 40 | `outputs/reports/statistical_analysis.md` | `422ecff3e30afcbe63b11b9ea3bd2bfda049f969e85418f032916309858f7596` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 41 | `pages/01_Overview.py` | `6c9c8efcf70f464144d3b5a4e96b0d7d8c3ed8ee0452ed4686a6aec23a5aab27` | ACTIVE_DASHBOARD_DEPENDENCY | Rendered/imported by Streamlit page or UI component | REPLACE_RUNTIME_DEPENDENCY |
| 42 | `pages/02_Dataset_Explorer.py` | `d2a623f4c93195978d5de4b5b8b7479d45272b46b2f9340013b6b5c0a46a9180` | ACTIVE_DASHBOARD_DEPENDENCY | Rendered/imported by Streamlit page or UI component | REPLACE_RUNTIME_DEPENDENCY |
| 43 | `pages/03_Audio_Features.py` | `772d82eaa2fb0a80dd4d8e1f30cd0bcb5b447c1cb54860e7a821ac4ed1ec67d2` | ACTIVE_DASHBOARD_DEPENDENCY | Rendered/imported by Streamlit page or UI component | REPLACE_RUNTIME_DEPENDENCY |
| 44 | `pages/04_Statistical_Analysis.py` | `0210f270a092febcecc99945b450b2d523988586d443532a9ab26a8d796a481a` | ACTIVE_DASHBOARD_DEPENDENCY | Rendered/imported by Streamlit page or UI component | REPLACE_RUNTIME_DEPENDENCY |
| 45 | `pages/08_Genre_Classification.py` | `a8ff15ec7eb695dd37cfcbc62b2520336c3c537aa8f478b837fc0346f54b1818` | ACTIVE_DASHBOARD_DEPENDENCY | Rendered/imported by Streamlit page or UI component | REPLACE_RUNTIME_DEPENDENCY |
| 46 | `pages/09_Model_Evaluation.py` | `5b5ca2ce23d4ea5cd3acb30377dd261ab63106e917486691efbfde6b36d1cda9` | ACTIVE_DASHBOARD_DEPENDENCY | Rendered/imported by Streamlit page or UI component | REPLACE_RUNTIME_DEPENDENCY |
| 47 | `pages/11_Research_FAQ.py` | `fe095c664079b60c747524b3f2f769da0150d7d8296b49401728dcbad4b71eed` | ACTIVE_DASHBOARD_DEPENDENCY | Rendered/imported by Streamlit page or UI component | REPLACE_RUNTIME_DEPENDENCY |
| 48 | `pages/12_Listener_Trends.py` | `8c1586017ef43943f6196701f657e61d7fd1b2dd815f95d3fad73fa86be274f7` | ACTIVE_DASHBOARD_DEPENDENCY | Rendered/imported by Streamlit page or UI component | REPLACE_RUNTIME_DEPENDENCY |
| 49 | `pages/13_Music_Similarity.py` | `64e711940e6200477b20e972e3700d2f6060a0900c0b37d7e8f7eb8a1cb64117` | ACTIVE_DASHBOARD_DEPENDENCY | Rendered/imported by Streamlit page or UI component | REPLACE_RUNTIME_DEPENDENCY |
| 50 | `pages/14_Research_Reports.py` | `fff077773dd0ac8d2fd32028c2eb0fc5e50d75aff62ace4d2b95538b0a0616f8` | ACTIVE_DASHBOARD_DEPENDENCY | Rendered/imported by Streamlit page or UI component | REPLACE_RUNTIME_DEPENDENCY |
| 51 | `PROJECT_SPEC.md` | `f4ffe140ffbb89dcd5d0e239f9c8b5ebc15aea4f007f3842be2f1bc29cdf851e` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 52 | `README.md` | `cf1600b69c0528a9907e028815f4ea7a64ec205abe571999df76452673216d1d` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 53 | `reports/audio_validation.md` | `1ea375187f0855f570cf2172f0d03afdbd1ef5ada6f9e8be3515ce440b849c4b` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 54 | `reports/MASTER_IMPLEMENTATION_BASELINE.md` | `4e86adc7abbc4b2aecb7841a871491a7a77c309cabf5af1e6c808abe3fcc566a` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 55 | `reports/MASTER_IMPLEMENTATION_FINAL_REPORT.md` | `0f5dcfaf864e3a63bd5d03c65a294da7033e8acab2635178bdab581d8fb03fa8` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 56 | `reports/metadata_audit.md` | `1c7a46976030b9fd9bbe18a80540960da408c17ebed0771d1c81a97a0325cb47` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 57 | `reports/multisource/ARCHITECTURE_PROPOSAL.md` | `18cda2a3420f5f76021575496f5ba99063be5f88e2cb7b25f2b60bbdc8459695` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 58 | `reports/multisource/IMPLEMENTATION_ROADMAP.md` | `ffbbcd2dbf2c82f3b0dc749017964b93e2e930ddb6b130f4eb3e59923d241367` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 59 | `reports/multisource/LICENSE_MATRIX.md` | `d0d5b5867e6f736abbe024918c1d41f225cd7d2411dc8af65d4d5af071079b5f` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 60 | `reports/multisource/phase-2a/PHASE_2A1_REMEDIATION_REPORT.md` | `72c048fc21284b423ab958b3cd45a2562ced0ff6fcd943a7734d7943d42dab28` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 61 | `reports/multisource/phase-2a/PHASE_2A_INDEPENDENT_REVIEW.md` | `f194ba09dbd8d9d5be827d8c238d563787b00f34286b5a0d8215382f2b34d996` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 62 | `reports/multisource/PHASE_0_AUDIT.md` | `496df0c520639a2faeb4a1457fd2a969c1ef6cd61a7d5298b9063780ba707c9e` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 63 | `reports/multisource/PHASE_2A_BASELINE.md` | `d5536a9360a767cfb6072b45d8db9299edecf6cc06fdad1a2d6449cb0476c341` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 64 | `reports/multisource/RISK_REGISTER.md` | `8bbe85f7c947952715653afe5e7225deb4e2245413c356815b773aec3f061cab` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 65 | `reports/multisource/SOURCE_AVAILABILITY_MATRIX.md` | `3d2f4fb52983602d52de51337443ff81a89b24e80c91634f210e15f0384a171c` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 66 | `reports/multisource/STORAGE_ESTIMATES.md` | `632bfc44eb7895fb9aa6762494289f60bfb2a66aea1265632ae556aa6e419d1f` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 67 | `reports/PHASE2_1_FINAL_REPORT.md` | `107f9675714e91f5a64d57e18c5e8fb591d150ce6818646b9f612241fe0d7594` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 68 | `reports/PHASE2_2_FINAL_REPORT.md` | `db0a229d71ba2dedba5dd6ff5f28c55308d8e04894115ab365131d2aa42aaada` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 69 | `reports/PHASE2_FINAL_REPORT.md` | `8a4b0c77cacfb55901a161810b91a2649c9e62d7d0db01538f239ab6d4963149` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 70 | `reports/PHASE3_RELEASE_INTEGRATION_AUDIT.json` | `a78283c3b14a08d24bef08e2f8584b9a56f41c3ed244ecb7f0658963eaa36e1f` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 71 | `reports/PHASE3_RELEASE_INTEGRATION_AUDIT.md` | `2db007109c699f20a5fbdd64c762c4b4a3a454a106e69237a0d46f2d45497f08` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 72 | `reports/PHASE5_VISUAL_QA_AUDIT.json` | `d473f16c2e50fd4128a434fd2d7605080a24af104aed76c5338a9a53d0f8a57d` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 73 | `reports/PHASE5_VISUAL_QA_AUDIT.md` | `18ef765a91a7b226e052f3d7f944728da1ec2bb8f11e19f9c0e7be94fc6f1ab1` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 74 | `reports/PHASE6_LISTENER_TRENDS_AUDIT.json` | `65fd3112d3b12eb27ccd04b391cca621ef5eb6277162226fc9025488bbe5c78e` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 75 | `reports/PHASE6_LISTENER_TRENDS_AUDIT.md` | `5e82e457f992375b185bf11751fe9e604612c2ccc553aeb43356dbeb986da716` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 76 | `reports/PHASE7_ADVANCED_MUSIC_INTELLIGENCE_AUDIT.md` | `9fd48517b20e8f9d1e17a55ff06b2f1eae54b2a85f553e4a4fdd79e5c12f2547` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 77 | `reports/PHASE8_1_ENVIRONMENT_ACCESSIBILITY_AUDIT.json` | `3a90b23f9f68566aa09f38a6dc23591a235214daecfd7b6a5bc267612b67f745` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 78 | `reports/PHASE8_3_PLATFORM_COMPATIBILITY_SECURITY_AUDIT.json` | `f7e5be949fa8356ae61d85a85d03dac35fa735718ebcc51cedd76c235784256f` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 79 | `reports/PHASE8_3_PLATFORM_COMPATIBILITY_SECURITY_AUDIT.md` | `c4b0f91f4c7940073e4a1f50bd94b1ce75065791e84cf2e7e7455ac1850d4ff5` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 80 | `reports/PHASE8_4_EXPLICIT_STAGING_AUDIT.json` | `2e518c1f73449089ef614d384e3db7c725f9f1f1f8d8d3fe66f7251392f1db71` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 81 | `reports/PHASE8_4_EXPLICIT_STAGING_AUDIT.md` | `78728b39f126b1032b26af4b357e396ced8534a3fb7085c0fa5fd12902fc1aa7` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 82 | `reports/PHASE8_5_FINAL_RELEASE_GATE_AUDIT.json` | `eaf41573ed25e788666afa9e92fc030ce6293cf39638ef9f37e81905e6eb65e3` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 83 | `reports/PHASE8_5_FINAL_RELEASE_GATE_AUDIT.md` | `36455db210074b4425444956bb3fa2363cf909438b15ed0499b9582807010feb` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 84 | `reports/PHASE8_6_CROSS_PLATFORM_VALIDATION.json` | `5cd0cc79f01e366c8b772b616d9b0241026593fe1fe52c37e2a1a6bd8e5dc559` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 85 | `reports/PHASE8_6_CROSS_PLATFORM_VALIDATION.md` | `e419720778d9cb518212e405acfa287d50261cf479ffd754213a9cf2eaa74b60` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 86 | `reports/PHASE8_INDEPENDENT_SCIENTIFIC_VALIDATION_AUDIT.json` | `f4de3c430b4509c98f7e30e7b45c6126aaf8f525056f7f299c7a2cbe01b4670b` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 87 | `reports/PHASE8_INDEPENDENT_SCIENTIFIC_VALIDATION_AUDIT.md` | `c39d7db4698e25457d719661a6cf200c0c3f3432752f1234cc7f52b05c275da7` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 88 | `reports/pilot_integrity_audit.md` | `86f3244676a220df7e46f7cfc84bc086d0c09c667e502d031792e8cb93e2943e` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 89 | `reports/RESEARCH_FAQ_IMPLEMENTATION_AUDIT.json` | `83a5a762bec0582850e3c7ac8f08779140f9c279636d2532e57704b32ed9512b` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 90 | `reports/RESEARCH_FAQ_IMPLEMENTATION_AUDIT.md` | `1547b92a1383ce3f8c62055b6d2fe01faab4c83e8a127727de098af541f711ca` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 91 | `reports/VIETNAMIZATION_AUDIT.json` | `249250f200fbd544ad488b970ba75efdb67a23e9e2b1f0c157b58c779eb08de0` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 92 | `reports/VIETNAMIZATION_AUDIT.md` | `a4559c40c593af8e48c1f293adfdd53154e5c866bd0f355549ee623b3e0c18af` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 93 | `RESEARCH_PLAN.md` | `5205695cf342d2bb6a13d7b0dfc620d63479cf990fdafcc815292c02e58f3be6` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 94 | `scripts/build_notebooks.py` | `39cf378c1aa59c90bd7d5fdce7f337b2dab0ec246dceba58038349e0d7ffebbf` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 95 | `src/classification/multilabel.py` | `af11d143b9d3a96aa92e6761dd48604d584e0e730bd8fd08c870d7db6c28a6d7` | ACTIVE_TRAINING_DEPENDENCY + ACTIVE_EVALUATION_DEPENDENCY | Training/evaluation code evidence | REPLACE_RUNTIME_DEPENDENCY |
| 96 | `src/data/adapters/dataset_registry.py` | `8dceeef130dc9a854026432407090a0bbcdb6737b0aa47730ad2fe8b0f685214` | ACTIVE_RUNTIME_DEPENDENCY | Executable/import or runtime call evidence | REPLACE_RUNTIME_DEPENDENCY |
| 97 | `src/data/adapters/mtg_adapter.py` | `f5679765017383bfd542f4fd1429fbe8dd8a0218b9696f030dbf8dbbba1efaf6` | ACTIVE_RUNTIME_DEPENDENCY | Executable/import or runtime call evidence | REPLACE_RUNTIME_DEPENDENCY |
| 98 | `src/i18n/vi.py` | `e4460a38e773a36a3bb304f3c7b65d7e76ef66772b28375a90189dda89400290` | ACTIVE_RUNTIME_DEPENDENCY | Executable/import or runtime call evidence | REPLACE_RUNTIME_DEPENDENCY |
| 99 | `src/ingestion/channels.py` | `7251d05d403f110a074df4a93b9ee0b7c57ffbbdf855e880ed810d759fe0c9d7` | ACTIVE_RUNTIME_DEPENDENCY | Executable/import or runtime call evidence | REPLACE_RUNTIME_DEPENDENCY |
| 100 | `src/ingestion/licenses.py` | `30989013061379b1d6eb62be9d7f2b01156ead51eea4ab48ac612e86089fa694` | ACTIVE_RUNTIME_DEPENDENCY | Executable/import or runtime call evidence | REPLACE_RUNTIME_DEPENDENCY |
| 101 | `src/ingestion/metadata.py` | `09e29c69f6e28215659c6629df31cc60a523a94d269ea6e8e237b20ee76ab0e4` | ACTIVE_RUNTIME_DEPENDENCY | Executable/import or runtime call evidence | REPLACE_RUNTIME_DEPENDENCY |
| 102 | `src/listener_analytics/__init__.py` | `8df34d972520642d8e1c7d7e326ca4f6a14d956fa14d7fdd11a5de771052195d` | ACTIVE_RUNTIME_DEPENDENCY | Executable/import or runtime call evidence | REPLACE_RUNTIME_DEPENDENCY |
| 103 | `src/listener_analytics/analytics.py` | `8af9e53c636e118679221ea7d10a26a54802906bead7184a7fb2debf0a87c026` | ACTIVE_RUNTIME_DEPENDENCY | Executable/import or runtime call evidence | REPLACE_RUNTIME_DEPENDENCY |
| 104 | `src/preprocessing/dataset_builder.py` | `2bb198b9bf367095a5dd89832f42e5eb93b8e804b93ddf4c697f1a20ef13d82b` | ACTIVE_TRAINING_DEPENDENCY | Training/evaluation code evidence | REPLACE_RUNTIME_DEPENDENCY |
| 105 | `src/reporting/generator.py` | `8f7770e39d7c7a617128bea2d322c7e7086e6bd4e24ccc8bd703c02b22dab7c5` | ACTIVE_RUNTIME_DEPENDENCY | Executable/import or runtime call evidence | REPLACE_RUNTIME_DEPENDENCY |
| 106 | `src/services/analytics_service.py` | `d64bee6f04618cad2a88b9f1b8d48787bc76011bb83b8d8caf108ab1df710698` | ACTIVE_RUNTIME_DEPENDENCY | Executable/import or runtime call evidence | REPLACE_RUNTIME_DEPENDENCY |
| 107 | `src/services/research_faq_content.py` | `78d9127f8600aecb7e7544fbb446fd66ba7ce8e75538726bdd3b9eb2462f8914` | ACTIVE_RUNTIME_DEPENDENCY | Executable/import or runtime call evidence | REPLACE_RUNTIME_DEPENDENCY |
| 108 | `src/services/research_report_generator.py` | `fc809102927ec224545267ed4499c525c1aff008d63cbef96c222269b70fe5e7` | ACTIVE_RUNTIME_DEPENDENCY | Executable/import or runtime call evidence | REPLACE_RUNTIME_DEPENDENCY |
| 109 | `src/validation/splits.py` | `4d25e6f5de18b4cf816367ddbbd2a806805727fe38bdcf528c27448d9a6c2492` | ACTIVE_TRAINING_DEPENDENCY | Training/evaluation code evidence | REPLACE_RUNTIME_DEPENDENCY |
| 110 | `src/visualization/plotly_charts.py` | `8e879c56bf6366b3e0581c2c5899a549b521ca2b247a92631f55d6e92c8ddd18` | ACTIVE_RUNTIME_DEPENDENCY | Executable/import or runtime call evidence | REPLACE_RUNTIME_DEPENDENCY |
| 111 | `src/visualization/static_charts.py` | `d213f16a63dee13ef15c4fb9f10e4dcc2c8ed077401544422b1e32f389bf88c3` | ACTIVE_RUNTIME_DEPENDENCY | Executable/import or runtime call evidence | REPLACE_RUNTIME_DEPENDENCY |
| 112 | `tests/leakage/test_split_leakage.py` | `f3f10e99158fb86890f862fb5cd09815cb98d7bceb113b926e83dd5a294e59a3` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 113 | `tests/unit/test_archive_pilot.py` | `df683a7433e05e4bc2881ae3c1e03f73d1f1e604eefb652e89bb08b239d81e0c` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 114 | `tests/unit/test_audio_manifest.py` | `07e7b91c7ca1d77342c137b4a4ee1eeff507d3f284596f5524ec5ea2e95d46a8` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 115 | `tests/unit/test_dataset_adapters.py` | `cde28b6eef07abff11ad81d45ac1a5148c8de4bcc2f34f8c340eafe48a683cf8` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 116 | `tests/unit/test_license_parser.py` | `eb73e0304972d19dfee5fdc9f401d6e83a56291bb74a8a43fcf0be16991d8724` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 117 | `tests/unit/test_metadata_parser.py` | `b67783df40ec5a19450272a45f90164873c80222df18521ee712be0d93136f6c` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 118 | `tests/unit/test_release_packaging.py` | `e9c6ec7c0fdf09a98bcdf9c464c7f0e7756a37a1df39064209ff6ef8dadf9416` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 119 | `tests/unit/test_reporting_and_exports.py` | `eba93f223101b3ff9bbc8f0d98812f128d50d98e06a013135b151e386701f163` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 120 | `tests/unit/test_research_faq.py` | `4d78d513bfc5d2c36c0c50c3cfa60c15df49eaa4bc15172938f01d4d94d8f037` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |
| 121 | `tests/unit/test_track_uniqueness.py` | `8960989fabd58bff6d42b966c161a72652bf0d190fffac103d715c85e4696e21` | HISTORICAL_REFERENCE | Lexical MTG match only; no direct executable dependency established | KEEP_HISTORICAL or REMOVE_FROM_FUTURE_RELEASE |

**Inventory validation:** 121 rows. It contains exactly the 121 archive text paths from the prior Phase 2A.7.1 lexical scan.

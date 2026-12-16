# Phase 2A.6 — Owner Decision Register

## Scope and decision rule

This register lists all 19 `HOLD_*` and 77 `EXCLUDE_INTERNAL` entries in the Phase 2A.3 release manifest. It records current worktree hashes, not an approval to distribute. Every row remains release-ineligible. No owner decision was provided or inferred.

The current worktree has 95 of 96 protected-entry hashes matching the Phase 2A.3 manifest. One pre-existing untracked development-workflow file, `.github/modernize/canvas-musicscope-phase-2a1.json`, currently hashes to `4f67f51388ea56e4ff90b7265ce9f4d297ad4232e95ace943bdb43110f75ef37`, while the archive manifest records `e16a7c138e6965430684b3b3c3d0774766d82b0333ae0c5b5a0e49124b4f8806`. During this review, its observed worktree hash changed from `a24f8c5cc735713eee8287846ceea23a440f85ded6c72cf84082d08891838188` to the current hash without an edit by this task. The user directed that the current content be recorded. This operational instruction is not a release approval; the worktree file must not be treated as byte-identical to the archive copy.

Status meanings:

- `PENDING_OWNER_DECISION`: the authorized project owner has not chosen a disposition.
- `RETAIN_HOLD`: technical recommendation only; rights/provenance evidence is still required.
- `RETAIN_EXCLUDE_INTERNAL`: technical recommendation only; do not include the existing file in a public release.
- `Release eligibility = NO`: no file is approved for release by this register.

For license matters, the project owner must obtain qualified rights review where appropriate. Owner approval cannot create rights the owner does not hold or replace missing source evidence.

## 19 held entries

| ID | Archive path | Current SHA-256 | Current class | Evidence / missing evidence | Proposed conservative disposition | Decision-maker | Approval status | Release eligibility |
|---|---|---|---|---|---|---|---|---|
| H01 | `data/manifests/mtg_jamendo_manifest.json` | `6b25c161ef9ed1a74229ac14116d6e923b4a274492ec62b3af5b536dad795271` | HOLD_LICENSE | Local hashes and count stages; authoritative terms, scope, attribution, NC/SA and artifact lineage remain open | RETAIN_HOLD | Owner; qualified rights reviewer | PENDING_OWNER_DECISION | NO |
| H02 | `data/manifests/magnatagatune_manifest.json` | `4b4b1fbaa19054ef38a5b0fbdf103a7b67006116b246ebbf9303d3c195f5d48f` | HOLD_LICENSE | Local metadata hashes; research-only versus CC BY-NC-SA claim and 230/270 artist-count conflict unresolved | RETAIN_HOLD | Owner; qualified rights reviewer | PENDING_OWNER_DECISION | NO |
| H03 | `data/manifests/fma_small_manifest.json` | `5a303562d2e4a10ab2b8fc61c504bb529f6e6473d3e4b03fdc98922f8e4443c0` | HOLD_LICENSE | Local metadata snapshot; metadata license scope, audio separation, provenance and attribution unresolved | RETAIN_HOLD | Owner; qualified rights reviewer | PENDING_OWNER_DECISION | NO |
| H04 | `data/splits/split_audit.json` | `b39a635146dcc88a41471af22a14222581fe531e7c859d099b973d62040403ad` | HOLD_PROVENANCE | Stored audit and code; inputs found but project-code recomputation blocked by sandbox, genre-subset lineage and population gaps unresolved | RETAIN_HOLD | Owner; scientific reviewer | PENDING_OWNER_DECISION | NO |
| H05 | `notebooks/01_dataset_exploration.ipynb` | `876ab8b2990238af98cb646a2f1b514d09d96d2524bb19c1af973ed46bd5700a` | HOLD_PROVENANCE | Notebook and cached outputs; cell input/output lineage, reproducibility, rights, disclosure and attribution review incomplete | RETAIN_HOLD | Owner; scientific and rights reviewers | PENDING_OWNER_DECISION | NO |
| H06 | `outputs/charts/01_dataset_overview.png` | `941ae0b21f7062b98d6eb56918f3bd16b6775b6ed68ed2b28a983fdf0175c43f` | HOLD_PROVENANCE | MTG-derived chart identified; exact inputs, generator, lineage and artifact rights not closed | RETAIN_HOLD | Owner; rights reviewer | PENDING_OWNER_DECISION | NO |
| H07 | `outputs/charts/02_genre_distribution.png` | `8c4dd6b1783ec54ab6b4a43c13b637601eed8eb08da32811c686d168aad1f3b9` | HOLD_PROVENANCE | MTG-derived chart identified; exact inputs, generator, lineage and artifact rights not closed | RETAIN_HOLD | Owner; rights reviewer | PENDING_OWNER_DECISION | NO |
| H08 | `outputs/charts/03_artist_distribution.png` | `56dc2ab355b5aba6d3ac6ffd062c6351d40d55455ad2e50cfaabec18e2a47f31` | HOLD_PROVENANCE | MTG-derived chart identified; exact inputs, generator, lineage and artifact rights not closed | RETAIN_HOLD | Owner; rights reviewer | PENDING_OWNER_DECISION | NO |
| H09 | `outputs/charts/04_license_distribution.png` | `58b5ff246e0881ed3ab4d70b176f910c6dd40dc2f4ceecf0f15416004de4487d` | HOLD_PROVENANCE | Counts/parser observed; chart collapses NC/SA distinctions and needs accurate labels, lineage and rights review | RETAIN_HOLD | Owner; scientific and rights reviewers | PENDING_OWNER_DECISION | NO |
| H10 | `outputs/charts/05_tag_frequency.png` | `43df115b8c2660adec6b28eb281ec61ef9b2b8f0c5e4af54e3c95c0aa6c6d76f` | HOLD_PROVENANCE | MTG-derived chart identified; exact inputs, generator, lineage and artifact rights not closed | RETAIN_HOLD | Owner; rights reviewer | PENDING_OWNER_DECISION | NO |
| H11 | `outputs/charts/06_multilabel_distribution.png` | `b5e0cf2c7f2b68bebba214c389f216a93547196f0b02d33b84c75d55bbe4484a` | HOLD_PROVENANCE | MTG-derived chart identified; exact inputs, generator, lineage and artifact rights not closed | RETAIN_HOLD | Owner; rights reviewer | PENDING_OWNER_DECISION | NO |
| H12 | `outputs/exports/research_provenance.json` | `87482029768b1d57435db8ddc73ce661ce253c0f369d6e68da1cc6c9ef260b35` | HOLD_PROVENANCE | Local source/run metadata; exact field-to-snapshot/output mapping and rights/notice basis incomplete | RETAIN_HOLD | Owner; scientific and rights reviewers | PENDING_OWNER_DECISION | NO |
| H13 | `outputs/reports/dataset_overview.md` | `77dba79c84f2926e2c91cff8195b8f2c7a4eef66f756f4102d0fa3b8cff7967f` | HOLD_PROVENANCE | Generated report and counts; exact input/generator hashes, count definitions and rights incomplete | RETAIN_HOLD | Owner; scientific and rights reviewers | PENDING_OWNER_DECISION | NO |
| H14 | `outputs/reports/final_research_report.html` | `95d1dbd2f6ef289b8626fac3601d871ef86d956ed1cfb4c6bdc4d80376a606b7` | HOLD_PROVENANCE | Generated HTML identified; input lineage, embedded-resource/disclosure, rights and notice review incomplete | RETAIN_HOLD | Owner; scientific, disclosure and rights reviewers | PENDING_OWNER_DECISION | NO |
| H15 | `outputs/reports/final_research_report.md` | `e751db278b2924d110947051f98723fe933f932bda1b73dfe9a76b2b045ddb1c` | HOLD_PROVENANCE | Generated report; count population, exact lineage, rights and attribution incomplete | RETAIN_HOLD | Owner; scientific and rights reviewers | PENDING_OWNER_DECISION | NO |
| H16 | `outputs/tables/verified_license_distribution.csv` | `aac90d222d912f6f6d45b2441cd11becfed89d36d5d2a4496ca646704a045c5d` | HOLD_PROVENANCE | Categories/parser inspected; “verified” is not redistribution permission; lineage, semantics and rights incomplete | RETAIN_HOLD | Owner; scientific and rights reviewers | PENDING_OWNER_DECISION | NO |
| H17 | `outputs/tables/verified_top_genres.csv` | `a9d26ef1480059545d79eda5d6b2c1d4cf47d4b76aef00dfa9f969aa8244a0f4` | HOLD_PROVENANCE | MTG-derived table; generator/input hashes, population, thresholds and artifact rights incomplete | RETAIN_HOLD | Owner; rights reviewer | PENDING_OWNER_DECISION | NO |
| H18 | `outputs/tables/verified_top_instruments.csv` | `65da803fa6d637f5e726805c3939816d35e687a5035cba8431a54d41aacaa3aa` | HOLD_PROVENANCE | MTG-derived table; generator/input hashes, population, thresholds and artifact rights incomplete | RETAIN_HOLD | Owner; rights reviewer | PENDING_OWNER_DECISION | NO |
| H19 | `outputs/tables/verified_top_moodthemes.csv` | `a6540441c89d4e110a9d44317f8c218e50a16cf44ad6ce6b032826d3db63ccfd` | HOLD_PROVENANCE | MTG-derived table; generator/input hashes, population, thresholds and artifact rights incomplete | RETAIN_HOLD | Owner; rights reviewer | PENDING_OWNER_DECISION | NO |

## 77 internal-only entries

Each row remains `EXCLUDE_INTERNAL`, with `PENDING_OWNER_DECISION` and release eligibility `NO`. Category-specific missing evidence is shown by the group code: `D-ENV` local disclosure review; `D-WORK` workflow-data exposure review; `D-PLAN` owner review of planning/backup material; `D-GEN` generation/provenance and disclosure review; `D-AUDIT` accuracy, disclosure and owner review. Proposed disposition is to retain the current internal classification; any sanitized derivative would require a separately authorized review.

| Archive path | Current SHA-256 | Category / missing evidence | Proposed disposition | Decision-maker | Approval status | Release eligibility |
|---|---|---|---|---|---|---|
| `.github/modernize/canvas-musicscope-phase-2a1.json` | `4f67f51388ea56e4ff90b7265ce9f4d297ad4232e95ace943bdb43110f75ef37` | Development workflow metadata; `D-WORK`; hash differs from manifest (`e16a7c138e6965430684b3b3c3d0774766d82b0333ae0c5b5a0e49124b4f8806`) | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `ACCEPTANCE_CRITERIA.md` | `c39d5e0c3fdd15559c980c570bd358a88af5a3107d93866b470121985b12c349` | Backup/planning; `D-PLAN` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `BACKUP_DATASET_AUDIT.md` | `5f92a5aef0423702b11f6ea66a7bd67d7baa24329d106b7deb5b890b12d90b67` | Backup/planning; `D-PLAN` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `BACKUP_DATASET_IMPLEMENTATION_REPORT.md` | `849bc40e2cf1eaa8237431776d9e35a159a25d141130d1f8dc113fca3f3231b0` | Backup/planning; `D-PLAN` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `data/manifests/audio_channel_probe.json` | `95af6918aebfff64043c1dcfa1a1945ec5c34ff337b105707c701d8f389c2f48` | Local environment disclosure; `D-ENV` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `DATASET_CARD.md` | `17a6c43abcfea0f914a4ca4f773a7e5bbabbdc0bbf3b41f552b883f3b08065df` | Project-specific guidance; `D-PLAN` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `docs/MTG_DATASET_ACCESS_REQUEST.md` | `852bfe16b655182ee866df7da8e64f7856d239880eafd9126890dfb802f8980d` | Access request/planning; `D-PLAN` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `docs/PHASE2_PLAN.md` | `67a7793e144b3d3bfde00a1b00bff51ecc3ef8e769f09bf535318f3552943542` | Backup/planning; `D-PLAN` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `docs/USER_GUIDE.md` | `e20501a542376341b23b596253549d129d901626a66ac6e11b25233598bc5ce1` | Project-specific guidance; `D-PLAN` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `outputs/reports/clustering_report.md` | `ed5475d87221997ab0ada49a6924dffdf109b195867378a6ce847909f5afd167` | Unverified generated report; `D-GEN` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `outputs/reports/exploratory_analysis.md` | `aaab17018d27db7bde1cd90e5e4fca8fc4c525f26e7e08fc6d134a2d3f5823c9` | Unverified generated report; `D-GEN` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `outputs/reports/model_evaluation_report.md` | `1d35540782a548e9a55aacb901568a51f396d73c0fed85e1afd77d4f28b1f24a` | Unverified generated report; `D-GEN` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `outputs/reports/pca_report.md` | `be2794a66b8a37f652c5e45bf0a1f4a7d06c3b525fc14d7a96443b086a6b5768` | Unverified generated report; `D-GEN` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `outputs/reports/statistical_analysis.md` | `422ecff3e30afcbe63b11b9ea3bd2bfda049f969e85418f032916309858f7596` | Unverified generated report; `D-GEN` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `PROJECT_SPEC.md` | `f4ffe140ffbb89dcd5d0e239f9c8b5ebc15aea4f007f3842be2f1bc29cdf851e` | Project-specific guidance; `D-PLAN` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/archive_readiness_audit.json` | `2d4d40abba114aa0ccad418921e9688ef9ba046a67e874bdc5c65a95f938b4ed` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/audio_validation.md` | `1ea375187f0855f570cf2172f0d03afdbd1ef5ada6f9e8be3515ce440b849c4b` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/figures/.gitkeep` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | Internal audit placeholder; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/FINAL_GITHUB_RELEASE_EXECUTION.json` | `d26fa40c762b45b7425677013fd190c70ca08aa3edb71aca9821591bc5ac8596` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/FINAL_GITHUB_RELEASE_EXECUTION.md` | `bdc199e48c5fa203242e2dd6c6ff529314c7f7dc71719aaeaa3d249d8e46ad12` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/FINAL_STAGED_RELEASE_AUDIT.json` | `773e55bac0b277ab52a8c7cadd930ce149e424dd3bf417e7153418311e231954` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/FINAL_STAGED_RELEASE_AUDIT.md` | `85b18d86e7c1dfeddc22ff3271d038a8a1e78bb93d0b90d9314bf87a90ab5c42` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/FINAL_VIETNAMESE_RELEASE_READINESS.md` | `671a980c9f9d4e4a1d0b0e6695111fff743a274fe9a1f5f474a0472f482f4519` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/GITHUB_RELEASE_READINESS.json` | `aebc51d13a95de262451f61186a1d710d3688771cbc88d60e3135ad1cc139c46` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/GITHUB_RELEASE_READINESS.md` | `6f71eeee15b869696c3d1f72b525c94b863d19908c38c62168af82ece82b7f4e` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/license_audit.md` | `987870c475ac3618b193443ffd56e8272b45a6696f22fba3c94513fc38342ef3` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/MASTER_IMPLEMENTATION_BASELINE.md` | `4e86adc7abbc4b2aecb7841a871491a7a77c309cabf5af1e6c808abe3fcc566a` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/MASTER_IMPLEMENTATION_FINAL_REPORT.md` | `0f5dcfaf864e3a63bd5d03c65a294da7033e8acab2635178bdab581d8fb03fa8` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/metadata_audit.md` | `1c7a46976030b9fd9bbe18a80540960da408c17ebed0771d1c81a97a0325cb47` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/metrics/.gitkeep` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | Internal audit placeholder; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/multisource/ARCHITECTURE_PROPOSAL.md` | `18cda2a3420f5f76021575496f5ba99063be5f88e2cb7b25f2b60bbdc8459695` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/multisource/IMPLEMENTATION_ROADMAP.md` | `ffbbcd2dbf2c82f3b0dc749017964b93e2e930ddb6b130f4eb3e59923d241367` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/multisource/LICENSE_MATRIX.md` | `d0d5b5867e6f736abbe024918c1d41f225cd7d2411dc8af65d4d5af071079b5f` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/multisource/PHASE_0_AUDIT.md` | `496df0c520639a2faeb4a1457fd2a969c1ef6cd61a7d5298b9063780ba707c9e` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/multisource/PHASE_2A_BASELINE.md` | `d5536a9360a767cfb6072b45d8db9299edecf6cc06fdad1a2d6449cb0476c341` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/multisource/PHASE_2A_EXECUTION_REPORT.md` | `cb89110dd4cc972201b3170425cafa69c1bc33c45a1f06f175aae3d002cabe5e` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/multisource/phase-2a/PHASE_2A_INDEPENDENT_REVIEW.md` | `f194ba09dbd8d9d5be827d8c238d563787b00f34286b5a0d8215382f2b34d996` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/multisource/phase-2a/PHASE_2A1_ENVIRONMENT_DIAGNOSTIC.md` | `2c85b95c92e71d16ab789e34d08e21706a67a8264990d73d34f421eff85e06fc` | Internal audit; `D-AUDIT`; path-scan review also required | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/multisource/phase-2a/PHASE_2A1_REMEDIATION_REPORT.md` | `72c048fc21284b423ab958b3cd45a2562ced0ff6fcd943a7734d7943d42dab28` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/multisource/RISK_REGISTER.md` | `8bbe85f7c947952715653afe5e7225deb4e2245413c356815b773aec3f061cab` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/multisource/SOURCE_AVAILABILITY_MATRIX.md` | `3d2f4fb52983602d52de51337443ff81a89b24e80c91634f210e15f0384a171c` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/multisource/STORAGE_ESTIMATES.md` | `632bfc44eb7895fb9aa6762494289f60bfb2a66aea1265632ae556aa6e419d1f` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE2_1_FINAL_REPORT.md` | `107f9675714e91f5a64d57e18c5e8fb591d150ce6818646b9f612241fe0d7594` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE2_2_FINAL_REPORT.md` | `db0a229d71ba2dedba5dd6ff5f28c55308d8e04894115ab365131d2aa42aaada` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE2_FINAL_REPORT.md` | `8a4b0c77cacfb55901a161810b91a2649c9e62d7d0db01538f239ab6d4963149` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE3_RELEASE_INTEGRATION_AUDIT.json` | `a78283c3b14a08d24bef08e2f8584b9a56f41c3ed244ecb7f0658963eaa36e1f` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE3_RELEASE_INTEGRATION_AUDIT.md` | `2db007109c699f20a5fbdd64c762c4b4a3a454a106e69237a0d46f2d45497f08` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE4_FINAL_STAGED_RELEASE_AUDIT.json` | `cc36d1a7084c5ace968eb695e8df361248cfa059e98045afd209f37354f8e22d` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE4_FINAL_STAGED_RELEASE_AUDIT.md` | `9e94c0ac542838b809d3cc1868d21a612a2df80780441a853ffa2d779cbbdf63` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE5_VISUAL_QA_AUDIT.json` | `d473f16c2e50fd4128a434fd2d7605080a24af104aed76c5338a9a53d0f8a57d` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE5_VISUAL_QA_AUDIT.md` | `18ef765a91a7b226e052f3d7f944728da1ec2bb8f11e19f9c0e7be94fc6f1ab1` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE6_LISTENER_TRENDS_AUDIT.json` | `65fd3112d3b12eb27ccd04b391cca621ef5eb6277162226fc9025488bbe5c78e` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE6_LISTENER_TRENDS_AUDIT.md` | `5e82e457f992375b185bf11751fe9e604612c2ccc553aeb43356dbeb986da716` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE7_ADVANCED_MUSIC_INTELLIGENCE_AUDIT.json` | `8c5c840ae05bf5629e268090cefc891be765359e067cb23e13ec175de40da696` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE7_ADVANCED_MUSIC_INTELLIGENCE_AUDIT.md` | `9fd48517b20e8f9d1e17a55ff06b2f1eae54b2a85f553e4a4fdd79e5c12f2547` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE8_1_ENVIRONMENT_ACCESSIBILITY_AUDIT.json` | `3a90b23f9f68566aa09f38a6dc23591a235214daecfd7b6a5bc267612b67f745` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE8_1_ENVIRONMENT_ACCESSIBILITY_AUDIT.md` | `5048a9e34c12ba17ca3b4f169708a37f92c9b0d88d252c13b1671aee3bcd77a9` | Internal audit; `D-AUDIT`; path-scan review also required | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE8_2_GIT_RECONCILIATION_AUDIT.json` | `a001bfd6a8a1258ace995457aca819e7aa7643f5a0db1a0282c4fcc09bd73db2` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE8_2_GIT_RECONCILIATION_AUDIT.md` | `a8112fb9fefce60815fe55869b20d0c215a6b6ec693315a72836cfa27c6c9add` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE8_3_PLATFORM_COMPATIBILITY_SECURITY_AUDIT.json` | `f7e5be949fa8356ae61d85a85d03dac35fa735718ebcc51cedd76c235784256f` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE8_3_PLATFORM_COMPATIBILITY_SECURITY_AUDIT.md` | `c4b0f91f4c7940073e4a1f50bd94b1ce75065791e84cf2e7e7455ac1850d4ff5` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE8_4_EXPLICIT_STAGING_AUDIT.json` | `2e518c1f73449089ef614d384e3db7c725f9f1f1f8d8d3fe66f7251392f1db71` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE8_4_EXPLICIT_STAGING_AUDIT.md` | `78728b39f126b1032b26af4b357e396ced8534a3fb7085c0fa5fd12902fc1aa7` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE8_5_FINAL_RELEASE_GATE_AUDIT.json` | `eaf41573ed25e788666afa9e92fc030ce6293cf39638ef9f37e81905e6eb65e3` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE8_5_FINAL_RELEASE_GATE_AUDIT.md` | `36455db210074b4425444956bb3fa2363cf909438b15ed0499b9582807010feb` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE8_6_CROSS_PLATFORM_VALIDATION.json` | `5cd0cc79f01e366c8b772b616d9b0241026593fe1fe52c37e2a1a6bd8e5dc559` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE8_6_CROSS_PLATFORM_VALIDATION.md` | `e419720778d9cb518212e405acfa287d50261cf479ffd754213a9cf2eaa74b60` | Internal audit; `D-AUDIT`; path-scan review also required | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE8_INDEPENDENT_SCIENTIFIC_VALIDATION_AUDIT.json` | `f4de3c430b4509c98f7e30e7b45c6126aaf8f525056f7f299c7a2cbe01b4670b` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/PHASE8_INDEPENDENT_SCIENTIFIC_VALIDATION_AUDIT.md` | `c39d7db4698e25457d719661a6cf200c0c3f3432752f1234cc7f52b05c275da7` | Internal audit; `D-AUDIT`; path-scan review also required | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/pilot_integrity_audit.md` | `86f3244676a220df7e46f7cfc84bc086d0c09c667e502d031792e8cb93e2943e` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/RESEARCH_FAQ_IMPLEMENTATION_AUDIT.json` | `83a5a762bec0582850e3c7ac8f08779140f9c279636d2532e57704b32ed9512b` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/RESEARCH_FAQ_IMPLEMENTATION_AUDIT.md` | `1547b92a1383ce3f8c62055b6d2fe01faab4c83e8a127727de098af541f711ca` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/STREAMLIT_DEPLOYMENT_AUDIT.json` | `d3b06b79c84a83d4a7986311ec053556cad88d82b9c197316654a5a2ca98a26f` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/STREAMLIT_DEPLOYMENT_AUDIT.md` | `5478600c040a29858b16114ab4bd679fe2006ab5fd0bfffdd0c0637f578b373a` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/VIETNAMIZATION_AUDIT.json` | `249250f200fbd544ad488b970ba75efdb67a23e9e2b1f0c157b58c779eb08de0` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `reports/VIETNAMIZATION_AUDIT.md` | `a4559c40c593af8e48c1f293adfdd53154e5c866bd0f355549ee623b3e0c18af` | Internal audit; `D-AUDIT` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |
| `RESEARCH_PLAN.md` | `5205695cf342d2bb6a13d7b0dfc620d63479cf990fdafcc815292c02e58f3be6` | Backup/planning; `D-PLAN` | RETAIN_EXCLUDE_INTERNAL | Owner | PENDING_OWNER_DECISION | NO |

## Decision outcomes still required

1. For H01-H03, obtain authoritative, artifact-relevant rights evidence and decide whether the source manifests and any derived outputs remain excluded or can be considered after a qualified review.
2. For H04-H19, decide whether to retain internal-only/hold status or authorize a new evidence-backed review. No existing hash, “eligible” classification, or report count supplies approval.
3. For each of the 77 internal files, decide whether the original remains excluded; any sanitized derivative requires a separate content review, provenance, hash, and explicit owner approval.
4. Resolve the one hash mismatch for `.github/modernize/canvas-musicscope-phase-2a1.json` by recording which byte version is authoritative for internal records. Do not silently overwrite or reclassify either version.

Until written decisions and required evidence are supplied, all 96 rows stay pending and ineligible. Phase 2B and any release-candidate work remain blocked.

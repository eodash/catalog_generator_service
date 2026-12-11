# Changelog

## [0.3.0](https://github.com/eodash/catalog_generator_service/compare/v0.2.1...v0.3.0) (2026-12-11)


### Features

* add resilience handling, async single-flight builds, timeouts, and update dependencies ([a073403](https://github.com/eodash/catalog_generator_service/commit/a073403d8027b2fca454a61a134157f2d8af037c))
* added threading to avoid conflicts with parallel requests, made sure commits are loaded in a clean state ([77a4581](https://github.com/eodash/catalog_generator_service/commit/77a458168f624903c8096422976994e8e1a947e5))
* added version ([0eca1d8](https://github.com/eodash/catalog_generator_service/commit/0eca1d8b09e871cb01af2496b5571d6fabd3d280))
* adding better error/warning detection passing it back in the response ([ef79533](https://github.com/eodash/catalog_generator_service/commit/ef795333688624fb16861bcb9ad8439dd40358e2))
* adding possibility to configure repo specific secrets ([fd09839](https://github.com/eodash/catalog_generator_service/commit/fd098398d4b71a51c1ec96abbabaf2eee0ca789e))
* better handling of modified files; fix: missing libraries, cors, others ([25690ee](https://github.com/eodash/catalog_generator_service/commit/25690eeb629862067aa907a1cbbdd75c0d38fa82))
* implemented empty catalog generation when no files modified, updated readme ([c419782](https://github.com/eodash/catalog_generator_service/commit/c41978245e9ad94539f7936d3d39f0e5de9bcd9f))
* implemented refresh flag for catalog ([9176e63](https://github.com/eodash/catalog_generator_service/commit/9176e635fd99b64d0be5963014594509195dbb01))
* making sure to use parquet flag for generation ([076060b](https://github.com/eodash/catalog_generator_service/commit/076060b7e741db29715326a408649b8f28053549))
* pinning of eodash_catalog adding generation of requirements with pip-tools ([4afd25f](https://github.com/eodash/catalog_generator_service/commit/4afd25f40d28e57aa8752a349d674c5f90f98c40))
* trying to better extract errors; feat: added workflow for building container ([b2cb3c6](https://github.com/eodash/catalog_generator_service/commit/b2cb3c6cd19e0da1a3a69e10106d6891d4b5b4f6))


### Bug Fixes

* bump eodash_catalog to 0.5.8 ([fc438bb](https://github.com/eodash/catalog_generator_service/commit/fc438bbdcbcdd855a230a788e02720986931542e))
* changing authentication approach against github, added logging ([87fcf11](https://github.com/eodash/catalog_generator_service/commit/87fcf11f2d9be9e321304b5ca08657d6da969679))
* **ci:** pass tags as environment variable to fix multiline bash loop ([87f62f9](https://github.com/eodash/catalog_generator_service/commit/87f62f9482fd8fc41bcb250ca01bdd19255c1156))
* improved detection of files to be included in build ([046e4c9](https://github.com/eodash/catalog_generator_service/commit/046e4c96e072bb4016343e0c1e88053aa56e5fdc))
* improved detection of files to be included in build if they are being modified ([c810a87](https://github.com/eodash/catalog_generator_service/commit/c810a87e3b778600f593303fe317869eb4ed805f))
* reformulated change detection logic ([96f2619](https://github.com/eodash/catalog_generator_service/commit/96f26195a5ead58a2a1275c56050aaf429d61507))
* test imports ([35eebdb](https://github.com/eodash/catalog_generator_service/commit/35eebdb3e0417eada6a6fabf069da0c7abd3e8df))
* update eodash_catalog to 0.6.1 ([4a454b2](https://github.com/eodash/catalog_generator_service/commit/4a454b212d5053653c54898d84e3ff635e04b558))


### Performance Improvements

* optimize memory retention with repo closing, malloc_trim, and arena limits ([55284a9](https://github.com/eodash/catalog_generator_service/commit/55284a9131168e1676855c1dfd135ceb16a5c149))

## [0.2.1](https://github.com/eodash/catalog_generator_service/compare/catalog-generator-service-v0.2.0...catalog-generator-service-v0.2.1) (2026-12-11)


### Bug Fixes

* **ci:** pass tags as environment variable to fix multiline bash loop ([87f62f9](https://github.com/eodash/catalog_generator_service/commit/87f62f9482fd8fc41bcb250ca01bdd19255c1156))


### Performance Improvements

* optimize memory retention with repo closing, malloc_trim, and arena limits ([55284a9](https://github.com/eodash/catalog_generator_service/commit/55284a9131168e1676855c1dfd135ceb16a5c149))

## [0.2.0](https://github.com/eodash/catalog_generator_service/compare/catalog-generator-service-v0.1.13...catalog-generator-service-v0.2.0) (2026-12-11)


### Features

* add resilience handling, async single-flight builds, timeouts, and update dependencies ([a073403](https://github.com/eodash/catalog_generator_service/commit/a073403d8027b2fca454a61a134157f2d8af037c))
* added threading to avoid conflicts with parallel requests, made sure commits are loaded in a clean state ([77a4581](https://github.com/eodash/catalog_generator_service/commit/77a458168f624903c8096422976994e8e1a947e5))
* added version ([0eca1d8](https://github.com/eodash/catalog_generator_service/commit/0eca1d8b09e871cb01af2496b5571d6fabd3d280))
* adding better error/warning detection passing it back in the response ([ef79533](https://github.com/eodash/catalog_generator_service/commit/ef795333688624fb16861bcb9ad8439dd40358e2))
* adding possibility to configure repo specific secrets ([fd09839](https://github.com/eodash/catalog_generator_service/commit/fd098398d4b71a51c1ec96abbabaf2eee0ca789e))
* better handling of modified files; fix: missing libraries, cors, others ([25690ee](https://github.com/eodash/catalog_generator_service/commit/25690eeb629862067aa907a1cbbdd75c0d38fa82))
* implemented empty catalog generation when no files modified, updated readme ([c419782](https://github.com/eodash/catalog_generator_service/commit/c41978245e9ad94539f7936d3d39f0e5de9bcd9f))
* implemented refresh flag for catalog ([9176e63](https://github.com/eodash/catalog_generator_service/commit/9176e635fd99b64d0be5963014594509195dbb01))
* making sure to use parquet flag for generation ([076060b](https://github.com/eodash/catalog_generator_service/commit/076060b7e741db29715326a408649b8f28053549))
* pinning of eodash_catalog adding generation of requirements with pip-tools ([4afd25f](https://github.com/eodash/catalog_generator_service/commit/4afd25f40d28e57aa8752a349d674c5f90f98c40))
* trying to better extract errors; feat: added workflow for building container ([b2cb3c6](https://github.com/eodash/catalog_generator_service/commit/b2cb3c6cd19e0da1a3a69e10106d6891d4b5b4f6))


### Bug Fixes

* bump eodash_catalog to 0.5.8 ([fc438bb](https://github.com/eodash/catalog_generator_service/commit/fc438bbdcbcdd855a230a788e02720986931542e))
* changing authentication approach against github, added logging ([87fcf11](https://github.com/eodash/catalog_generator_service/commit/87fcf11f2d9be9e321304b5ca08657d6da969679))
* improved detection of files to be included in build ([046e4c9](https://github.com/eodash/catalog_generator_service/commit/046e4c96e072bb4016343e0c1e88053aa56e5fdc))
* improved detection of files to be included in build if they are being modified ([c810a87](https://github.com/eodash/catalog_generator_service/commit/c810a87e3b778600f593303fe317869eb4ed805f))
* reformulated change detection logic ([96f2619](https://github.com/eodash/catalog_generator_service/commit/96f26195a5ead58a2a1275c56050aaf429d61507))
* test imports ([35eebdb](https://github.com/eodash/catalog_generator_service/commit/35eebdb3e0417eada6a6fabf069da0c7abd3e8df))
* update eodash_catalog to 0.6.1 ([4a454b2](https://github.com/eodash/catalog_generator_service/commit/4a454b212d5053653c54898d84e3ff635e04b558))

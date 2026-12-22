# v8.1 — overlay update
Apply over the complete existing v8.0.5 repository, not as a replacement repository. Preserve collections, media, atlas JSON history, relations.py, existing workflows and other files absent from the supplied update ZIP.

Homepage: removes chronology controls and Selected cards; automatically replays existing recorded states with memory layers; reduced-motion visitors see latest state. Research: static project pages, optional methodology/results, local video and gallery. CMS fields added. Existing explicit entry layout overrides remain in force; remove `layout: entry` from research entries to use the new default.

Semantic analysis: existing scripts/build_atlas.py already computes snapshots offline. Run `python scripts/build_atlas.py` from the full repository after content changes, with the existing dependencies and model cache, then commit assets/atlas. No inference service required. Review existing GitHub workflows separately: they were not included in the supplied ZIP. No automated local publishing integration added. Video field expects a direct media file, not a YouTube watch page.

Validation: JavaScript syntax and YAML parsing checked; full Jekyll build and browser rendering not verified because the supplied ZIP is an overlay missing the base repository and data.

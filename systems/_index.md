---
type: index
tags: [os, systems]
---
# Systems — How the OS Operates

The *how* behind the contract. [[CLAUDE|CLAUDE.md]] states the invariants; these docs hold
the procedure. Load the one you need.

| System | Covers |
|--------|--------|
| [[systems/agentic-operating-model\|agentic-operating-model]] | How work flows through the OS: skills → agents → memory; the SendMessage coordination model; when to swarm |
| [[systems/engine\|engine]] | Pluggable headless runtimes: Claude is the default adapter; meta-cli fan-out; run artifacts → `memory/raw/` |
| [[systems/memory-layer\|memory-layer]] | The `raw → wiki → output` discipline, promotion, and federation with project vaults |
| [[systems/config\|config]] | The three config levels (framework schema · instance estate `meta-os.config.json` · deployment) and the `meta-os.` namespace; [[systems/meta-os.config.schema.json\|meta-os.config.schema.json]] is the machine-readable contract |
| [[systems/scrum-harness\|scrum-harness]] | The agile process: the backlog's declared authority, ceremonies, sprint lifecycle (driven by [[skills/agile-process/SKILL|agile-process]]) |
| [[systems/swarm-harness\|swarm-harness]] | Parallel multi-lane execution model (driven by [[skills/agile-swarm/SKILL|agile-swarm]]) |
| [[systems/pipeline\|pipeline]] | The swarm as an autonomous closed loop, model and specification in one: one meaning for *lane*; the five stations under one WIP cap, pooling with fairness and the sizing rules; the PO's stories and the envelope; admission and planning; lane and pipe states with their controls; the two usage windows and the lane cap; screens, commands and gauges; the watchdog; the record repository; configuration; the acceptance examples. Numbers marked *(proposal)* until the PO decides |
| [[systems/pipeline/_index\|pipeline/]] | The evidence behind it, dated and kept as written: the queueing analysis ([[systems/pipeline/queueing-model.py\|queueing-model.py]] reproduces its tables) and the control spike with its prototype |
| [[systems/ontology\|ontology]] | The vault's type system made explicit: note types, tags, relations ([[systems/ontology.yaml\|ontology.yaml]] is the machine-readable contract) |
| [[systems/interface-layer\|interface-layer]] | Layer 3 contract: what the dashboard reads, how it triggers runs, ontology-driven rendering |
| [[systems/interface-extensions\|interface-extensions]] | Layer 3 roadmap: the common agentic-dashboard widget set evaluated against the contract — verdicts, new read surfaces, phasing |
| [[systems/repo-docs\|repo-docs]] | Entry READMEs as a distributed knowledge base: the one-home rule, graduated onboarding structure, one runnable example per procedure, public/private link boundary; decision-record naming, numbering and index |
| [[systems/distribution\|distribution]] | Two repositories, one tree split by path: an instance is a private repository cloned from the framework, with the instance paths instantiated by `scripts/bootstrap.sh`; a second checkout clones the instance and runs the same script; framework paths update by `scripts/upgrade.sh`; the two gate-enforced ownership rules, the template-drift report, the container layout, per-project delivery targets |
| [[systems/packs\|packs]] | Skill packs: core stays generic; domain skill sets mount as pinned pack submodules from a curated registry and are linked into `skills/` beside the framework's own ([[systems/packs.yaml\|packs.yaml]]); the pack/discipline vocabulary and what a discipline adds to a plain skill (rigor standard + ledger); pack conformance and inter-pack dependencies ([[systems/pack.schema.json\|pack.schema.json]] is the machine-readable manifest contract); the improvement loop by which a discipline evolves |
| [[systems/pack-strategy\|pack-strategy]] | The thesis behind packs: a pack = a codified discipline (method + rigor + portability); the evidence-disciplined-work niche the coding-born ecosystem leaves open, and why meta-os is built to fill it |

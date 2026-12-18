# Provenance & Attribution

Origin and license of every skill in `skills/`. The repository as a whole is MIT
([LICENSE](LICENSE)); third-party-derived content remains under its original MIT copyright,
noted below. Last verified: 2026-08-29.

## Skill provenance

| Skill(s) | Origin | License | Notes |
|----------|--------|---------|-------|
| `skill-builder` | **Original** — this project; replaced a vendored copy on 2026-08-29 | MIT | Rewritten from nothing against this framework's own contract: the trigger-not-summary description, progressive disclosure, the index + provenance rows a skill is not finished without, when a skill belongs in a pack instead, and the discipline five-part shape it hands to `pack-builder`. No upstream text survives. |
| `infoviz` | **Original** — this project | MIT | Encodes published practitioner canon (Kirk, Cleveland & McGill, Munzner, Bertin, the FT *Visual Vocabulary*, Lima) as a decision procedure; sources are cited in `references/bibliography.md`, none vendored. Complements Anthropic's `dataviz`, which owns palette and chart chrome. **Pack candidate** — it is a domain discipline rather than OS machinery, and belongs in an information-visualisation pack when one exists. |
| `graphify` | [Graphify Labs](https://github.com/safishamsi/graphify) · [graphify.net](https://graphify.net) — safishamsi | MIT | Vendored at v0.9.5 (2026-07-04). Update via `pip install -U graphifyy && graphify install --platform claude` — writes through the `~/.claude/skills/graphify` symlink into this repo |
| `agile-process`, `agile-swarm` | **Original** — this project; **moved** to [meta-discipline-agile](https://github.com/meta-agentic/meta-disciplines/tree/main/plugins/meta-discipline-agile) | MIT | Extracted from core when the skill library was slimmed to generic-only; mount as the `agile` pack (org: meta-agentic) |
| `multi-engine` | **Original** — this project; invokes sibling [meta-cli](https://github.com/meta-agentic/meta-cli) | MIT | Standing multi-provider surface; see `systems/engine.md` |
| `bootstrap-instance` | **Original** — this project | MIT | First-run onboarding conversation for a fresh instance. Written against this repo's own `systems/distribution.md`; since the instance template was folded into `instance-template/` it hands the mechanical part to `scripts/bootstrap.sh`. Added 2026-07-04. No upstream, no third-party copyright notice. |
| `pack-builder` | **Original** — this project | MIT | The pack-authoring meta-discipline; written against `systems/packs.md` + `systems/pack-strategy.md` and ships the `resources/discipline-pack/` skeleton. Added 2026-07-10. No upstream, no third-party copyright notice. |
| `infoviz` | **Original** — this project; concept attribution only | MIT | Chooses the visual form before anything is drawn. Synthesised from published literature (Kirk; Cleveland & McGill; Munzner; Bertin; the FT *Visual Vocabulary*; Lima), cited in `references/bibliography.md` — no code or text vendored. Added 2026-07-20. No upstream repo, no third-party copyright notice. |

## Removed third-party skills

Until 2026-08-29 this repository carried skills derived from
[claude-flow / Ruflo](https://github.com/ruvnet/claude-flow) (rUv, MIT). None ships in the
current tree. They remain in the git history, so [LICENSE](LICENSE) keeps their notice.

## Framework docs, scripts and the instance template

`systems/`, `templates/`, `agents/_index`, `instance-template/` (the former
`meta-os-instance-template` repository, folded in here with its `packs.sh` as the single
home of that script), `scripts/`, `hooks/`, `CLAUDE.md`, and all `_index.md` files are
**original** to this project (MIT). The three-layer model follows
[chaseAI's Agentic OS](https://www.chaseai.io/blog/agentic-os-skill-backbone-not-dashboard)
(concept attribution, no code); the memory flow follows Karpathy's `raw → wiki → output`
LLM-wiki pattern.

## Maintenance rules

- **Adding a skill:** record its origin + license here in the same commit. No skill enters
  `skills/` without a provenance row.
- **Prefer a mount to a copy.** If a procedure already exists upstream, the answer is a pack
  in `systems/packs.yaml`, not a vendored file — vendoring buys a maintenance burden and a
  provenance problem in exchange for a local copy that ages. `graphify` remains the one
  vendored exception, and only because it ships a real update path (below).
- **Vendored upstreams** (graphify) are snapshots — local edits are allowed
  (e.g. our `agile-*` parameterization), but note significant divergence in the table.
- Third-party copyright notices must be preserved in [LICENSE](LICENSE).

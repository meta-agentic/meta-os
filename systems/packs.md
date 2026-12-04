---
type: system
tags: [os, system, distribution, packs]
---
# Skill Packs

The framework core stays **generic by construction**: it ships only the skills that are
part of the OS itself (bootstrapping, skill authoring, graph, hooks, verification).
Everything that encodes *a* process rather than *the* OS — an agile method, a swarm
lab, a third-party skill collection — is a **pack**: a separate repo, mounted into an
instance on demand, individually pinned and updatable.

Packs are also how the OS stays **domain-agnostic**: a software-delivery estate mounts
the agile pack, a research instance might mount a literature-review pack, a
systems-engineering instance a requirements/trade-study pack — same core, different
opinions. Zero packs is a fully supported install.

For *what* makes a good pack and *where* the strategic opportunity is (codified
disciplines beyond software), see [[systems/pack-strategy]]. To *author* one, use the
[[skills/pack-builder/SKILL|pack-builder]] skill. Same philosophy as the
[[systems/distribution|framework mount]] itself; packs just apply it per-domain.

## Vocabulary — pack, discipline, registry name

One thing, two names: **pack** is the *mechanism* (a mountable, pinned tree of skills) and **discipline** is what a good one *contains* (a method + a rigor standard + portability — [[systems/pack-strategy]]). A pack has **one name**, the same everywhere: the registry key, `pack.yaml` `name:`, the `.packs/<name>` mount, `packs.sh <command> <name>`, `depends:`, the key in an instance's `.packs.yaml` and, for the first-party packs, the Claude plugin name. For a first-party discipline that name is `meta-discipline-<x>`, the name of its directory in the disciplines monorepo (`meta-discipline-agile`, `meta-discipline-math`, `meta-discipline-physics`, `meta-discipline-swe`, `meta-discipline-agents`); a third-party pack keeps the key it is registered under. The authoring skeleton follows the same rule (`pack-builder/resources/discipline-pack/`). Where these docs say *pack*, read *a discipline packaged for mounting*.

**Renamed keys (deprecation, one minor version).** The first-party packs were keyed by a short discipline name before this rule (`agile`, `advanced-math`, `physics`, `software-engineering`, `agents`, `visualization`). Each registry entry keeps its old key in `renamed-from:`, so an instance still keyed by one keeps working: `check`, `apply` and `config` read the entry it has and warn once per old key (`deprecated pack key: 'agile' is now 'meta-discipline-agile'`), and `config` accepts either spelling. `scripts/packs.sh migrate` converts the instance: the manifest entry (config block and all) moves to the new key and a mounted submodule is moved to `.packs/<new>` (`git mv`), then `sync` relinks. It refuses an instance that holds both keys of one pack rather than merge them. It moves the mount first and rewrites the manifest last, so a failed move changes nothing and a re-run finishes a half-done one. The second `check` is clean and silent. The `renamed-from:` rows are removed after the next minor version.

## What a discipline adds to a skill

A skill is one codified workflow — a method, executable, discoverable. A discipline is a
*set* of them plus the two things that make an agent a practitioner rather than a
step-follower, and both are **per-skill**, not pack-level prose:

| | A plain skill | A skill inside a discipline |
|---|---|---|
| **Method** | numbered steps | the same steps, with `config.<knob>` referenced inline where a choice changes the procedure |
| **Standard of rigor** | usually absent | **required** — what "done right" means, stated as rules that *reject* something |
| **Evidence** | free-form output | **a named ledger** with a concrete filled-in example, able to read *fail* |
| **Boundaries** | implicit | the sibling skill it defers to, named in the intro |
| **Portability** | the author's conventions, welded in | method in the pack, choices in the instance (config · profiles · overrides) |

[[systems/pack.schema.json|pack.schema.json]]'s `per_skill` block is the checkable form
of that right-hand column, and `resources/discipline-pack/skills/SKILL.template.md` in
[[skills/pack-builder/SKILL|pack-builder]] is the shape to copy. The rigor standard and
the ledger are what [[systems/pack-strategy]]'s *checkable* test cashes out to: without
them a pack is a prompt pile with a manifest.

## What a pack is

A git repo carrying `SKILL.md` folders. The mount resolves a pack's skills two ways:

- **`.claude-plugin/plugin.json` present** → its `skills[]` list is **authoritative**
  (honours the author's own inclusions/exclusions — e.g. a `deprecated/` or `personal/`
  category the manifest omits stays unmounted).
- **otherwise** → `SKILL.md` is discovered **recursively at any depth**, so both flat
  (`skills/<name>/`) and category-nested (`skills/<category>/<name>/`) collections work.

The skill's mounted name is its folder basename. A pack MAY also carry `agents/`
(engine agent definitions, `*.md`) and `hooks/` (hook scripts). No special manifest is
required — existing third-party skill collections, and Claude Code plugins, qualify
as-is.

## Mount model (in the instance)

- A mounted pack lives at `.packs/<name>/` — a **pinned git submodule**, dot-folder so
  Obsidian doesn't index it directly; the pack is reached through its links.
- **A pack inside a monorepo.** A first-party pack is a directory of the disciplines monorepo, not a repository of its own. Its registry entry (or its manifest entry, which wins) carries `path: plugins/<name>`, and `repo:` names the monorepo. `packs.sh add` mounts the repository at `.packs/<name>` as a **sparse submodule** (git's cone mode, down to `path:`; a git without sparse-checkout gets the whole tree, which only costs space) and reads the pack from `.packs/<name>/<path>`: its `pack.yaml`, its skills, its `agents/` and `hooks/`, and `config`. A sibling pack's skills in the same repository are never this pack's. Two packs of one monorepo are two mounts, each pinned on its own; the pin is the monorepo commit. The registry's `path:` describes the registry's repository: a mount made from another one (an instance mounted before the monorepo, from the pack's own repository) is the whole pack, and an explicit `path:` in the manifest applies to any mount. `migrate` renames such a mount's key and says that it is still the old repository; moving it is `remove` then `add`. A refused `add` (a `path:` the repository does not have) takes the half-added submodule back out. `check` refuses a mount that does not have its `path:` (after a pin move, say), and a `path:` that climbs with `..` or has an empty segment is refused outright.
- `skills/` is the framework's own folder, and the pack skills are **linked into it**
  beside the framework's real skill folders, as per-skill relative symlinks.
  `scripts/packs.sh sync` places them (and lists them in `.git/info/exclude`, so they
  are never committed); re-run after a framework upgrade or a pack bump.
- **Collision rule: the framework wins.** A pack skill whose name collides with a core
  skill (or an earlier pack's) is skipped with a warning — deterministic, no shadowing.
  **Exception — a depended-upon skill never fails quietly.** If the skipped name is one
  that another mounted pack declares in `depends[].for`, the warning becomes an **error**:
  the mount stops and names both claimants. A silently skipped dependency leaves the
  dependent pack citing a skill that isn't there, which surfaces later as an agent
  confidently improvising the discipline it was supposed to defer to.
- Mounting also enriches the **project-local `.claude/` engine surface** —
  `.claude/skills/` mirrors `skills/` (sessions inside the instance discover
  everything with zero global setup; portable to containers/remote), pack `agents/`
  link into `.claude/agents/`, pack `hooks/` are **staged** at `.claude/hooks/<pack>/`.
  **Hooks are never auto-wired into `settings.json`** — a hook is executable code, so
  enabling one is an explicit, per-hook user decision, always.
- Machine-global discovery (`~/.claude/skills/<name>`) remains available and chains
  through `skills/` to wherever the skill really lives — a framework folder or a pack link.

## Installing a pack as a plugin

The first-party packs are also published as Claude Code plugins, through the `meta-agentic` marketplace (repository `meta-agentic/meta-disciplines`). Each plugin carries its pack repository's name: `meta-discipline-agents`, `meta-discipline-agile`, `meta-discipline-math`, `meta-discipline-physics`, `meta-discipline-swe`. Installing one takes two commands in a session:

```text
/plugin marketplace add meta-agentic/meta-disciplines
/plugin install meta-discipline-agile@meta-agentic
```

Installed at the default `user` scope, a plugin leaves nothing in the checkout: no `.packs/<name>` submodule and no link in `skills/`, so `scripts/packs.sh list` does not show it and no pin enters the instance's history. The other scopes do write to it: `--scope project` records the plugin in the checkout's `.claude/settings.json`, which is shared with everyone who clones it, and `--scope local` in `.claude/settings.local.json`.

**What the gate trusts is the registry, whichever way a pack arrives.** A skill catalogued in `skills/_index.md` resolves when it has a folder in `skills/` (the framework's own, or the link a mount places), or when a mounted pack ships it in its own tree (found as `packs.sh` finds it, whether or not `sync` has linked it), or, while that pack is not mounted, when a pack the registry lists with `status: available` names it in `provides:`. An uninitialised submodule — the empty `.packs/<pack>/` of a CI checkout that does not fetch submodules — is not mounted. A mounted pack answers for itself, so one that stopped shipping a catalogued skill is reported. The second rule is what lets a catalogued pack skill resolve in the framework repository, which mounts nothing, and in a checkout that gets its packs as plugins. A name no installable pack provides is still `index-phantom`; a `planned` pack provides nothing, since `packs.sh add` refuses to mount it. A registry the gate cannot read, a `provides:` that is not a list, and a row of the catalog's pack-provided table it cannot parse are findings of their own: the check fails closed, and an unreadable registry is never accepted as baseline debt.

**A pack installed both ways is discovered twice.** The plugin's skills are namespaced by the plugin (`meta-discipline-agile:agile-process`), the mount's are not (`agile-process`, through `skills/` and `.claude/skills/`), so a session lists both, and the two copies are pinned independently: the plugin by the version installed from the marketplace, the mount by its submodule commit.

## The registry — [[systems/packs.yaml|packs.yaml]]

The curated list offered at bootstrap ([[skills/bootstrap-instance/SKILL|bootstrap-instance]]
asks which packs to mount). Curation bar for an entry:

- **Provenance named** — `first-party` or `third-party` with the real upstream repo;
  never a silent fork or vendored copy.
- **License known** (or explicitly marked verify-before-use).
- **Public-safe** — a pack must carry no instance data; the privacy boundary applies to
  packs exactly as it does to the framework.

Custom packs outside the registry mount with `packs.sh add <name> <repo-url>` — allowed,
but reported as unregistered/unverified when added.

## Lifecycle

| Action | Command (instance) | Effect |
|--------|--------------------|--------|
| Mount | `scripts/packs.sh add <name> [url]` | submodule at `.packs/<name>` + link re-sync |
| Unmount | `scripts/packs.sh remove <name>` | submodule removed + link re-sync |
| Upgrade | `scripts/packs.sh update [name]` | pin bump (reviewable commit) + re-sync |
| Inspect | `scripts/packs.sh list` | mounted packs, pins, skill counts |
| Rebuild | `scripts/packs.sh sync` | regenerate the pack links in `skills/` + `.claude/` |
| Reconcile | `scripts/packs.sh apply` | make mounts match the instance's `.packs.yaml` manifest |
| Configure | `scripts/packs.sh config <pack> [key]` | resolve a pack's parameters (instance `config:` over `pack.yaml` defaults), validate enums |

Pins are commits: upgrading a pack is a deliberate, diffable change in the instance's
history — never an ambient drift.

**Declarative selection / headless installs.** The instance's `.packs.yaml` is the
desired-state list; `add`/`remove` maintain it, `apply` reconciles to it
(idempotent). A container entrypoint or CI can therefore install packs with no
conversation at all: write the manifest (e.g. from a feature flag like
`METAOS_PACKS=agile,superpowers` on first run) and run `apply`. The selection lives in
the vault, so it survives image upgrades and re-applies on every boot.

**A pack installed as a plugin.** An instance that gets a pack as a Claude Code plugin rather than as a mount declares it in `.packs.yaml` with `install: plugin`, and keeps its `config:` block where it was:

```yaml
packs:
  meta-discipline-agile:
    install: plugin                               # no submodule, no links
    plugin: meta-discipline-agile@meta-agentic    # optional — the registry's `plugin:` is the default
    config:
      profile: scrum
```

`install: submodule` is the default; any other value, an empty one included, is refused by `check`, `apply` and `config`, never read as a mount. For a plugin entry `check` expects no mount: it reports a submodule still recorded for it (a gitlink, which any clone would check out again — remedy `git rm .packs/<name>`) and an entry that names no plugin, and `apply` refuses on the same findings rather than mount the pack again. A populated `.packs/<name>` that is not recorded is the leftover `git pull` leaves in every other checkout once a commit removed the submodule: `apply` does not refuse it, its `sync` drops the leftover's links, and `check` warns with the remedy (`rm -rf .packs/<name>` and its module gitdir). `sync` links nothing from a plugin pack; `list` shows it as plugin-installed, and `remove` refuses it, since its entry carries the config; `config` resolves the instance's values against the `pack.yaml` of the installed plugin, exactly as for a mount. The plugin is found by `scripts/plugin_root.py`: `$CLAUDE_PLUGIN_ROOT` when it is that plugin from that marketplace, otherwise the `installPath` that `plugins/installed_plugins.json` in the Claude Code config directory (`$CLAUDE_CONFIG_DIR`, default `~/.claude`) records for it, a project-scoped install winning over a user one inside its own project. Where the plugin is not found, `config` still prints the instance's own values and warns once, naming the cause (not installed, a recorded `installPath` with nothing there, an unreadable record) and that defaults and validation are unavailable; it never fails for that, so a skill reading its config keeps working. Two limits: a project-scoped install counts only when its `projectPath` is the directory `config` runs in (the instance root), not an ancestor of it; and whether the plugin is enabled (`enabledPlugins` in the settings) is not consulted, only whether it is installed. The plugin's version is whatever Claude Code installed: no pin enters the instance's history.

## Parameterisation — method vs. opinion

A pack that hardcodes its author's conventions just relocates opinion; the contract is
that packs separate three things:

1. **Method (invariant)** — what the pack *is*: the ceremony structure, the lane model,
   the review discipline. Lives in the pack's skills, versioned with the pack.
2. **Parameters (chosen per instance)** — names, trackers, cadences, repos. A pack
   documents its knobs in its README; the instance sets them in `.packs.yaml` under the
   pack's `config:` block (it's the one desired-state file packs already own):

   ```yaml
   packs:
     meta-discipline-agile:
       config:
         space: acme
         tracker: jira          # jira | local | none
         mirror-repo: you/scrum-mirror
   ```

   Skills read config-first and fall back to their documented defaults; placeholders in
   a pack's docs (`<SPACE>`-style) name the keys that resolve from this block.
3. **Conventions (overridable)** — branch rules, DoR lists, commit formats. Packs ship
   them as *data* (files the skills read) with instance-side overrides winning, additive
   merge — the same template-chain semantics the OS uses elsewhere. Hooks remain opt-in
   per hook, always, regardless of configuration.

Packs MAY ship **profiles** — named convention bundles (e.g. a Scrum-with-tracker
profile vs. a lightweight Kanban profile) selected via `config: profile: <name>` — so
"choose a methodology" is a one-line decision, and "change it" is an edit to instance
data, never a fork of the pack.

## Conformance — the manifest contract

[[systems/pack.schema.json|pack.schema.json]] is the machine-readable contract for a
pack's `pack.yaml`: required keys, the `config` key shape (`default` / `one_of` /
`doc`), `depends` / `provides`, and — in its `required_files` block — the files a
conformant pack ships. [[skills/pack-builder/SKILL|pack-builder]] carries the matching
skeleton at `resources/discipline-pack/`.

The convention is deliberately checkable rather than prose-only, because prose drifts:
the structure documented before this contract existed had already fallen behind what the
shipped packs carried, and a pack authored from the doc came out wrong. **Validate the
manifest, then mount it** — reading another pack by eye is how the drift propagates.

**Config keys are written in block form**, one key per block with `default:` / `one_of:` /
`doc:` beneath it — *not* as an inline `{ … }` map. `doc:` is required and its prose
contains commas, which a comma-split inline map cannot carry, so the inline shape cannot
express a conformant key at all. It survives only as a legacy shape the mount still reads.

Three rules the schema encodes that are easy to get wrong from examples alone:

- **Every skill emits a named ledger** with a filled-in example, and the ledger must be
  able to say *no* — a rigor standard with no failing reading is decoration.
- **Profiles are optional.** Ship them only for genuine methodology variants; a pack with
  one mode says so instead of inventing a split to look like its siblings.

### The gate — who actually checks this

The contract above is enforced by a program, on every pull request, in every pack's own
repository. That matters more than it sounds: a checklist applied once by a reviewer at
merge time establishes conformance for one commit and never again, so a pack drifts and
nothing says so.

**One checker, one home.** `scripts/validate_pack.py` in the framework repo is the only
pack conformance checker in the estate. It validates `pack.yaml` against
[[systems/pack.schema.json|pack.schema.json]], applies the `required_files` checklist
(including the per-skill shape), validates any `meta-os.config.json`, and runs the
**estate-neutral scan** — a pack is published on its own, so it must carry no tracker
key, no absolute machine path, and no name of whoever authored it. A pack never vendors
a copy: point the script at a checkout and it reads the contract from the framework.

```bash
python3 scripts/validate_pack.py ../meta-discipline-<name>
```

**The LICENSE exemption.** A copyright holder's name in `LICENSE` is *not* an instance
identifier — that is the ratified reading, and it lives in the checker rather than in a
review comment. The gate reads the holder out of the pack's own `LICENSE` and then hunts
that exact string through every other file, so the exemption is narrow in both
directions: the holder in `LICENSE` passes, the same holder in a skill file fails, and a
tracker key inside `LICENSE` fails like anywhere else.

**Adopting it costs one file.** A pack repository adds
`.github/workflows/pack-conformance.yml` containing nothing but a call:

```yaml
name: pack conformance
"on":
  pull_request:
  push:
    branches: [main]
jobs:
  conformance:
    uses: meta-agentic/meta-os/.github/workflows/pack-conformance.yml@main
```

Make that job a required check and the pack's acceptance criteria are re-checked on
every change. The reusable workflow takes `pack-path` (for a pack that is not at the
repository root), `framework-ref` (pin a tag or SHA to decide for yourself when the
contract moves), `python-version` and `strict`.

The gate's own fixture packs — one conforming, one deliberately violating — live in the
framework's `tests/fixtures/`, so a change that weakens the contract fails the
framework's build rather than passing quietly.

## Dependencies between packs

Packs reuse each other: the physics pack consumes the math pack's `dimensional-analysis`,
`measurement-uncertainty` and `numerical-verification` rather than redefining units,
π-groups, uncertainty propagation and numerical error. That relationship is declared in
the depending pack's `pack.yaml` and mirrored in its registry entry (so it can be resolved
*before* the repo is cloned):

```yaml
depends:
  - name: meta-discipline-math
    for: [dimensional-analysis, measurement-uncertainty, numerical-verification]
    reason: "units homogeneity, Buckingham π, uncertainty propagation and the result record, numerical uncertainty — not duplicated here"
```

The dependency's own manifest declares the other side of the contract:

```yaml
provides: [dimensional-analysis, mathematical-rigor, measurement-uncertainty, numerical-verification]   # the public surface (here, the part depended on)
```

**Resolution semantics** — deliberately thinner than Maven/Gradle:

| Concern | Rule | Why |
|---------|------|-----|
| Version | **Names only; no ranges.** | A mounted pack is a *pinned submodule* — the instance's commit pin is the version. A range would fight the pin, and mediating two ranges against one submodule has no sound answer. |
| Transitivity | Resolved transitively by name against the registry; `add <pack>` mounts missing dependencies and reports each one it added. | Mounting must not require the adopter to hand-walk a graph. |
| Missing | **Hard failure**, naming what is missing and which registry entry would supply it. | A pack whose dependency is absent is not degraded, it is broken. |
| Cycles | Rejected at validate time. | Two packs that need each other are one pack. |
| Removal | `remove <pack>` refuses while a mounted pack depends on it; removing the dependents first (or an explicit cascade) is the path. | Silent orphaning is how a working instance breaks a week later. |
| Optional | `optional: true` deps are **reported, never auto-mounted** — for a skill only reachable under a non-default profile. | Auto-mounting on a profile the estate doesn't use is unrequested surface. |
| Collision | A collision on a depended-upon name is an **error** (see the mount model above). | The one case where the warn-and-skip default hides a real break. |

Pins stay the unit of upgrade: bumping a dependency is `packs.sh update <dep>` in the
instance, a reviewable commit, exactly as for any other pack. Nothing here introduces a
resolver that can change what is mounted without a diff.

## Evolving a discipline — the improvement loop

The lifecycle table above is the *consumption* side (how an instance takes a new pin);
this is how the discipline itself gets better. Skills improve **structurally, not by
memory** ([[skills/_index]]) — a discipline adds one thing to that loop: **the ledger is
the evidence stream.** A rigor standard runs keep waiving, or a ledger column that is
always empty, is a finding about the discipline, not about the run.

1. **Observe in the instance.** Per-run [[templates/skill-note|skill-notes]] roll into the
   one standing [[templates/skill-learnings|skill-learnings]] note per skill
   (`memory/wiki/skills/<skill>-learnings.md`). Learnings never live in a pack repo —
   they are instance experience, and packs are public-safe by construction.
2. **Classify before editing** — which layer is actually wrong decides where the change
   goes, and getting this wrong is how a pack turns back into one shop's dogma:

   | Symptom | Layer | Where the fix lands |
   |---------|-------|---------------------|
   | Every estate practising this discipline would want it | **method** | edit the skill in the pack |
   | Only this estate wants it | **parameter** | a `config:` knob (or a knob that already exists) |
   | A coherent *other* way to practise the discipline | **profile** | a new `profiles/<name>.md` — never a fork |
   | A distinct method the pack doesn't cover | **scope** | a new skill; re-run the three-part test first |
   | Another pack already codifies it | **dependency** | `depends:` + cite by wikilink, never a second copy |
3. **Change it upstream.** Fold the generalized learning into the pack repo as a reviewed
   change, then delete it from the instance note. Editing `.packs/<name>/` in place is a
   detached submodule change — the next update discards it.
4. **Re-verify before publishing.** `pack.yaml` still validates against
   [[systems/pack.schema.json|pack.schema.json]]; the changed skill still emits its named
   ledger and can still say *no*; `skills/_index.md` gained its row; the skill was driven
   once end-to-end in a clean instance clone ([[skills/pack-builder/SKILL|pack-builder]]
   Step 6).
5. **Adopt deliberately.** Instances take the improvement with `scripts/packs.sh update
   <pack>` — a pin bump, a reviewable commit. Nothing improves ambiently: the estate
   chooses when the discipline changes under it.

Retiring or renaming a skill runs the same loop in reverse, and keeps a deprecation row
for one minor version naming what supersedes it (as the framework does under Migration
below) — another pack may name that skill in `depends[].for`, where a silent
disappearance becomes an agent improvising the discipline it was meant to defer to.

## Not packs, still worth knowing

Some widely-used resources don't mount as packs and shouldn't be forced into the
model: **awesome-lists** (skill *directories* — browse them to find pack candidates),
**anthropics/claude-cookbooks** (notebooks/patterns, not SKILL.md folders),
**modelcontextprotocol/servers** (MCP servers — connect them via engine config, not
mounts), **ccusage** (a CLI utility; the dashboard's usage widget covers the same logs
natively). The registry keeps a comment block of such non-pack resources and of
candidates awaiting provenance verification.

**claude-flow / Ruflo belongs on that list too, and the reason is worth recording** — it
was carried as `status: planned` on the assumption that it would one day mount as the pack
replacing this framework's vendored copies. Verified 2026-08-29, it will not:

| Finding | Consequence |
|---------|-------------|
| 359 `SKILL.md` files at **282 unique names** — `swarm-orchestration` appears four times, `sparc-methodology` four | Recursive discovery would mount hundreds of skills and resolve dozens of self-collisions by mount order |
| Its `.claude-plugin/plugin.json` declares `mcpServers` and carries **no `skills[]` paths** | The manifest branch is authoritative when the file exists, so `pack_skill_dirs` finds nothing: the mount resolves to **zero skills**, silently |
| It ships its own installer (`npx @claude-flow/cli@latest init`) | The supported path already exists and is opt-in |

A registry entry that mounts nothing is worse than no entry, because it fails as success.
The general rule this makes explicit: **a manifest without `skills[]` is not a skill
collection** — check what a candidate's manifest actually declares before listing it, since
the presence of the file alone switches the mount onto the authoritative branch.

## Migration

Skills extracted from the framework core reappear as packs (first: the agile set; then
the vendored third-party cluster flagged in `PROVENANCE.md`, which becomes registry
pointers at real upstreams instead of vendored copies). Each extraction carries a
deprecation row in the framework release notes for one minor version, naming the pack
that now provides the skill.

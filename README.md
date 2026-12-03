<!--
===============================================================================
file_id: SOM-DOC-11025-v1.0.0
name: README.md (SoMaCoSF/somacomarchy-plugins)
description: The super repo README: the SoMaCoSF Omarchy plugin fleet's linking index and maintenance home. This repo holds no plugin code; fleet.json and this README are the fleet's registry, pointing at each plugin's own repo.
project_id: SOMACOMARCHY
category: doc
tags: [omarchy, plugins, fleet, super-repo, index, somacomarchy]
created: 2026-12-02
modified: 2026-12-02
version: 1.0.0
===============================================================================
-->

# somacomarchy-plugins

The SoMaCoSF plugin fleet for Omarchy, indexed in one place. The legos
compose: every plugin in this fleet shares one chat call, one memory, and
one update discipline, and this repo is where the fleet is maintained.

**This repo holds no plugin code.** Each plugin lives in its own repo (one
plugin per repo, manifest at the root: that is how `omarchy plugin add`
works). This repo holds the registry: `fleet.json` for machines, this
README for people. It deliberately has **no root `manifest.json`** and is
not itself a plugin; pointing `omarchy plugin add` at this repo fails
validation by design, and that is not a bug.

```mermaid
flowchart LR
  SR["somacomarchy-plugins<br/>fleet.json + README (this repo)"] --> MP["Manager panel<br/>somacomarchy.manager"]
  SR --> PG["somacomarchy.somacosf.com<br/>fleet home"]
  MP -->|reads fleet.json| SR
  TES["omarchy-tessera"] --> BOX["an Omarchy box<br/>~/.config/omarchy/plugins/"]
  RYD["omarchy-remove-your-data"] --> BOX
  CON["omarchy-conversation"] --> BOX
  MEM["omarchy-imbuuid-mem"] --> BOX
  FOR["omarchy-forma"] --> BOX
  MAN["omarchy-manager"] --> BOX
```

Status words used here and in `fleet.json`: **device-proven** means
installed and exercised on a real Omarchy machine; **pushed** means
published to its repo, not yet installed on a device as a fleet build;
**built** means a complete package with tests green, not yet installed on
a device; **design** means a design record and skeleton only, nothing to
install yet.

## The fleet

### Tessera (`somacomarchy.tessera`): v0.12.0, device-proven

The local model seat: installs and runs the Tessera (Qwen) server on
loopback and serves as the fleet's plugin installer control panel. Every
chat surface in the fleet talks to the endpoint this plugin runs.

- Repo: https://github.com/SoMaCoSF/omarchy-tessera
- Install: `omarchy plugin add https://github.com/SoMaCoSF/omarchy-tessera --enable`
- Note: the repo currently serves v0.11.0. v0.12.0 is the local tranche
  (billing traces, the update contract) and lands in the repo when it is
  pushed.

### Remove Your Data (`somacomarchy.removeyourdata`): v0.5.0, device-proven

The data broker removal campaign, run on the person's own machine: roster,
cases, drafts and clocks, with a panel chat that conducts intake and
proposes engine commands one tap at a time. Nothing is ever sent by the
panel; drafts leave the machine only by the person's own hand.

- Repo: https://github.com/SoMaCoSF/omarchy-remove-your-data
- Install: `omarchy plugin add https://github.com/SoMaCoSF/omarchy-remove-your-data --enable`
- Note: the imbued build (v0.5.0: the chat, the update contract, the patch
  queue) lives on branch `imbuement-first-class`. A default install takes
  the default branch; check out `imbuement-first-class` in the installed
  folder for the imbued build.

### Conversation (`somacomarchy.conversation`): v0.1.0, built

The fleet's standalone chat panel: thread-aware conversation with the
local model through the Tessera server, with the memory layer in the loop
and its settings owned by the panel.

- Repo: https://github.com/SoMaCoSF/omarchy-conversation
- Install: `omarchy plugin add https://github.com/SoMaCoSF/omarchy-conversation --enable`

### Memory (`somacomarchy.imbuuid-mem`): v0.1.0, built

The fleet's memory: an append-only, IMBUUID-keyed store (SQLite) that the
surfaces write to. Every record carries the surface it came from, so the
records of one thread, one service, or one provenance layer can be pulled
exactly, as a selection rather than a search.

- Repo: https://github.com/SoMaCoSF/omarchy-imbuuid-mem
- Install: `omarchy plugin add https://github.com/SoMaCoSF/omarchy-imbuuid-mem --enable`

### Forma (`somacomarchy.forma`): v0.2.0, built

Geometry authoring for the rederive and hall lanes: the forma engine
wrapped as a service and panel, evaluated transactionally with a measured
receipt on every run. Its chat adapter proposes scripts and runs, one tap
to execute; geometry intent toward the headless Blender lane stays a
stated proposal, never a fake execution.

- Repo: https://github.com/SoMaCoSF/omarchy-forma
- Install: `omarchy plugin add https://github.com/SoMaCoSF/omarchy-forma --enable`

### Manager (`somacomarchy.manager`): v0.1.0, built

The fleet's own panel: reads this repo's `fleet.json` and shows every
plugin in the index with its installed state, then installs and updates
them from one surface, one verdict line per action.

- Repo: https://github.com/SoMaCoSF/omarchy-manager
- Install: `omarchy plugin add https://github.com/SoMaCoSF/omarchy-manager --enable`

### Imbue Seat (`somacomarchy.imbue-seat`): v1.0.0, built

Seats the Imbue app itself on a stock Omarchy install. Package route, no
plugin repo: its `install-seat.sh` does the seating, and the debug Imbue
binary it installs is a build artifact carried in no repo (its
ARTIFACT.json and SHA256SUMS are the record).

### Imbue Theme (`somacomarchy.imbue-theme`): design

The Imbue theme for Omarchy: design record and theme payload, with
Infomarchy as the wallpaper layer and the bridge plugin still at design.
Nothing to install yet.

### Also in the fleet

Anime (`somacomarchy.anime`) is part of the fleet; its repo is private and
is not linked here.

## Shared contracts

The fleet composes because the plugins share contracts, not just a home:

- **Update contract (SOM-DOC-11016):** every plugin checks and applies
  updates the same way, with typed states (current, available, ahead,
  unknown with a reason) and one honest verdict line per apply.
- **Chat contract (SOM-DOC-11018):** one native chat call any surface can
  make, with a per-plugin context adapter (what the model may see, under
  that plugin's own rules) and tap-to-run proposals executed by the host
  plugin's own verbs.
- **The manager panel** is the fleet's control surface for both: it reads
  the registry in this repo and works the contracts from one place.
- **The memory layer** (the Memory plugin above) is the fleet's log:
  surface-keyed, append-only, the record every other piece can point at.

## Maintaining this index

This repo is the fleet's maintenance home. The rules:

1. A plugin's version or status changes here **in the same commit** that
   changes it in the plugin's own repo: edit `fleet.json` and this README
   together, never one without the other.
2. `fleet.json` is the shape two readers depend on: the manager panel
   reads it at runtime to build its fleet list, and
   somacomarchy.somacosf.com renders its registry from the same shape.
   Entry keys: `id`, `name`, `version`, `status`, `repo`, `install`,
   and `note` when a route needs a sentence of explanation.
3. When a plugin's repo is created, moves, or is renamed, update its
   `repo` and `install` here in the same commit.
4. Status words mean what the definitions above say. A status is a claim
   about evidence, not a hope: device-proven requires a device run.

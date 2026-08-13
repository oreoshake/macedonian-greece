# Macedonian Greece

A Civilization VII mod adding **Macedonian Greece** as a selectable Antiquity civilization
that fields all three Macedonian unique units — Hoplites, Phalangites and Pezhetairoi —
alongside the Greek civic tradition.

Vanilla Greece is left completely untouched and remains separately playable.

## Design

Macedon is granted `TRAIT_GREECE` in addition to its own `TRAIT_MACEDON`. In the base game
`TRAIT_GREECE` is a pure content key — it gates the Greek civics tree, the Acropolis quarter,
the Odeon and Parthenon, the Greek traditions and the Hoplite, and is not tied to
`CIVILIZATION_GREECE`. Inheriting it gives Macedon that entire kit without duplicating a
single row, so `TRAIT_MACEDON` carries only the two new units.

## Civilization ability

**Forced March** — +1 Movement for Army Commanders, while they have Units packed into them.

Macedon inherits Greece's unique *content* but deliberately **not** Greece's ability. It does
not have `TRAIT_GREECE_ABILITY`, so it gets no Demokratia: no influence per endeavor, no
culture from sanctions or projects, no city-state tourism and no +30% wonder production.

That is a balance decision. Carrying Greece's full kit *and* two extra unique units made the
civ clearly overtuned, and Macedon under Philip and Alexander was a monarchy rather than an
Athenian democracy. Forced March replaces it with something deliberately modest that suits
Alexander's campaigns and adds mobility rather than raw combat strength.

This was first written as +1 Army Commander unit capacity, which turned out to be worthless:
commander capacity is capped at 6 engine-side, with no data table exposing it, so the bonus was
swallowed entirely once a player took the Logistics promotion. Movement has no such ceiling.

`EFFECT_ARMY_ADJUST_MOVEMENT_RATE` adjusts the *army's* movement, so the bonus applies only
while units are packed into the Commander — a lone Commander moves at its own rate. The base
game words its equivalent tradition as "Movement for Fleets and Armies" for the same reason.

The unique buildings and the Acropolis quarter are kept. They are gated on `TRAIT_GREECE` —
the same trait that grants the Hoplite — so removing them would mean giving up one of the three
unique units, unless those three base-game rows are re-gated onto a new Greece-only trait.

## Units

| Unit | Tier | Combat | Cost | Maint. | Replaces |
|---|---|---|---|---|---|
| Hoplite | 1–3 | 20/25/30 | — | — | inherited from Greece, unchanged |
| Phalangite | 2 | 25 | 90 | 3 | *nothing — additive* |
| Phalangite II | 3 | 30 | 145 | 4 | *nothing — additive* |
| Pezhetairoi | 2 | 25 | 115 | 5 | Chariot |
| Pezhetairoi II | 3 | 30 | 170 | 6 | Horseman |

The Hoplite already occupies the whole infantry replace chain (Warrior → Spearman → Phalanx),
so the Phalangite is deliberately additive. That is what lets Macedon field all three at once.

**Phalangite** — +2 when adjacent to a Phalangite or a Hoplite; +2 against Cavalry; suffers a heavier flanking penalty when
defending.

**Pezhetairoi** — exerts Zone of Control and ignores enemy Zone of Control; can move after
attacking; does not lose Combat Strength defending while embarked; +5 attacking an enemy that
is flanked ("Hammer and Anvil"); increased flanking bonus ("Companion Charge").

**Hoplite** — unchanged, except it now also gains +2 when adjacent to a Phalangite.

The Hoplite and Phalangite adjacency bonuses are separate modifiers so the combat breakdown
names the unit actually standing there rather than always reading "Adjacent Hoplite". They
**stack by design**: a unit adjacent to both receives both, for +4. This is an accepted trade —
the engine offers no way to suppress one without also losing the per-unit labelling.

## Known limitations

### Unit portraits are blank

The large unit portrait in the unit-actions panel and the army panel renders as a black box
for the Phalangite and Pezhetairoi.

Mods cannot ship 3D models — unit art lives in packaged `.blp` archives, and the developer
documentation states `UpdateArt` "won't be useful for modders until art tools are released".
This mod works around that with `VisualRemaps`, which successfully borrows the Spearman and
Numidian Cavalry models, so **the units render correctly on the map**.

The portrait, however, is a live 3D render rather than an icon:

```js
// base-standard/ui/unit-actions/unit-actions.js:664
WorldUI.requestPortrait(unitType, unitType, ...);
this.portraitImage.style.backgroundImage = `url("live:/${unitType}")`;
```

It resolves models by raw unit type and does not consult the visual-remap layer that the world
renderer honours. There is no portrait table in the gameplay schema and no data hook anywhere
in the shipped files, so this cannot be fixed with data. It is fixable with a UI decorator
(JavaScript patching `unit-actions.js` and `army-panel.js`), which is deliberately not shipped
— it would break whenever those panels are restructured by a game update.

Everything else is unaffected: map flags, unit tooltips, the tech tree, the Civilopedia and all
rules text use the mod's own generated icons and display correctly.

### One civ background lookup is blank

The civilization crest and the loading/card backgrounds **are** supplied by the mod, through
`IconDefinitions` contexts `DEFAULT`, `BACKGROUND` (1080 and 720) and `BACKGROUND_VERT` — the
same contexts the base game declares for every civ.

One backdrop lookup still cannot be reached. The shell derives it by hardcoded string
convention from the civilization type:

```js
// core/ui/utilities/utilities-image.js:352
url('blp:civ_sym_${civName.split("CIVILIZATION_").pop().toLowerCase()}')
// core/ui/shell/create-panels/create-game-model.js:65
`bg-panel-${civId.replace("CIVILIZATION_", "").toLowerCase()}`
```

That lookup bypasses the icon database entirely, so no `IconDefinitions` row can redirect it.
The base game's own "Random" entry is blank for exactly the same reason.

The generated civ art is abstract — a gradient with a Vergina Sun watermark and faint sarissa
shafts — rather than the painted scenes Firaxis ships. It reads as deliberate rather than
missing, and `tools/generate-icons.py` regenerates it if you want to change it.

### Deviations from the spec

`AGENTS.md` describes several mechanics the modifier system cannot express exactly:

| Spec | Shipped |
|---|---|
| Phalangite melee attack at range 2 | Replaced with "Sarissa Wall" (+3 vs 2+ adjacent enemies). `Range` is inert unless `RangedCombat` is also set, which would have made the unit a ranged unit |
| Phalangite 2× flanking penalty | Flat −2 flank defence — the engine's flanking value is not exposed as a global parameter |
| Pezhetairoi +2 flanking bonus | +50% — the effect takes a `Percent` argument, not a flat amount |
| Pezhetairoi +5 when flanked by **2 or more** | Fires at 1 or more — the requirement has no count argument |
| Army Commander sharing a tile counts as 2 | **Not implemented** — not expressible in the modifier system |
| Hoplite/Phalangite adjacency is a single +2 | **Deliberately stacks to +4** when adjacent to both, chosen so the combat breakdown can name the neighbouring unit. Suppressing one bonus is not expressible: `inverse="true"` silently never matches on `REQUIREMENT_PLOT_ADJACENT_FRIENDLY_UNIT_TAG_MATCHES` (no shipped content uses it that way), and there is no `REQUIREMENTSET_TEST_NONE` — only `TEST_ALL` and `TEST_ANY`. The alternative was a single shared modifier with a generic "Phalanx Formation" label |

## Layout

```
macedonian-greece/
  macedonian-greece.modinfo
  config/config.xml            shell: civ selection, unique items, leader bias
  data/                        civ definition, units, modifiers, tech unlocks, icons, remaps
  text/en_us/                  localization
  texture/                     generated icon art (imported, see below)
  tools/generate-icons.py      regenerates texture/ — dev only, excluded from the upload
```

Icons are generated procedurally rather than hand-drawn, so they can be re-tuned by editing
`tools/generate-icons.py` and re-running it. Imported files must be referenced as
`fs://game/<mod-id>/<path>` — omitting the mod-id segment fails silently with no load error.

## Building

Copy the `macedonian-greece/` folder into:

```
%LOCALAPPDATA%\Firaxis Games\Sid Meier's Civilization VII\Mods\
```

`.modinfo` changes are only read at boot, so a full restart is required — returning to the
main menu is not enough.

To produce a clean Steam Workshop upload folder:

```
powershell -ExecutionPolicy Bypass -File .\Export-WorkshopContent.ps1
```

### Abilities are granted when a unit is built

Unit abilities are attached at spawn, not re-evaluated each turn. A unit that already exists
when the mod is installed or updated will **not** gain abilities added since it was trained.
When testing a change to an ability, train a fresh unit or start a new game — an existing unit
showing no bonus is usually staleness, not a broken modifier.

## Troubleshooting

`%LOCALAPPDATA%\Firaxis Games\Sid Meier's Civilization VII\Logs\` holds `Database.log`
(schema and foreign-key errors), `Modding.log` (which action groups applied) and `UI.log`
(failed resource loads — note it records failures only, never successes).

Setting `CopyDatabasesToDisk 1` in `AppOptions.txt` makes the game dump its live databases to
`Debug\*.sqlite` after loading, which is the only reliable way to confirm what a mod's rows
actually became.

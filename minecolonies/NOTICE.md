# MineColonies buildings, converted to Building Gadgets 2

**Download:** `MineColonies_BG2.zip` from this repository's Releases (9,452 templates, 23 styles).
Unzip it to get `MineColonies/<style>/<category>/<building>.txt`. `index.json` here lists every file with its size and materials.

## Source and license

These templates are **modified versions** of the building blueprints that ship with
[MineColonies](https://github.com/ldtteam/minecolonies) (blueprints in `src/main/resources/blueprints/minecolonies/`),
which are licensed under the **GNU General Public License v3.0**. These converted versions are distributed
under the same license (see `LICENSE` at the root of this repository).

Original work © the MineColonies team (ldtteam) and its schematic builders, including AravanFox (Fortress, Birch, Wicked),
Carlansor (Medieval styles), Cugo24 (Dark Oak, Birch, Warped), JohnReiher (Acacia, Jungle, Space Wars),
Thaylar (Asian, Caledonia) and LunaDragonStar, plus everyone credited in MineColonies' ABOUT file.
This project is not affiliated with or endorsed by MineColonies.

## What was changed (converted 2026-12-19 from MineColonies 1.1.1420 for 1.21.1)

- Structurize "keep existing" placeholders → removed (air).
- Solid, fluid and tag placeholders → stone.
- Hut blocks and decoration controllers → stone, marking where the real hut goes.
- Colony waypoints and construction tape → removed.
- Retexturable Domum Ornamentum blocks → vanilla stairs, slabs, walls, fences, doors, trapdoors or full blocks in the material recorded in
  each block's texture data. When no vanilla stairs or slab exists in that material, the nearest-colour one is used.
- Block contents (racks, chests, signs) are not kept: copy-paste templates cannot carry them.
- Each template is anchored on the blueprint's hut position, so the hut spot lands on the block you paste at.

**Corresponding source:** the original blueprints are in the MineColonies repository linked above. The converter is
`scripts/mc_convert.py` in this repository (`python3 scripts/mc_convert.py minecolonies-<version>.jar out.zip`).

Pasted buildings are decorative copies. They are not working colony buildings: build those with MineColonies itself.

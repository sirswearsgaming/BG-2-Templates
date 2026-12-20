---
name: bg2-templates
description: Read, check, convert, preview and build Minecraft Building Gadgets 2 copy-paste templates (.txt) for ATM10 (1.21.1 NeoForge), including old 1.12–1.16 Building Gadgets files and MineColonies/Structurize blueprints. Use when the user shares a BG2 template, asks for a build to paste, wants templates converted, joined, re-anchored, re-coloured or previewed, or works on their template library.
---

# Building Gadgets 2 templates

Everything here was worked out on a real ATM10 server and tested in game. The scripts are in
`scripts/`, the file formats in `reference/formats.md`, and the pack's block list in
`data/blocks_atm10.json.gz` (51,727 blocks from 210 mods: id, name, shape, average texture
colour, valid properties). Read `reference/formats.md` before writing a template by hand.

## Tools (run with `python3 -I scripts/<tool>.py`)

| Tool | Does |
|---|---|
| `info.py FILE/FOLDER [--json]` | Format, box, 100k check, fill %, materials, blocks that paste empty, blocks not in the pack |
| `convert_bg1.py OLD.txt OUT.txt` | Old Building Gadgets (1.12–1.16, header + base64 body) → BG2 |
| `reanchor.py IN OUT --top-center/--bottom-center/--corner/--offset x,y,z` | Move the paste point |
| `preview.py OUT.html FILES…` | Self-contained 3D preview page (publish as an artifact) |
| `mc_convert.py JAR/FOLDER/FILE OUT.zip [--filter text]` | MineColonies / Structurize blueprints → BG2 templates |
| `bg2read.load(path)` / `bg2write.write(path,name,blocks)` | Library calls for custom work: `blocks` is `{(x,y,z): (block_id, {props})}` in paste-relative coordinates |
| `blocklib` | `color(id)`, `props(id)`, `exists(id)`, `nearest(rgb, suffix='_stairs')` |
| `examples/assemble_isle2.py` | Worked example: align scanned pieces, fill a missing section, round clipped edges, split under 100k with one shared anchor |

## Rules that matter in game

- **The 100k limit counts air.** Every space in the box is stored. Trim empty space; split big builds into pieces that share one anchor.
- **Paste point:** each block goes to (looked-at block).above() + its position. Positions can be negative. Tell the user which way a template extends and whether it hangs down.
- **Multi-piece builds:** give every piece the same origin, and tell the user to set the gadget's anchor (H) on one marker block, then paste all pieces without rotating between them. The marker usually gets buried, so the anchor matters.
- **Copy-paste never keeps block contents:** chests, barrels, Lootr chests, signs, spawners, racks, FramedBlocks/Copycats/Domum textures all paste blank. Only the Cut & Paste Gadget with a *redprint* keeps them (redprints load only into that gadget, need a unique name, are used up on load; admins can `/buildinggadgets2 redprint give <name> <player>`).
- **Template Manager buttons:** Paste = clipboard → template; Load = template → gadget; Save = gadget → template; Copy = template → clipboard. Pasting overwrites, so nothing needs clearing.
- **Materials from storage:** radial menu → Bind Inventory → shift-right-click a block with an inventory (AE2: a Wireless Access Point).
- **Write valid states:** keep only properties the block really has (`blocklib.props`), give pillars an axis, wall sides `none/low/tall`, standing vs hanging lanterns. Hanging lanterns need a solid block above them, or they pop off.
- **Vanilla light has no colour.** Coloured lanterns only tint the light with shaders.
- Lights the user can place but the gadget may not: `minecraft:light` (admin `/give`).

## Working method

1. **Read first.** Run `info.py` on whatever the user hands over. Check the format, the box against the limit, the fill, empty-pasting blocks and blocks missing from the pack.
2. **Show before handing over.** For any new or changed build, make a 3D preview (`preview.py`, or a custom three.js page) and let the user react. Keep a stone-only render while the shape is being decided, then apply the palette.
3. **Design with real blocks.** Pick blocks the pack has (`blocklib.exists`). When re-colouring, keep counts within the user's stock and show a material list.
4. **Export and verify.** Write with `bg2write.write`, re-read with `info.py`, and confirm the counts match before sending.
5. **Explain the paste:** where it lands, which way it extends, the anchor for multi-piece builds, and what will paste empty.

## Techniques that worked

- **Hollowing:** keep cells within distance ≤ 2 (26-neighbour) of outside air as the shell, and empty the rest.
- **Joining scans:** pieces copied from different corners don't share coordinates. Match one piece's top layer outline against the next piece's bottom layer, shifting within ±10 to find the best overlap. Pieces copied with the same corner and box size are already aligned horizontally.
- **Missing sections:** blend the signed-distance fields of the two outlines over N layers. Choose N so the equivalent radius √(area/π) keeps growing at the same rate as the layers above and below.
- **Clipped faces** (an island wider than its copy box): extend each edge cell outward by up to 3 blocks, wider near the top. Continue the terrain from the cut edge, tapering it down.
- **Floating look:** a glowing block at each hanging point, with soft cloud puffs of white stained glass and cobwebs around it, of varied sizes. Leave the light clear below and on its sides.
- **MineColonies:** "keep existing" placeholders become air; solid placeholders become stone; huts become stone. Retexturable Domum blocks become vanilla pieces in the material recorded in the block's `textureData` (slot 1 for shingles and stairs, slot 2 for timber-frame infill).

## Template library page

The user keeps a library artifact. Each entry has a preview data file (visible blocks and colours only), an exact copy of the template, and a catalog row (name, category, tags, size, materials, warnings, notes). Large sets (the 9,452 MineColonies buildings) are bundled per style as base64 gzip `.txt` files, because the artifact host won't serve `.gz`, and are loaded on demand. When adding builds, re-run the same pipeline and update the catalog rather than rebuilding the page.

# BG-2-Templates

Free, public **Building Gadgets 2** templates and tools for **All The Mods 10** (Minecraft 1.21.1, NeoForge).
Everything here is GPL-3.0: use it, change it, share it, and keep it open.

## What's here

| Folder | What |
|---|---|
| [`templates/`](templates/) | Floating islands, island parts, structures and original designs (floating base, sky bridge), with a catalog |
| [`minecolonies/`](minecolonies/) | 9,452 MineColonies buildings converted to BG2. The download is in **Releases**; source and license are in NOTICE.md |
| `SKILL.md`, `scripts/`, `reference/`, `data/` | A Claude skill plus Python tools: read, check, convert, re-anchor, preview and build templates |

## Pasting a template in game

1. Open a `.txt` file and copy all of it.
2. In the Template Manager, put the gadget in the top slot and a template or paper in the bottom slot. Press **Paste**, then **Load**.
3. Bind the gadget to your storage: radial menu → **Bind Inventory**, then shift-right-click an inventory (for AE2, a Wireless Access Point).
4. Look at a block and paste. For builds in several pieces, set the anchor (**H**) once and paste every piece from it without rotating.

Things to know:
- The 100k limit counts air.
- Copy-paste never keeps what's inside blocks (loot, signs, spawners, racks).

## The tools

Python 3; numpy and scipy are needed only for the assembly example.

```
python3 scripts/info.py templates/                  # size, 100k check, materials, warnings
python3 scripts/convert_bg1.py old.txt new.txt      # old 1.12-1.16 Building Gadgets -> BG2
python3 scripts/reanchor.py in.txt out.txt --top-center
python3 scripts/preview.py preview.html a.txt b.txt # 3D preview page
python3 scripts/mc_convert.py minecolonies-<version>.jar MineColonies_BG2.zip
```

## The Claude skill

Download `bg2-templates.skill` from **Releases** and add it on Claude's Plugins page (**Add → Upload plugin**), if your account allows it.
After that, Claude knows the template formats, the paste rules and these tools.

## Made with AI

This project was built with help from Claude (Anthropic). [`AI_DISCLOSURE.md`](AI_DISCLOSURE.md) says what the player made and what AI made.

## License

GPL-3.0 (see `LICENSE`). The MineColonies templates are modified versions of MineColonies' own GPL-3.0 blueprints; credits and changes are listed in [`minecolonies/NOTICE.md`](minecolonies/NOTICE.md).
The block data comes from a scan of the ATM10 mod jars.

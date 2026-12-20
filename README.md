# bg2-templates

A Claude skill, plus Python tools, for **Building Gadgets 2** copy-paste templates on the
**All The Mods 10** (Minecraft 1.21.1, NeoForge) modpack.

## What it does

- **Reads and checks** templates: size, the 100k limit (which counts air), materials, and blocks that paste empty.
- **Converts** old Building Gadgets (1.12–1.16) templates to BG2.
- **Converts MineColonies/Structurize blueprints** to BG2 templates. Placeholders become stone or air, Domum Ornamentum pieces become vanilla blocks in their recorded materials, and each template is anchored on the hut spot.
- **Moves the paste point**, and joins multi-piece builds that share one anchor.
- **Makes 3D preview pages** coloured from the pack's real block textures.

## Install as a Claude skill

Download `bg2-templates.skill` from Releases (or zip this folder), then add it on Claude's **Plugins** page with **Add → Upload plugin**, if your account allows it.

## Use the tools directly

Requires Python 3 (numpy and scipy only for `examples/assemble_isle2.py`).

```
python3 scripts/info.py "My Template.txt"
python3 scripts/convert_bg1.py old.txt new.txt
python3 scripts/reanchor.py in.txt out.txt --top-center
python3 scripts/preview.py preview.html template1.txt template2.txt
python3 scripts/mc_convert.py minecolonies-<version>.jar MineColonies_BG2.zip
```

## Pasting a template in game

1. Copy the whole .txt file.
2. In the Template Manager, put the gadget in the top slot and a template or paper in the bottom slot. Press **Paste**, then **Load**.
3. Bind the gadget to your storage: radial menu → **Bind Inventory**, then shift-right-click an inventory (for AE2, a Wireless Access Point).
4. Look at a block and paste. For builds that come in several pieces, set the anchor (**H**) once and paste every piece from it.

The block data is from a scan of the ATM10 mod jars. MineColonies building designs belong to their authors and the MineColonies team, so convert them from your own copy of the mod.

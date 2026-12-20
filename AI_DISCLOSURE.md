# AI use disclosure

This project was made by a human player working with **Claude**, an AI assistant by Anthropic.
This page says which parts are which, so you know what you're getting.

## Made by the player
- **All world-gen scans** in `templates/islands/`, `templates/parts/` and `templates/structures/`. They were copied in game with the Copy-Paste Gadget from islands generated on the player's server.
- **Creative direction for every original design:** the floating base's look, the prismarine colour scheme, the sky bridge's trough outline, the glowing pyramid tips, the cloud effect and the nether palette.
- **Hand edits in game:** for example, the final floating base (`5 Floating Base W Scase (final).txt`) has a staircase and entryway the player fixed and built.
- **In-game testing** of the designs and of sample MineColonies conversions, plus the decision to publish under GPL-3.0.

## Made with AI (Claude)
- **All code in `scripts/`:** template reader and writer, old-format converter, MineColonies converter, re-anchoring, preview pages and the Isle 2 assembly example.
- **Block layouts in the generated designs**, worked out from the player's descriptions and feedback:
  - the hollowed, re-coloured and stairwell versions of the floating base;
  - the sky bridge;
  - the gap piece, rounded edges and extended terrain in the assembled Isle 2. The rest of Isle 2 is the player's original scans.
- **The MineColonies conversions:** an automated conversion of MineColonies' own blueprints. The building designs belong to MineColonies' builders (see `minecolonies/NOTICE.md`). AI wrote only the conversion rules.
- **The pack block data** in `data/`: scanned automatically from the modpack's jar files.
- **Documentation** (README files, `SKILL.md`, `reference/formats.md`, the catalog and this page), written by AI and reviewed by the player.

## How it was checked
- Every template was re-read after it was written, to confirm its size, block counts and the 100k limit.
- A sample of 300 MineColonies conversions was decoded again with no errors.
- The player test-pasted a selection of builds on their server, and they turned out well.
- Not every one of the 9,452 MineColonies conversions has been pasted in game. If one looks wrong, please open an issue.

## Your rights
Using AI does not change the license: everything here is GPL-3.0 (see `LICENSE`).

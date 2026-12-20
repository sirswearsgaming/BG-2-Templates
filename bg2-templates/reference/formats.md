# File formats

## Building Gadgets 2 template (.txt, 1.20–1.21)

JSON:

```json
{"name": "My build",
 "statePosArrayList": "{blockstatemap:[{Name:\"minecraft:air\"},{Name:\"minecraft:stone\"},{Name:\"minecraft:oak_stairs\",Properties:{facing:\"north\",half:\"bottom\",shape:\"straight\",waterlogged:\"false\"}}],endpos:{X:4,Y:2,Z:4},startpos:{X:0,Y:0,Z:0},statelist:[I;1,1,0,2,...]}",
 "requiredItems": {"minecraft:Reference{ResourceKey[minecraft:item / minecraft:stone]\u003dminecraft:stone}": 40}}
```

- `statePosArrayList` is one SNBT string. `blockstatemap` is the palette, and index 0 should be air.
- `statelist` has exactly one entry per space from startpos to endpos inclusive, in the order of `BlockPos.betweenClosed`: **X changes fastest, then Y, then Z**. index = (x−sx) + W·((y−sy) + H·(z−sz)).
- startpos/endpos are positions relative to the paste point: each block is placed at (looked-at block).above() + (x,y,z). The gadget's relative paste offset adds to this.
- The copy limit is `maxSize = 100000` spaces including air.
- `requiredItems` keys look like `minecraft:Reference{ResourceKey[minecraft:item / ID]=ID}`, with `=` written as `\u003d`. Wall torches count as torches, wall signs as signs, double slabs as 2, and upper halves of doors and tall plants as 0.
- The name shows in the gadget; empty is allowed.

## Old Building Gadgets template (1.12–1.16)

JSON `{header:{version:"2-beta", mc_version, name, author, bounding_box:{min_x..max_z}, material_list}, body:"<base64 of gzip NBT>"}`.
The NBT root holds `data` (a palette list of `{state:{Name,Properties}, data:{}, serializer:0}`), `pos` (a long array) and `header`.
Each long packs **palette index in bits 40–47, x in 24–31, y in 16–23, z in 0–7**. Only real blocks are stored.
1.12 files use numeric ids and a different body, and aren't handled yet.

## Structurize / MineColonies blueprint (.blueprint)

Gzip NBT: `size_x/size_y/size_z`, `palette` (list of `{Name, Properties}`), `blocks` (an int array: each int holds two
unsigned shorts, high then low, which are palette indices), `tile_entities` (list with x, y, z, id and data),
`entities`, `required_mods`, `optional_data.structurize.primary_offset` (the hut position), `name`, `mcversion`.
Index order: **Y slowest, then Z, then X**: index = y·Z·X + z·X + x.
Placeholders: `structurize:blocksubstitution` (keep the world's block), `blocksolidsubstitution` (any solid),
`blockfluidsubstitution`, `blocktagsubstitution`.
Domum Ornamentum retexturable blocks keep their look in the tile entity's `textureData`, for example
`{"minecraft:block/oak_planks": "minecraft:acacia_planks", "minecraft:block/clay": "domum_ornamentum:cyan_brick_extra"}`.
The MineColonies jar ships the style packs under `blueprints/minecolonies/<style>/<category>/…`.
Player scans are saved in the instance's `blueprints/` folder.

## Pack block data (`data/blocks_atm10.json.gz`)

`{"fields":["id","name","shape","avg","props","tags","see"],"rows":[...]}`.
- `shape`: full block, slab, stairs, pillar, plant, lantern, wall, custom model and similar.
- `avg`: the average RGB of the main texture.
- `props`: the blockstate property names.
- `tags` include `light`, `connecting`, `needs data` and `see-through`.

The data comes from a scan of the ATM10 mod jars (1.21.1). Re-scan if the pack updates.

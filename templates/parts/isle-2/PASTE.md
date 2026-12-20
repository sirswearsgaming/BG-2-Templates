# Pasting Isle 2 (four pieces, one anchor)

The assembled island is 58 × 90 × 55, too big for one paste, so it comes as four pieces. All four are
measured from the same point: the centre of the island's grass surface.

1. Fly to where the island should go. Place one **stone** block just below where the centre of the
   grass surface should be. This is the anchor.
2. Look at that stone and press **H** to set it as the gadget's anchor. Every paste now uses that
   block, even after it is buried.
3. For each piece: copy its text, then **Paste** and **Load** in the Template Manager, then paste in the world.
   Any order works. **Do not rotate between pieces.**
4. *4 Top* builds upward from the anchor. *3 Middle*, *2 Gap* and *1 Bottom* hang below it.

| Piece | Box | Blocks |
|---|---|---|
| 1 Bottom | 29×30×27 | 6,597 |
| 2 Gap (new) | 44×13×37 | 11,190 |
| 3 Middle | 58×25×55 | 44,453 |
| 4 Top | 50×22×52 | 6,451 |

**How it was made** (`scripts/examples/assemble_isle2.py`):
- The topper's bottom layer matched the middle's top layer (93% overlap, offset 5 in X).
- A 13-layer section missing between the bottom and middle was filled by blending the two outlines.
- Edges clipped by the copy box were rounded off, and clipped terrain was extended.
- 12,421 blocks are new; the rest are the original scans.

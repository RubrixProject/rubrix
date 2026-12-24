# The marks of Rubrix

| | | |
|---|---|---|
| ![Rubrix Project](png/project-icon-64.png) | **Rubrix Project** | The block walks, and is an R |
| ![Rubrix Studio](png/studio-icon-64.png) | **Rubrix Studio** | The block is a pencil that writes in red |
| ![Rubrix Engine](png/engine-icon-64.png) | **Rubrix Engine** | Two banks form the V of an engine |
| ![Rubrix Launcher](png/launcher-icon-64.png) | **Rubrix Launcher** | A short, asymmetric flame lifts the block |

Decision [D-0033](../handbook/decisions/0033-one-red-block.md).

## The idea

Old books were printed with two inks. Black was for the text, and red for the few words that say where something begins. They are called rubrics. Our mark is such a beginning: a red block, the first thing that somebody puts into an empty world. **What the block stands on says what the product does.** The block stays, the base changes. So everybody sees at once that the products belong together, and which one it is.

A new product keeps the block, the gap below it and the two colours, and gets a base of one or two plain shapes that is still clear with 16 pixels. Steps remain a possible base for Rubrix Hub.

## Which file

Everything in `svg/` is an editable drawing with a few named colours. `NAME` is `project`, `studio`, `engine` or `launcher`.

| For | File |
|---|---|
| The mark on light, on dark | `svg/NAME.svg`, `svg/NAME-dark.svg` |
| One colour only: print, stamps, engraving | `svg/NAME-ink.svg`, `svg/NAME-paper.svg` |
| The mark with its name | `svg/NAME-name.svg`, `svg/NAME-name-dark.svg` |
| The word Rubrix alone, for the platform | `svg/rubrix.svg`, `svg/rubrix-dark.svg` |
| Programs and shortcuts | `ico/rubrix-NAME.ico` with nine sizes, `svg/NAME-icon.svg` |
| Wherever only pictures work | `png/` |

`build.py` writes all of them from one description of the shapes and needs nothing but Python. Change a shape there, run it, and look at the result. `python brand/build.py --check` says whether a file was changed by hand, and `dev test workspace` does that as well. Studio, Launcher and the player keep copies in their own art folders. Their programs use the same Windows resource writer in `engine/crates/product-icon`. Repository marks are copied as `docs/mark.svg` and `docs/mark-dark.svg`.

## Rules

| Colour | Value | For |
|---|---|---|
| Red | `#e2452b` | The block, and nothing that is only decoration |
| Ink | `#1d1a18` | The base and the name on light ground. Dark ground |
| Paper | `#f6f1e7` | The base and the name on dark ground. Light ground |

- Leave half a block of room on every side.
- Below 64 pixels use the icon. The sizes 16, 20, 24, 32, 40 and 48 have drawings of their own, with straight edges between pixels and without the tip of the pencil where nobody could see it.
- Do not turn, stretch, outline or shade a mark, and do not exchange its colours. The base is never red.
- The name is set in Hanken Grotesk: "Rubrix" extra bold, the product light and quieter. In the word alone, the dot of the i is the block.
- Studio also plays with the block, and only there: it walks while something loads, stands on a line where something can begin, and has fallen over when a game has failed.

## How it was chosen

Eight ideas were drawn and compared from 16 to 500 pixels, on light, on dark and in one colour: a block with legs, an indented page, a paragraph sign, two joined beams that make an x, a wall of bricks as an R, a block in a socket, four wedges, and a block in a doorway. The paragraph sign belongs to text programs. The page, the socket and the wedges look good and could belong to anybody. The beams read as "close", and the bricks fall apart when they are small. The block with legs was the only one that has a character, is an R without being drawn as a letter, and can become a family by changing one part.

## Refinement for Phase 7

We compared the approved marks with ten new silhouettes, large and at 16, 24 and 40 pixels. The two wheels looked like a little vehicle. Parallel slanted ribs repeated the legs of Project. A T-shaped piston became a pushpin. Two stacked cooling fins were close to the Studio point. The two banks of the V stay joined below a visible notch and read even with a five-pixel base.

For Launcher we tried paired vanes, an indented ribbon, a flame, spreading struts, wings on a stem and a split triangle. The ribbon looked like a bookmark, the struts walked and the triangle looked like another pencil. The uneven flame gave the block lift. At 16 and 20 pixels it loses one notch. The original wordmark, Project and Studio drawings are unchanged.

## Whose they are

The marks were drawn for this project. The letters are outlines of Hanken Grotesk (OFL-1.1), which allows that. The project owner confirmed name and marks clearance for the developer preview on 24 December 2026. Names and marks remain reserved under [D-0036](../handbook/decisions/0036-preview-licensing.md).

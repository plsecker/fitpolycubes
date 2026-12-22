# Draft communication to George Sicherman

**Subject**: Independent verification of the six yellow 5×5×5 cube pair-tiling entries

Dear Mr Sicherman,

I have completed an independent, exhaustive verification of the six yellow
("unique tiling") entries in your *Tiling a Cubic Polycube with Two
Pentacubes* catalogue. The work was performed on a dedicated VDI host using
two independent implementations (the certified exact-cover solver already
used in the published A+H census, plus a from-scratch verifier), with every
found tiling structurally checked and symmetry-class counts computed under
both the 24 proper rotations and the full 48-element symmetry group of the
cube. No existing campaign data was touched.

**Finding: all six yellow entries are confirmed.**

| Entry | Raw tilings | Proper-rotation classes | Unique up to all 48 cube symmetries? |
|---|---|---|---|
| F+G | 24 | 8 | yes (1 tiling) |
| F+G′ | 24 | 8 | yes (1 tiling) |
| G+S′ | 24 | 8 | yes (1 tiling) |
| I+S | 12 | 4 | yes (1 tiling) |
| I+S′ | 12 | 4 | yes (1 tiling) |
| S+T | 24 | 8 | yes (1 tiling) |

Each entry has a unique piece composition: 17+8 (F+G, F+G′, I+S, I+S′),
12+13 (G+S′), 15+10 (S+T). The I+S and I+S′ counts exclude the 93 all-I
tilings (I tiles the cube alone); those are documented separately. Four red
(no-solution) controls — G+G′, G+T, T+W, F+X — were independently reproduced
as 0.

One convention note: in the coordinate files I used, the shape labelled S
turned out to be the mirror image of your S (i.e. your S′); with that
correction the red/yellow pattern of the catalogue is reproduced exactly. I
would be glad to align labels with your preferred convention in any follow-up.

Complete certificates (canonical representative tilings with coordinates,
counts, and verification details) are available for all six entries, with a
sha256 manifest. If useful, I can provide the placement data, dump files, or
a short write-up suitable for the site.

Best regards,

Philip Secker

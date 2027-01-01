# M701JAC compressor design report

The 33-page English report follows the 448 MW gas turbine rating through the mean-line calculation, the geometry of 15 stages, four independent CFX cases and the mechanical checks. Its numerical baseline is [Design7 at 509ee29](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/tree/509ee290d1d5459bf8e7460a1c582ed15676e519/Final-Organized-1/Final-4-Update/Design7).

[Read the PDF](Report/M701JAC.pdf) · [Download Word](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/raw/refs/heads/main/Design7-Report/Report/M701JAC.docx) · [Download the CAD package](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/raw/refs/heads/main/Design7-Report/Design7-Views.zip) · [Download the flow viewer](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/raw/refs/heads/main/Design7-Report/Interactive/FlowPath.html)

![Design7 compressor with inlet guide vanes, rotors and stators](Figures/Hero.png)

## Opening the files

- Extract the entire ZIP. Open [D7_View.SLDASM](SolidWorks/D7_View.SLDASM) in SOLIDWORKS 2025 with all [32 part files](SolidWorks/) in the same folder. The ZIP also includes selected figures.
- The assembly shows 4,254 blades and vanes plus a hub. The inlet vane position and hub are illustrative. Components are positioned without mates. The model omits the casing, attachments, shaft and bearings. It is for visual review only.
- Save FlowPath.html and open it locally in a browser. Play the sequence or select an individual row to see the steady ISO exit state. The animation steps through station data.
- [SHA-256 checksums](SHA256SUMS.txt) cover the downloadable files, components and figures.

## Figures and data

| Topic | Files |
|---|---|
| Geometry | [SOLIDWORKS export](Figures/SW.png) · [Front rows](Figures/Close.png) · [Annulus](Figures/ann.png) |
| Calculation | [Convergence](Figures/loop.png) · [Mollier diagram](Figures/hs.png) · [IGV](Figures/ig.png) · [Diffusion](Figures/diff.png) |
| Stage atlas | [1 to 3](Figures/atlas0.png) · [4 to 6](Figures/atlas1.png) · [7 to 9](Figures/atlas2.png) · [10 to 12](Figures/atlas3.png) · [13 to 15](Figures/atlas4.png) |
| Performance | [Speed lines](Figures/maps.png) · [Design point detail](Figures/local.png) |
| CFX fields | [Rotor 1](Figures/R1.png) · [Rotor 2](Figures/R2.png) · [Solver comparison](../Final-Organized-1/Final-4-Update/Results5/comparison.csv) |
| Mechanical checks | [Clearance](Figures/gap.png) · [Modes](Figures/mode.png) · [Disc fatigue](Figures/fat.png) |

The English report predates this upload. The SOLIDWORKS view described there is now available in this folder. [Return to the project overview](../README.md).

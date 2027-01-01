## Design7 technical booklet · 59 pages

[Read the PDF](Report/M701JAC-Technical-Booklet.pdf) · [Download Word](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/raw/refs/heads/main/Design7-Booklet/Report/M701JAC-Technical-Booklet.docx) · [Download all calculations, geometry and results (ZIP, 75 MB)](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/raw/refs/heads/main/Design7-Booklet/Design7-Engineering-Supplement.zip)

[Stage atlas](Stages/) · [Numerical results](Results/) · [Python code](Code/) · [Figures](Figures/) · [Link audit](Results/LinkAudit.csv)

The revised edition covers all 15 stages and computes eight modes for each of the 30 Design7 blade rows at ISO and hot Tehran conditions. The four archived CFX cases cover R1 and R2. Other stages use mean-line analysis. The structural results screen individual blades for further testing.

## Guide to the calculations

For a reproducible run, extract the ZIP and follow the [run instructions](Reproduction.txt) from its root. The folders here provide quick previews. The ZIP preserves the solver paths and includes the STEP solids, section coordinates, mode shapes and sampled CFX fields. [Verify SHA-256 hashes](SHA256SUMS.txt).

| Engineering question | Calculation and evidence |
|---|---|
| How does ambient temperature affect output? | [Tehran sweep](Code/tempcurve.py) · [12 temperatures](Results/TemperatureRating.csv) · [Generator output](Figures/thermal0.png) · [Compressor performance](Figures/thermal1.png) |
| Where does relative flow become supersonic? | [R1](Figures/sonicR1.png) · [R2](Figures/sonicR2.png) · [CFX checks](Results/Review509/CFX_check.csv) · [Stage plots](Code/plates.py) |
| Which geometry entered the structural study? | [Solid checks](Results/cad_check.csv) · [STEP audit](Code/d7cad.py) · [Design7 inputs](../Final-Organized-1/Final-4-Update/Design7/inputs/) |
| How sensitive are the modes to mesh size? | [FE solver](Code/newfea.py) · [Coarse ISO](Results/Design7_iso_12_1.csv) · [Fine ISO](Results/Design7_iso_16_2.csv) · [Fine hot](Results/Design7_tehran_hot_16_2.csv) · [Refinement](Results/Refinement.csv) |
| Which excitations merit a closer look? | [Order calculations](Code/result7.py) · [All comparisons](Results/OrderScreen.csv) · [S11](Figures/s11.png) · [Separation](Figures/margin7.png) |
| How does cyclic loading affect the margin? | [Goodman diagram](Figures/goodman.png) · [Row factors](Figures/ng7.png) · [Calculation tables](Results/) |

The refined S11 mode approaches the R11 passing frequency in hot Tehran. This proximity warrants forced-response analysis. The fatigue estimates use a prescribed load range and do not establish service life.

## Stage atlas

[Stage 1](Stages/sheet1.png) · [Stage 2](Stages/sheet2.png) · [Stage 3](Stages/sheet3.png) · [Stage 4](Stages/sheet4.png) · [Stage 5](Stages/sheet5.png) · [Stage 6](Stages/sheet6.png) · [Stage 7](Stages/sheet7.png) · [Stage 8](Stages/sheet8.png) · [Stage 9](Stages/sheet9.png) · [Stage 10](Stages/sheet10.png) · [Stage 11](Stages/sheet11.png) · [Stage 12](Stages/sheet12.png) · [Stage 13](Stages/sheet13.png) · [Stage 14](Stages/sheet14.png) · [Stage 15](Stages/sheet15.png)

[Assembly, renders and flow viewer](../Design7-Report/) · [Project overview](../README.md)

# Axial compressor design · From catalog to CAD

**Alireza Bayati and Melika Bali** · Supervised by **Dr. Nader Montazerin**  
Department of Mechanical Engineering · Amirkabir University of Technology (Tehran Polytechnic) · Turbomachinery, 2026

How much of a compressor can we design from a manufacturer’s performance table? We followed that question from a first estimate of air flow to a rotating 3D assembly, then checked individual blade rows against flow simulations.

## Design7 technical booklet · 59 pages

[Read the PDF](Design7-Booklet/Report/M701JAC-Technical-Booklet.pdf) · [Download Word](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/raw/refs/heads/main/Design7-Booklet/Report/M701JAC-Technical-Booklet.docx) · [Download all calculations, geometry and results (ZIP, 75 MB)](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/raw/refs/heads/main/Design7-Booklet/Design7-Engineering-Supplement.zip)

[Stage atlas](Design7-Booklet/Stages/) · [Numerical results](Design7-Booklet/Results/) · [Python code](Design7-Booklet/Code/) · [Figures](Design7-Booklet/Figures/) · [Link audit](Design7-Booklet/Results/LinkAudit.csv)

The revised edition covers all 15 stages and computes eight modes for each of the 30 Design7 blade rows at ISO and hot Tehran conditions. The four archived CFX cases cover R1 and R2. Other stages use mean-line analysis. The structural results screen individual blades for further testing.

[Explore the analysis guide](Design7-Booklet/README.md) · [ISO results](Design7-Booklet/Results/Design7_iso_16_2.csv) · [Hot Tehran results](Design7-Booklet/Results/Design7_tehran_hot_16_2.csv) · [Temperature curves](Design7-Booklet/Results/TemperatureRating.csv)

## SOLIDWORKS assembly, viewer and previous 33-page edition

[Read the 33-page PDF](Design7-Report/Report/M701JAC.pdf) · [Download Word](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/raw/refs/heads/main/Design7-Report/Report/M701JAC.docx) · [Download SOLIDWORKS with all parts](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/raw/refs/heads/main/Design7-Report/Design7-Views.zip) · [Download the flow viewer](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/raw/refs/heads/main/Design7-Report/Interactive/FlowPath.html)

[Assembly and parts](Design7-Report/SolidWorks/) · [Full render](Design7-Report/Figures/Hero.png) · [Blade detail](Design7-Report/Figures/Close.png) · [SOLIDWORKS view](Design7-Report/Figures/SW.png) · [CFX fields and stage diagrams](Design7-Report/README.md#figures-and-data)

Extract the ZIP before opening D7_View.SLDASM. The assembly illustrates the blade layout with a reconstructed hub and inlet vanes. Open FlowPath.html locally to step through the 31 row exits.

[Watch the 2:58 film](phase%203%20video/M701JAC_Final.mp4) · [Download the interactive lab](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/raw/refs/heads/main/Axial%20Compressor%20Lab/build/Axial%20Compressor%20Lab.html) · [Final report in Persian](Final-Organized-1/Final-4-Update/Results5/Report.pdf)

**Class presentation** · [Download the animated PowerPoint](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/raw/refs/heads/main/Presentation/AXIAL-Rotor.pptx) · [Download the Persian rehearsal guide](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/raw/refs/heads/main/Presentation/AXIAL-Rotor-Guide.html)

Start Slide Show mode in PowerPoint and click through the calculations, from Euler’s equation to the Python search across 4,096 designs. Save the HTML guide and open it in a browser for slide previews, speaking notes and practice questions.

[Overview](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/tree/main) · [Phase 1 · Proposal](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/tree/phase-1) · [Phase 2 · Analysis](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/tree/phase-2) · [Phase 3 · Final design](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/tree/phase-3-final)

## October 16 · Choosing a starting point

We began with the **MAPNA MGT-70(3)**. Its 16 stages and 12:1 pressure ratio gave us a way to connect velocity triangles to a complete machine. We used the proposal to document our assumptions and made a silent animation showing how the moving blades add energy and the stationary vanes recover static pressure.

[Proposal PDF](proposal/Axial_Compressor_Project_Proposal_preview.pdf) · [Original video](video/Axial_Compressor_AI_Explainer.mp4) · [Proposal calculations](proposal/source/) · [Animation source](video/source/)

![The original compressor animation from the Phase 1 proposal](proposal/source/fig/fig7_video.jpg)

## October 28 to November 13 · Changing the design target

We switched to the **Mitsubishi Power M701JAC** for a harder aerodynamic problem. It compresses air to 25 times inlet total pressure in just 15 stages. The equivalent average pressure ratio per stage rises from 1.17 to 1.24. That raised a practical question. How fast would the air move relative to the first rotor tips?

We reviewed the original assumptions, used temperature-dependent air properties and compared annulus designs. Our November 6 report follows the calculation from inlet mass flow to stage loading and velocity triangles. The course notes and November study guide accompany this phase.

[Phase 2 report](m701jac/report2/M701JAC_Report2.pdf) · [Assumption audit](m701jac/docs/ASSUMPTIONS_AUDIT.md) · [Calculation script](m701jac/report2/report2_calc.py) · [Study guide](study_guide/Axial_Compressor_Study_Guide.pdf)

![Comparison of constant mean diameter and constant tip diameter](m701jac/report2/fig3_annulus.png)

## December 19 to 28 · From design candidates to blades

We sampled **4,096 candidate compressors**. For each one, we adjusted blade turning to match the pressure ratio and used continuity to size the inlet. Of the 2,922 candidates that passed the aerodynamic checks, design 2771 scored best under our chosen weights. Its mean radius was 1.081 m.

The detailed loss model predicted choking at the original design flow. We iterated on blade span, flow deviation and running clearances. The third outer iteration reached a pressure ratio of 25.00 with a maximum clearance change of 0.00017 mm. The resulting assembly has **4,214 blades and vanes in 30 rows**.

[Candidate data](Final-2/outputs/candidates.csv) · [Iteration history](Final-2/outputs/iterations.csv) · [Calibration log](Final-Organized-1/Final-4/results/calibration.json) · [STEP assembly](Final-Organized-1/Final-4/CAD/Final4_blading.stp)

![G633 cutaway showing alternating blade rows, an intermediate CAD design](Final-2/outputs/Gap633/Cutaway.png)

*The G633 assembly shows the blade layout before the final span and clearance adjustments.*

### What the calculations tell us

| ISO operating point | Value | Basis |
|---|---:|---|
| Shaft speed | 3,000 rpm | Machine specification |
| Overall pressure ratio | 25:1 | Calibration target |
| Inlet air flow | 744.65 kg/s | Exhaust flow less calculated fuel flow |
| Compressor discharge total temperature | 496.2 °C | Mean-line prediction |
| Compressor shaft demand | 374.68 MW | Design7 calculated air enthalpy rise |

The design is an academic reconstruction. Multiple geometries can match the published performance. The CFD archive covers three NASA Rotor 37 benchmark points and four independent CFX runs for the first two rotors at ISO and hot Tehran conditions. These runs leave the coupled 15-stage flow field unverified.

[Design7 performance](Final-Organized-1/Final-4-Update/Design7/results/performance_summary.csv) · [Earlier performance table](Final-Organized-1/Final-4/results/performance_summary.csv) · [Mechanical analysis](Final-Organized-1/ANSYS/Mechanical/) · [CFX comparison](Final-Organized-1/Final-4-Update/Results5/comparison.csv) · [CFD report](Final-Organized-1/Final-4-Update/Results5/CFX.pdf) · [Open questions](Final-Organized-1/Final-4-Update/Results5/Status.md)

### Explore the design

The final film follows the air through all 15 stages and explains rotating stall and surge in separate views. In the offline lab, select a stage to inspect velocity, temperature, pressure and flow area. Change shaft speed or inlet conditions to see how the estimated operating point moves.

[Video and rendering code](phase%203%20video/) · [Lab source and instructions](Axial%20Compressor%20Lab/) · [Report and diagrams](Final-Organized-1/Final-4-Update/Delivery/M701JAC-Report-Kit.zip)

The team used AI assistance for calculations, code and visualization. The reports document the assumptions and the engineering checks.

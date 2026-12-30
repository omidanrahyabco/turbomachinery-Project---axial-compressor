# Phase 3 · M701JAC final design

**Alireza Bayati and Melika Bali** · Supervised by **Dr. Nader Montazerin**  
Department of Mechanical Engineering · Amirkabir University of Technology (Tehran Polytechnic) · Turbomachinery, 2026

[Overview](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/tree/main) · [Phase 1 · Proposal](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/tree/phase-1) · [Phase 2 · Analysis](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/tree/phase-2) · [Phase 3 · Final design](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/tree/phase-3-final)

How much of a compressor can we design from a manufacturer’s performance table? We followed that question from a first estimate of air flow to a rotating 3D assembly, then checked individual blade rows against flow simulations.

[Watch the 2:58 film](phase%203%20video/M701JAC_Final.mp4) · [Download the interactive lab](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/raw/refs/heads/main/Axial%20Compressor%20Lab/build/Axial%20Compressor%20Lab.html) · [Final report in Persian](Final-Organized-1/Final-4-Update/Results5/Report.pdf)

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
| Compressor shaft demand | 374.62 MW | Calculated air enthalpy rise |

The design is an academic reconstruction. Multiple geometries can match the published performance. The CFD archive covers three NASA Rotor 37 benchmark points and four independent CFX runs for the first two rotors at ISO and hot Tehran conditions. These runs leave the coupled 15-stage flow field unverified.

[Performance table](Final-Organized-1/Final-4/results/performance_summary.csv) · [Mechanical analysis](Final-Organized-1/ANSYS/Mechanical/) · [CFX comparison](Final-Organized-1/Final-4-Update/Results5/comparison.csv) · [CFD report](Final-Organized-1/Final-4-Update/Results5/CFX.pdf) · [Open questions](Final-Organized-1/Final-4-Update/Results5/Status.md)

### Explore the design

The final film follows the air through all 15 stages and explains rotating stall and surge in separate views. In the offline lab, select a stage to inspect velocity, temperature, pressure and flow area. Change shaft speed or inlet conditions to see how the estimated operating point moves.

[Video and rendering code](phase%203%20video/) · [Lab source and instructions](Axial%20Compressor%20Lab/) · [Report and diagrams](Final-Organized-1/Final-4-Update/Delivery/M701JAC-Report-Kit.zip)

The team used AI assistance for calculations, code and visualization. The reports document the assumptions and the engineering checks.

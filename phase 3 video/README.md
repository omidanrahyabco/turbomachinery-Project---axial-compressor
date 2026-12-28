# AI-Assisted Redesign of an Axial Compressor

**Mitsubishi Power M701JAC Â· Final Version Â· Day 1405**

Alireza Bayati and Melika Bali Â· Supervisor Dr. Nader Montazerin

Turbomachinery Â· Amirkabir University of Technology (Tehran Polytechnic)

[Open the video](M701JAC_Final.mp4) Â· 2:58 Â· 1920 Ã— 1080 Â· 24 fps Â· H.264 Â· Silent

| Time | Topic |
|---|---|
| 0:00 | Final-4 blade assembly and credits |
| 0:10 | Rotor and stator motion |
| 0:20 | Total pressure at successive stage exits |
| 0:30 | Blade sections, incidence and deviation |
| 0:40 | R1 velocity triangles and Euler work |
| 0:50 | Static pressure recovery through Stage 1 |
| 1:00 | Relative Mach number at each rotor tip |
| 1:10 | Temperature and compressor power |
| 1:20 | Running clearances |
| 1:30 | ANSYS Mechanical vibration screening |
| 1:40 | Calculated ISO speed lines |
| 1:50 | Schematic characteristic map |
| 2:00 | Rotating stall in an inlet view |
| 2:10 | Deep surge in a side view |
| 2:30 | Tehran operating cases |
| 2:40 | Shaft power and closing credits |

## Engineering basis

The [Final-4 model](../Final-Organized-1/Final-4/) supplies the STEP blade shapes, row counts and mean-line results. The renderer repeats each of the 30 CAD blades around the shaft according to geometry.csv. Blue denotes rotors and amber denotes stators. Motion is slowed for visibility. The blade sections use a mean radius of 1,080.9 mm.

The stage chart uses total pressure at the compressor inlet and each stator exit. The Stage 1 color field interpolates between local static pressure stations for teaching. The ISO model gives 769.31 K discharge total temperature and 374.62 MW compressor power. The project calibrated the gas turbine to 448 MW at ISO conditions.

The [baseline Mechanical results](../Final-Organized-1/ANSYS/Mechanical/Final-4-Base/) give a second R1 frequency of 305.10 Hz at 3,000 rpm. The 1.70% separation from the sixth engine order falls within the projectâ€™s 5% screening band.

The five speed lines use speedlines.csv. The following teaching diagram uses schematic efficiency contours clipped at an illustrative surge line. The rotating cell and rear-stage deep surge sequence illustrate possible behavior. The project has no measured surge boundary or converged transient flow field for these scenes.

## Render from source

Run these commands from the source directory with Node.js 20 or later, Python 3, Chrome and FFmpeg with libx264. Set CHROME to the browser executable outside the default Windows installation and FFMPEG to the encoder executable if needed. The original render used Segoe UI. Allow about 5 GB of temporary disk space.

```sh
npm ci
python -m pip install Pillow
npm run cad
npm run preview
npm run render
```

The CAD step tessellates the STEP file with Open Cascade, shades the blade rows with a depth buffer and prepares the images and data. The preview generates chapter stills. Playwright runs the timed Canvas animations in Chromium and streams 4,272 frames into FFmpeg. The output is source/M701JAC_Final.mp4. The published copy sits one directory above it.

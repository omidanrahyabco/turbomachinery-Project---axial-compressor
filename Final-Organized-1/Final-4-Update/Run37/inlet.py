from pathlib import Path
s=Path('original.ccl').read_text().replace("Boundary Type = INLET","Boundary Type = INLET\n      Frame Type = Stationary")
s=s.replace("Option = Stationary Frame Total Pressure\n          Relative Pressure = 101325.00 [Pa]","Option = Mass Flow Rate\n          Mass Flow Rate = 0.559291992 [kg s^-1]\n          Mass Flow Rate Area = As Specified")
Path('inlet.ccl').write_text(s)

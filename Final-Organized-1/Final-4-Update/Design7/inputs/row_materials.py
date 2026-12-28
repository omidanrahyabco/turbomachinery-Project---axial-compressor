"""Assigns a material to every row/component and checks it against the hot Tehran day.

Inputs : ../../Final-2/outputs/stages.csv (stage total temperatures, ISO, eta_p=0.86 model)
         site_conditions.py, materials_table.py
Output : row_materials.csv
Metal temperature is taken as the gas total temperature leaving the stage (conservative for
rotors, whose relative total temperature is lower). The hot-day value scales the ISO temperature
by theta_hot at unchanged pressure ratio and efficiency: an UPPER BOUND until the map exists.
Re-run after the loss model replaces eta_p = 0.86; the material boundaries may move.
"""
import csv, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from site_conditions import SITES, derived
from materials_table import M

here = Path(__file__).resolve().parent
stages = list(csv.DictReader(open(here.parent.parent / 'Final-2' / 'outputs' / 'stages.csv', encoding='utf-8-sig')))
theta = derived(SITES['tehran_hot'])['theta']
T_out = {int(s['stage']): float(s['T0out_K']) for s in stages}
T_in1 = float(stages[0]['T0in_K'])

def blade_material(kind, n):
    if kind == 'R':
        if n <= 3: return 'Ti64', 'long front rotors: high specific strength (centrifugal load)'
        if n <= 6: return '17-4PH', 'high strength while below ~315 C'
        if n <= 11: return 'AISI422', '12Cr-Mo-V: creep strength to ~480 C'
        return 'A286', 'rear rotors above 12Cr limit on hot day (IN718 is the higher-strength alternative)'
    if n <= 3: return '17-4PH', 'variable stator (VSV) row; wet front stages: coat against pitting'
    if n <= 6: return '17-4PH', 'below ~315 C'
    if n <= 9: return 'AISI403', 'lightly loaded stator: plain 12Cr is sufficient'
    if n <= 11: return 'AISI422', 'stator above plain-12Cr limit on hot day: 12Cr-Mo-V'
    return 'A286', 'rear stators above 12Cr limit on hot day'

rows = []
def add(comp, mid, t_iso, why):
    t_hot = t_iso * theta
    tmax = M[mid]['tmax']
    margin = tmax - (t_hot - 273.15)
    rows.append(dict(component=comp, material_id=mid, material=M[mid]['name'],
                     T_ISO_C=round(t_iso - 273.15, 1), T_hot_upper_C=round(t_hot - 273.15, 1),
                     max_service_C=tmax, margin_C=round(margin, 1),
                     status='OK' if margin >= 25 else ('CHECK' if margin >= 0 else 'EXCEEDED'), rationale=why))

add('IGV', '17-4PH', T_in1, 'variable inlet guide vane; wettest row: coat against pitting')
for n in range(1, 16):
    for kind in 'RS':
        mid, why = blade_material(kind, n)
        add(f'{kind}{n}', mid, T_out[n], why)
for n in range(1, 16):
    mid = 'NiCrMoV' if n <= 8 else ('12CrDisk' if n <= 12 else 'IN718')
    why = {'NiCrMoV': 'front discs: low-alloy rotor steel', '12CrDisk': 'middle-rear discs: 12Cr forging',
           'IN718': 'last discs above 12Cr limit on hot day'}[mid]
    add(f'Disc{n}', mid, T_out[n], why)
add('Inlet casing', 'GJS400', T_in1, 'MHI family practice: nodular cast iron inlet casing')
add('Compressor casing (rear end)', 'WC9', T_out[15], 'MHI family practice: cast steel casing; Cr-Mo grade. Gas total T is an upper bound for the wall: confirm with the casing thermal model')

with open(here / 'row_materials.csv', 'w', newline='', encoding='utf-8') as fp:
    w = csv.DictWriter(fp, list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows:
    if r['status'] != 'OK': print(r['component'], r['material_id'], r['T_hot_upper_C'], r['max_service_C'], r['status'])
print('theta_hot =', round(theta, 4), '| rows:', len(rows))

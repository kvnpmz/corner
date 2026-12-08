p='kit/seat_margin.py'
s=open(p).read()
s=s.replace('''        m["margin_hip_at_plan"] = roof - (m["crown"] - (m["hip"] - (PAN + HIP_ABOVE_PAN)))''',
'''        # the film puts the hips over its seat: the seat pan is the hips' own height over the
        # soles' line (measured: 0.92 m), so this second anchoring reads the crown over the seat
        # the plan anchors at 0.27 (pan 0.24 + 0.03 compression)
        seat = m["hip"] - FLOOR_PAN
        m["margin_hip_at_plan"] = roof - (m["crown"] - (seat - (PAN + HIP_ABOVE_PAN)))''')
open(p,'w').write(s)
print('margin_hip_at_plan' in s)

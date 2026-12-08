p='kit/seat_margin.py'
s=open(p).read()
s=s.replace('soles %.3f  hips %.3f  crown %.3f', 'soles %.3f  hips %.3f  skin-max %.3f')
open(p,'w').write(s)

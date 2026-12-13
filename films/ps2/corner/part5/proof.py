from play import *
setup(int(os.getenv('W',432)),int(os.getenv('AA',4)))
fs=list(map(int,sys.argv[1:]))
sheet(fs,os.getenv('L','proof'),int(os.getenv('W',432)),int(os.getenv('C',3)))

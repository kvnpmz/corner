"""Cues whose success depends on a particular frame or person."""
from ensemble import men, women

men.SEED["D"] = 4808
CAST = {"D": women}
PRINCIPAL = {"partners":"M","instructions":"G","count":"M","answer":"G","escaped":"G"}
MATCH = [144,171,287,411,494,644,774,1204,1608,1624,1640,1673]
POSES = {"D":[98,410,769,1608,1624,1640],"G":[144,1624,1640,1657],"M":[640,1640]}

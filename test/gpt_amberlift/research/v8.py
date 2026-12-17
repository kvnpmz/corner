from pathlib import Path
exec(open('research/changes.py').read().split("edit('scene.py'")[0])
edit('paint.py',[
('xyz=np.zeros((768,768,3),np.float32)','xyz=np.zeros((768,768,3),np.float32)'),
(" x,y,z=cv.GaussianBlur(xyz,(5,5),.9).transpose(2,0,1);x=abs(x)",""" mask=np.any(xyz!=0,axis=2).astype('f')
 # Extend the jaw colour past the UV border before filtering down to game resolution.
 for j in range(4):
  blur=cv.blur(xyz,(3,3))/np.maximum(1e-6,cv.blur(mask,(3,3)))[:,:,None]
  xyz[mask==0]=blur[mask==0]
  mask=cv.dilate(mask,np.ones((3,3),'uint8'))
 x,y,z=cv.GaussianBlur(xyz,(5,5),.9).transpose(2,0,1);x=abs(x)"""),
("4.5+(x<31)*.5","4.8+(x<31)*.55"),("-.007*(x-26)**2+t*.8","-.0045*(x-26)**2+t*.43"),
("ease((z-53)/12)","ease((z-45)/15)"),
("a=mix(a,dark,sat(np.maximum(brow,beard))[:,:,None])","a=mix(a,dark,sat(np.maximum(brow,beard))[:,:,None])"),
])
edit('scene.py',[
('(.39,.073,.075,.021),(.39,.059,.025,-.048)','(.382,.073,.075,.021),(.379,.059,.025,-.048)'),
('(.39,.073,.075,.021)','(.382,.073,.075,.021)'),
("(.386,.055,.10)","(.386,.055,.10)"),
('m.ball([-.04,.036,0],[.065,.034,.049]','m.ball([-.04,.035,0],[.065,.035,.05]'),
])
edit("place.py",[
("(-.034,-.008),(-.046,.009),(-.027,.012)","(-.005,-.041),(-.03,-.029),(-.026,-.048)"),
("if z<.045 and x<0","if z<.045 and x<0"),
('(-43,1.),(-32,.58)','(-43,1.),(-32,.58)'),
("q+(r*l*np.sin(u))","q+(r*l*np.sin(u))"),
('(.001,.032,.086)','(.001,.032,.086)'),
('[0,.066','[0,.066')])

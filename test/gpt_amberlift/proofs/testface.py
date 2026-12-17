from model import *
head=dict(np.load(data/'head.npz'))
key=A([.32,1.02,.48])
def environment(m,art):
 m.box([0,0,-.63],[3,3,.03],'966853','planks',.6)
 m.box([0,-.03,.68],[1.24,.06,1.],[.65,.43,.34],'walnut',.95,.13)
def animate(m,t):
 p=A([0,.543,.045])
 r=ry(-21+14*t)
 with m.at(p,r):face(m,0 if t!=1 else 1,0,0,0)
def face(m,blink,smile,gaze,raiseb):
 p=head['p']+head['blink']*blink+head['smile']*smile+head['brow']*raiseb
 p=p.copy()
 p[:,[0,2]]*=1-ease((-p[:,1:2]-.137)/.043)*.71
 p[:,2]+=ease((-p[:,1]-.135)/.04)*-.018
 m.mesh(p,head['f'],head['uv'],'ffffff','skin',.85)
 for sign in [-1,1]:
  eye=head['eye']*[sign,1,1]
  with m.at(eye,ry(gaze-3*sign)):
   m.ball(O,[.015,.014,.0158],'d7c7af','flat',16)
   m.ball([0,0,.014],[.0065,.0065,.0027],'392519','grain',12)
   m.ball([0,0,.0154],[.0036,.0036,.0019],'180e10','flat',10)
   m.ball([.0018,.0025,.017],.001,'ffe6bc','flat',6,spec=-1)
 m.lathe([0,0,-.005],[(.022,.083,.104),(.06,.084,.106),(.093,.072,.091),(.117,.05,.067),(.127,.025,.034),(.128,.001)],'ae361b','rib',14,.64)
 m.lathe([0,0,-.005],[(.02,.082,.102),(.022,.091,.11),(.061,.093,.112),(.065,.084,.105)],'b73b22','rib',16,.57,tile=(3,.28))
 m.quad([[-.033,.025,.102],[.033,.025,.102],[.033,.06,.104],[-.033,.06,.104]],'ffffff','badge')

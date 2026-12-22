"""Register one ImageGen detail crop and export an independent brightness overlay."""
import cv2 as c,numpy as np
c.setNumThreads(6)
def gray(im):return c.cvtColor(im,c.COLOR_BGR2GRAY).astype('f')
def g(im,sigma):return c.GaussianBlur(im,(0,0),sigma)
def norm(im,sigma=12,offset=8):
 a=im-g(im,sigma)
 return a/np.sqrt(g(a*a,sigma)+offset**2)

def warp(im,f):
 y,x=np.indices(f.shape[:2],dtype="f")
 return c.remap(im,x+f[:,:,0],y+f[:,:,1],c.INTER_CUBIC,borderMode=1)
def grad(a):
 return np.stack([c.Sobel(a,-1,1,0)/8,c.Sobel(a,-1,0,1)/8],axis=2)
def fit(a,b):
 # find dense displacement on contrast normalized images, refining down to the source blur scale
 def n(a):return np.clip(128+48*norm(a,17,9),0,255).astype('uint8')
 f=c.calcOpticalFlowFarneback(n(a),n(b),None,.5,4,45,6,7,1.5,0)
 f=g(np.clip(f,-14,14),9)
 for sig,rad,steps in [(4,17,4),(2,10,5),(1,6,4)]:
  u=norm(g(a,sig),rad*1.7,7)
  v=norm(g(b,sig),rad*1.7,7)
  du=grad(u);dv=grad(v)
  for i in range(steps):
   dx,dy=c.split(.5*(du+warp(dv,f)))
   d=u-warp(v,f)
   wt=1/(1+5*d*d)
   def sm(z):return c.boxFilter(z,-1,(2*rad+1,2*rad+1))
   A=sm(dx*dx*wt)+.00032;B=sm(dx*dy*wt);C=sm(dy*dy*wt)+.00032
   p=sm(dx*d*wt);q=sm(dy*d*wt)
   delta=np.dstack([C*p-B*q,A*q-B*p])/(A*C-B*B)[:,:,None]
   f=g(f+g(np.clip(delta,-1.3,1.3),rad*.53)*.78,1.5)
 return f
def corr(a,b,r=9):
 def sm(u):return c.boxFilter(u,-1,(2*r+1,2*r+1))
 a=a-sm(a);b=b-sm(b)
 return sm(a*b)/np.sqrt((sm(a*a)+3)*(sm(b*b)+3))

def main():
 import argparse
 from pathlib import Path
 from PIL import Image
 import json
 parser=argparse.ArgumentParser(description=__doc__)
 for key in ('matched','reference','mask','out'):
  parser.add_argument('--'+key,type=Path,required=True)
 parser.add_argument('--box',type=int,nargs=4,required=True,metavar=('X','Y','WIDTH','HEIGHT'))
 args=parser.parse_args()
 base=c.imread(str(args.matched))
 ref=c.imread(str(args.reference))
 mask=c.imread(str(args.mask),0)
 if base is None or ref is None or mask is None or base.shape[:2]!=mask.shape:
  parser.error('Check the input files and use a full-frame grayscale permission mask.')
 x0,y0,w,h=args.box
 H,W=ref.shape[:2]
 if min(x0,y0)<0 or min(w,h)<1 or x0+w>base.shape[1] or y0+h>base.shape[0]:
  parser.error('Crop outside the matched photograph.')
 if abs((W/H)/(w/h)-1)>.025:
  parser.error('Check the reference framing and crop aspect ratio before registration.')
 sl=np.s_[y0:y0+h,x0:x0+w]
 crop=base[sl]
 src=gray(c.resize(crop,(W,H),interpolation=c.INTER_AREA))
 a=g(src,1.1)
 b=g(gray(ref),2.7)
 f=fit(a,b)
 reverse=fit(b,a)
 fb=np.linalg.norm(f+warp(reverse,f),axis=2)
 reg=warp(ref,f)
 b=warp(b,f)
 donor=gray(reg)
 ga,gb=grad(a),grad(b)
 def dot(p,q):return g((p*q).sum(2),5)
 direction=dot(ga,gb)/np.sqrt((dot(ga,ga)+.35)*(dot(gb,gb)+.35))
 def clamp(t):return np.clip(t,0,1)
 sim=.52*corr(a,b,14)+.48*direction
 trust=g(np.exp(-.5*(fb/1.8)**2)*clamp((sim-.22)/.67),2.8)
 permitted=c.resize(mask[sl],(W,H),interpolation=c.INTER_AREA).astype('f')/255
 inside=(permitted>.01).astype('uint8')
 inside[[0,-1],:]=0
 inside[:,[0,-1]]=0
 taper=clamp(c.distanceTransform(inside,c.DIST_L2,5)/10)
 check=(permitted>.01)&(np.abs(norm(a))>.45)
 if not check.any() or not np.any(trust[check]>.25):
  parser.error('Insufficient supported edges. Review the crop and mask.')
 fine=donor-g(donor,1.5)
 mid=g(donor,1.5)-g(donor,3.65)
 wide=g(donor,3.65)-g(donor,7)
 limit=6+clamp(np.sqrt(dot(ga,ga))/5)*29
 detail=limit*np.tanh((.72*fine+.65*mid+.21*wide)/limit)
 detail=(detail-g(detail,6))*trust
 detail*=taper*clamp((src+9)/25)*clamp((268-src)/29)
 layer=c.resize(detail,(w,h),interpolation=c.INTER_CUBIC)
 layer=(layer-.6*g(layer,max(1,3.2*w/W)))*(mask[sl]/255.)
 encoded=np.full(mask.shape,128,np.uint8)
 encoded[sl]=np.clip(128+np.rint(layer),0,255).astype('uint8')
 if np.all(encoded==128):parser.error('No detail survived the alignment and permission masks.')
 args.out.mkdir(exist_ok=True,parents=True)
 Image.fromarray(encoded).save(args.out/'detail.png')
 trial=np.clip(crop.astype('f')+encoded[sl][:,:,None].astype('f')-128,0,255).astype('uint8')
 for name,img in [('trial',trial),('aligned',reg),('confidence',trust*taper*permitted*255),
                  ('registration',128+np.dstack([norm(a),norm(b),norm(a)])*55)]:
  if not c.imwrite(str(args.out/(name+'.png')),np.clip(img,0,255).astype('uint8')):
   raise OSError('Failed to write '+name)
 stats={'round_trip_median_reference_px':float(np.median(fb[check])),
        'median_local_correlation':float(np.median(corr(a,b,14)[check])),
        'supported_fraction':float(np.mean(trust[check]>.25))}
 (args.out/'registration.json').write_text(json.dumps(stats,indent=2))
 print(stats)

if __name__=='__main__':
 main()

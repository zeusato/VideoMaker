"""Side-view advance. Convert camera-stabilised landmarks to dimensionless curves for a planted strike."""
import argparse,json
from pathlib import Path
import numpy as np

def profile(src,t0,plant,load,lead,skip=()):
    # x,y in pixels, +y toward the ground. Ignore unreliable or manually rejected samples.
    stamps=[frame['ms'] for frame in src['frames']]
    if lead not in ('R','L') or src['fps']<=0 or not np.all(np.diff(stamps)>0):
        raise ValueError('Invalid lead, fps or timestamps')
    keys=[23,24,28 if lead=='R' else 27]
    # A non-crossing lunge should not invert the ordering of the ankles for
    # just one sample. Only reject a reversal flanked by two reliable poses.
    order=[]
    for f in src['frames']:
        if f['ms'] in skip or not t0<=f['ms']<=load or not f['points']:continue
        ankles=np.array(f['points'])[[27,28]]
        if np.min(ankles[:,2:4])<.6:continue
        gap=ankles[1,0]-ankles[0,0]
        if abs(gap)>.02*src['dimensions'][0]:order.append((f['ms'],gap))
    rejected=set(skip)
    for (a,u),(b,v),(c,w) in zip(order,order[1:],order[2:]):
        if c-a<2.5*1000/src['fps'] and u*v<0 and w*v<0:
            rejected.add(b)
    data=[]
    for f in src['frames']:
        if f['ms'] in rejected or not f['points']:continue
        points=np.array(f['points'])[keys]
        if not np.isfinite(points[:,:4]).all() or np.min(points[:,2:4])<.6:continue
        xy=points[:,:2]-np.array(f.get('camera_px',[0,0]))
        data.append([f['ms'],*xy[2],*xy[:2].mean(axis=0)])
    if len(data)<5:raise ValueError('Insufficient pose samples')
    ms,x,y,hip,hy=np.array(data).T
    if not ms[0]<=t0<plant<load<=ms[-1]:raise ValueError('Missing step endpoints')
    t=np.unique(np.r_[ms[(ms>=t0)&(ms<=load)],t0,plant,load])
    if any(b-a>max(110,2100/src['fps']) and a<load and b>t0 for a,b in zip(ms,ms[1:])):
        raise ValueError('Occlusion too long')
    if len(t)<5 or np.diff(t).max()>max(110,2100/src['fps']):raise ValueError('Occlusion too long')
    def at(k,p):return np.interp(k,ms,p)
    def travel(p,end):
        delta=at(end,p)-at(t0,p)
        if abs(delta)<5:raise ValueError('Ambiguous movement direction')
        return np.maximum.accumulate(np.clip((at(np.minimum(t,end),p)-at(t0,p))/delta,0,1))
    if (at(plant,x)-at(t0,x))*(at(load,hip)-at(t0,hip))<=0 or at(load,hy)<=at(t0,hy):
        raise ValueError('Expected hips advancing and lowering into the step')
    advance=travel(x,plant)
    if abs(at(plant,x)-at(t0,x))<.03*src['dimensions'][0]:raise ValueError('Foot movement too small')
    lift=np.maximum(0,np.interp(t,[t0,plant],[at(t0,y),at(plant,y)])-at(t,y))
    lift[t>=plant]=0
    if max(lift)<2:raise ValueError('Foot clearance unresolved')
    lift/=max(lift)
    return dict(format='side-step-1',source=src['sha256'],lead=lead,
        events_ms=[t0,plant,load],rejected_ms=sorted(rejected),samples_ms=t.tolist(),
        stride=advance.tolist(),lift=lift.tolist(),hip=travel(hip,load).tolist(),drop=travel(hy,load).tolist())
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('source',type=Path);a.add_argument('out',type=Path)
    a.add_argument('--events',type=int,nargs=3,required=True,metavar=('START','PLANT','LOAD'))
    a.add_argument('--lead',choices=['R','L'],default='R')
    a.add_argument('--skip',type=int,nargs='*',default=[])
    args=a.parse_args()
    action=profile(json.loads(args.source.read_text()),*args.events,args.lead,args.skip)
    print("Excluded timestamps (ms)", action["rejected_ms"])
    args.out.write_text(json.dumps(action,indent=2))

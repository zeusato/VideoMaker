"""Mây trắng. Input arrays in metres, seconds and radians. One uninterrupted take per solve()."""
import numpy as np
from instinct import ramp,arc,pulse,performance
from math import sin,cos,pi

def spring(target,hz,damping,dt):
    """Semi-implicit integration. No state carried from a previous shot."""
    target=np.asarray(target,float)
    w=2*pi*hz
    n=max(1,int(np.ceil(dt*w/.28)))
    h=dt/n
    x=target[0].copy()
    v=np.zeros_like(x)
    out=[x.copy()]
    for a,b in zip(target,target[1:]):
        for k in range(n):
            goal=a+(b-a)*((k+1)/n)
            v+=h*(w*w*(goal-x)-2*damping*w*v)
            x=x+h*v
        out.append(x.copy())
    return np.asarray(out)

def solve(times,hip,head,heading,side,tail_hint):
    dt=times[1]-times[0]
    def rate(q):return np.gradient(q,dt,axis=0)
    def signals(q):
        f=spring(q,5.2,.88,dt)
        return np.tanh(rate(rate(f))/10.)
    vert=signals(hip[:,2])
    bob=signals(head[:,2])
    lateral=np.tanh(np.sum(rate(rate(spring(head,4.4,.9,dt)))*side,axis=1)/12.)
    turn=np.tanh(rate(spring(np.unwrap(heading),5,.86,dt))*.78)
    bank=np.tanh(rate(spring(tail_hint,4,.84,dt))*.46)
    tail=[];ears=[];tongue=[]
    for k,t in enumerate(times):
        sniff,pant,hold,focus,*_=performance(t)
        chase=arc(t,11.14,12.1,23.46,24.15)
        sit=arc(t,25.78,26.7,26.99,27.03)
        # Action comes in bouts. Interruptions for a sound, scent and the landing.
        wag=(.82*arc(t,.65,1.19,1.41,1.84)+.98*arc(t,2.25,2.88,4.72,5.45)
            +.69*arc(t,6.24,7.55,8.85,9.65)+1.04*arc(t,10.05,10.61,11.68,12.4)
            +.45*arc(t,12.04,12.55,14.95,15.92)+.53*arc(t,18.09,18.73,19.56,20.57)
            +.39*arc(t,20.46,21.34,22.84,23.68)+.87*arc(t,24.86,25.34,25.84,26.55))
        phase=t*9.85+.62*sin(t*2.35)+.31*sin(t*4.1)
        yaw=.53*tail_hint[k]+wag*sin(phase)+.39*turn[k]+.075*bank[k]
        lift=.55*chase+.46*wag+.13*focus-.07*hold
        tail.append([yaw,lift+.13*wag*sin(phase*2-.51)-.18*vert[k],sit])
        row=[]
        for s in (1,-1):
            # Reorient at the root. Use a separate spring for cartilage at the tip.
            listen=arc(t,.56+.08*s,.69+.08*s,1.02+.09*s,1.4+.09*s)
            flick=(pulse(t,1.48+.19*s,.094)+pulse(t,3.43+.085*s,.088)
                   +pulse(t,10.27+.09*s,.105)+pulse(t,25.11+.11*s,.13)
                   +1.27*pulse(t,28.734+.057*s,.084))
            lay=.32*chase+.09*(1-focus)+.32*flick-.17*listen+.095*bob[k]
            spread=.084+.086*chase+.29*flick-.142*focus+.107*listen
            swivel=.155+.31*listen+.17*flick-.18*focus
            row.extend([lay,spread,swivel])
        ears.append(row)
        tongue.append([(.69+.31*chase+.36*pant)*(1-hold),-.40*lateral[k]+.11*sin(4*t),.42*bob[k]+.19*pant])
    a=np.asarray(tail)
    out={}
    angles=[]
    for i in range(6):
        u=i/5.
        # Each joint sees a delayed command. Small phase offsets accumulate along the chain.
        delay=.153*u
        goals=np.stack([np.interp(times-delay,times,x) for x in a.T],axis=1)
        y,h,sit=spring(goals,5.9-2.5*u,.82-.2*u,dt).T
        pitch=[-.48,-.83,-.974,-.89,-.615,-.18][i]+h*(.72+.52*sin(pi*u)+.32*u)+u*.08
        yaw=y*(.74+.59*u)
        pitch=pitch*(1-sit)+sit*(-.43+.5*u)
        yaw=yaw*(1-sit)+sit*(.29+1.24*u)
        angles.append(np.column_stack((np.clip(pitch,-1.12,.88),np.clip(yaw,-1.41,1.54))))
    out['tail']=np.stack(angles,axis=1)
    roots=spring(ears,8.8,.77,dt).reshape(-1,2,3)
    tips=spring(roots,5.8,.47,dt)
    out['ears']=roots
    out['bend']=np.clip(1.27*(tips-roots),-.27,.27)
    out['bend'][:,:,0]+=bob[:,None]*.11
    out['tongue']=spring(tongue,5.4,.62,dt)
    return out

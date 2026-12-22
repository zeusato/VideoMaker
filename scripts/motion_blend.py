"""Quintic C2 fade, cubic C1 Hermite bridge and exact critically damped tracking of a linearly moving target."""
import math
import numpy as np

def fade(u):
    t=min(1.,max(0.,float(u)))
    return t*t*t*(10+t*(-15+6*t))

def join(u,a,b,velocity_a,velocity_b,duration):
    """Hermite bridge. Positions and velocities share units and seconds."""
    if duration<=0: raise ValueError('duration')
    t=max(0.,min(1.,u))
    return (1-t*t*(3-2*t))*a+t*t*(3-2*t)*b+duration*t*(1-t)*((1-t)*velocity_a-t*velocity_b)

def follow(samples,fps,omega):
    if fps<=0 or omega<=0:raise ValueError('positive fps and frequency required')
    x=np.asarray(samples,dtype=float)
    if x.ndim==0 or len(x)==0 or not np.isfinite(x).all():
        raise ValueError('Expected finite, nonempty samples')
    result=x.copy()
    dt=1/fps
    decay=math.exp(-omega*dt)
    v=np.zeros_like(x[0])
    # response to x'' + 2w x' + w²(x - goal) = 0
    for i in range(1,len(x)):
        slope=(x[i]-x[i-1])*fps
        a=result[i-1]-x[i-1]+2*slope/omega
        b=v-slope+omega*a
        result[i]=x[i]-2*slope/omega+(a+b*dt)*decay
        v=slope+(b-omega*(a+b*dt))*decay
    return result

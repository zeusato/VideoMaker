"""Animation cues shared by performance, dynamics and foley. Seconds, radians, metres."""
from math import sin,cos,exp,pi
def ramp(t,a,b):
 u=max(0,min(1,(t-a)/(b-a)))
 return u*u*(3-2*u)
def arc(t,a,b,c,d):return ramp(t,a,b)*(1-ramp(t,c,d))
def pulse(t,c,w):return exp(-((t-c)/w)**2)
# Keep beats asymmetric. Let the animal stop moving to listen.
sniffs=(1.65,1.86,9.63,9.87,24.59,24.81,28.02,28.23)
breaths=(.65,1.047,3.14,3.58,12.33,12.8,13.22,14.04,14.46,15.08,16.29,16.72,17.24,17.79,18.36,18.87,19.37,20.04,20.52,21.05,21.48,21.99,22.58,23.18,23.72,25.31,25.74,26.21,26.75,27.18,27.56)
def performance(t):
 sniff=sum(pulse(t,b+.048,.057) for b in sniffs)
 breath=sum(pulse(t,b+.067,.119) for b in breaths)
 stop=(arc(t,1.17,1.56,2.19,2.76)+arc(t,9.12,9.48,10.08,10.53)+arc(t,24.04,24.45,24.98,25.29)+ramp(t,27.64,27.98))
 attentive=arc(t,.63,.87,2.28,2.62)+arc(t,10.05,10.51,11.64,12.33)+arc(t,25,25.46,28.59,28.81)
 # Two head tilts and a restrained flinch at the landing. The butterfly stays on the nose.
 cant=.275*pulse(t,1.91,.49)-.13*pulse(t,2.72,.34)+.105*pulse(t,25.86,.39)-.112*pulse(t,28.27,.27)+.296*pulse(t,29.12,.44)
 pitch=.045*sniff+.077*pulse(t,.96,.26)-.185*arc(t,9.09,9.51,9.98,10.58)-.148*arc(t,24.08,24.5,24.9,25.39)+.076*pulse(t,28.37,.32)-.111*pulse(t,28.75,.093)+.078*pulse(t,29.02,.195)
 yaw=-.15*arc(t,.73,.994,1.19,1.83)+.143*pulse(t,3.58,.34)-.11*pulse(t,24.75,.28)+.073*pulse(t,28.77,.18)
 blink=max(pulse(t,a,w) for a,w in ((1.28,.068),(3.74,.069),(6.24,.068),(10.31,.067),(15.7,.066),(18.53,.062),(22.9,.064),(25.13,.082),(28.68,.081),(28.89,.054)))
 return sniff,breath,stop,attentive,cant,pitch,yaw,blink

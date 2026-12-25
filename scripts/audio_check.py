import sys,numpy as np,wave
from scipy.signal import butter,sosfilt
w=wave.open(sys.argv[1]);n=w.getnframes();d=np.frombuffer(w.readframes(n),np.uint8).reshape(-1,3);x=((d[:,0].astype(np.int32)<<8)|(d[:,1].astype(np.int32)<<16)|(d[:,2].astype(np.int32)<<24))/2**31;x=x.reshape(-1,2)
print('samples',n,'sec',n/48000)
bands=[(20,100),(100,400),(400,2000),(2000,10000)];f=[sosfilt(butter(4,b,'bandpass',fs=48000,output='sos'),x,axis=0) for b in bands]
for a,b in [(0,5),(5,10),(10,15),(15,17),(17,20),(20,25),(25,30),(30,35),(35,41),(41,47),(47,52),(52,57),(57,60.4),(60.4,63.8),(63.8,70),(70,75),(75,80),(80,85),(85,91.6),(91.6,100),(100,106),(106,112),(112,117),(117,120)]:
    s=slice(int(a*48000),int(b*48000));db=lambda v:20*np.log10(np.sqrt(np.mean(v**2))+1e-9)
    print(f"{a:5.1f}-{b:5.1f} L{db(x[s,0]):6.1f} R{db(x[s,1]):6.1f} | "+" ".join(f"{db(q[s]):6.1f}" for q in f))

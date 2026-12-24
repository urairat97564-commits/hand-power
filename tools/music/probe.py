# วัดเครื่องดนตรี: เวลาเข้า (attack) หางเสียง ความดัง ที่ความแรง 80 ในช่วงเสียงกลางของเครื่องนั้น
import mido, subprocess, numpy as np, os, sys, json
from scipy.io import wavfile
from concurrent.futures import ThreadPoolExecutor
SF='/usr/share/sounds/sf2/MuseScore_General_Full.sf2'
I={ 'vl1s':(20,49,74),'vl1f':(20,48,74),'vl1p':(20,45,74),'vl1t':(20,44,74),'vl2s':(25,49,67),'vl2f':(25,48,67),'vl2p':(25,45,67),'vlas':(30,49,60),'vlaf':(30,48,60),'vlap':(30,45,60),'vlat':(30,44,60),
 'vcs':(40,49,48),'vcf':(40,48,48),'vcp':(40,45,48),'vct':(40,44,48),'cbs':(50,49,36),'cbf':(50,48,36),'cbp':(50,45,36),'cbt':(50,44,36),'solovl':(0,40,74),'solovl2':(8,40,74),'solovc':(0,42,55),
 'harp':(0,46,67),'cel':(0,8,79),'glock':(0,9,84),'mbox':(0,10,79),'vib':(0,11,72),'piano':(0,0,65),'mpiano':(8,0,65),'tbell':(0,14,62),'cbell':(8,14,62),
 'fl':(0,73,76),'picc':(0,72,88),'ob':(0,68,72),'eh':(0,69,62),'cl':(0,71,67),'bn':(0,70,50),'rec':(0,74,76),'oca':(0,79,76),'panfl':(0,75,74),'whis':(0,78,81),'shak':(0,77,72),
 'hn':(0,60,57),'tp':(0,56,67),'tb':(0,57,53),'tba':(0,58,38),'brs':(0,61,60),'choir':(0,52,64),'ooh':(0,53,64),'solovox':(0,85,69),'organ':(0,19,60),'acc':(0,21,67),'acc2':(8,21,67),'dulc':(0,15,69),
 'warm':(0,89,60),'halo':(0,94,60),'sweep':(0,95,60),'bowed':(0,92,67),'space':(0,91,60),'crystal':(0,98,76),'fant':(0,88,67),'nyl':(0,24,60),'mand':(16,25,67),'timp':(0,47,43),'taiko':(0,116,50),'cbd':(8,116,45),'mtom':(0,117,50),'revc':(0,119,60),'bzpiano':(0,1,60),'hpsi':(0,6,65) }
def run(k):
    b,p,n=I[k]; m=mido.MidiFile(ticks_per_beat=960); t=mido.MidiTrack(); m.tracks.append(t); t.append(mido.MetaMessage('set_tempo',tempo=500000,time=0))
    t.append(mido.Message('control_change',control=0,value=b,time=0)); t.append(mido.Message('program_change',program=p,time=0)); t.append(mido.Message('note_on',note=n,velocity=80,time=960)); t.append(mido.Message('note_off',note=n,velocity=0,time=1920*2)); t.append(mido.MetaMessage('end_of_track',time=1920*3)); m.save(f'pr_{k}.mid')
    subprocess.run(['fluidsynth','-ni','-q','-F',f'pr_{k}.wav','-r','48000','-O','float','-R','0','-C','0','-g','1.0','-o','synth.dynamic-sample-loading=1','-o','synth.midi-bank-select=mma' if b>127 else 'synth.midi-bank-select=gs',SF,f'pr_{k}.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    sr,x=wavfile.read(f'pr_{k}.wav'); x=x.astype(np.float64); x=x if x.ndim==2 else np.stack([x,x],1); os.remove(f'pr_{k}.wav'); os.remove(f'pr_{k}.mid')
    e=np.sqrt(np.convolve((x**2).sum(1),np.ones(480)/480,'same')); s0=int(.5*sr); on=e[s0:s0+2*sr]; pk=on.max(); a=np.argmax(on>pk*.5)/sr; off=e[s0+2*sr:]; r=np.argmax(off<pk*.1)/sr if (off<pk*.1).any() else 3
    st=e[s0+int(1.8*sr)]/pk; X=np.abs(np.fft.rfft(x[s0:s0+2*sr].sum(1)*np.hanning(2*sr))); f=np.fft.rfftfreq(2*sr,1/sr); cen=(X*f).sum()/X.sum(); f0=440*2**((n-69)/12); w=(f>f0*.94)&(f<f0*1.06); pf=f[w][np.argmax(X[w])]
    return k,dict(pk=round(20*np.log10(pk),1),rms=round(20*np.log10(np.sqrt((x[s0:s0+2*sr]**2).sum(1).mean())),1),att=round(a*1000),rel=round(r*1000),sus=round(float(st),2),cen=round(cen),cents=round(1200*np.log2(pf/f0),1),lr=round(20*np.log10((x[:,0].std()+1e-9)/(x[:,1].std()+1e-9)),1))
with ThreadPoolExecutor(4) as ex: R=dict(ex.map(run,I))
json.dump(R,open('inst.json','w'))
for k,v in R.items(): print(k.ljust(8),' '.join(f'{a}={b}' for a,b in v.items()))

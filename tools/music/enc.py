# เข้ารหัส: ลูปมีขอบเผื่อหัวท้าย (เสียงวนรอบพอดี) → .ogg (Opus) + .mp3 สำรอง
import numpy as np, subprocess, json, sys
from scipy.io import wavfile
from concurrent.futures import ThreadPoolExecutor
import warnings; warnings.filterwarnings('ignore')
import os; os.makedirs('enc',exist_ok=True); OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../snd'); PAD=.4; J=[('title',1,2,96),('day',1,2,88),('night',1,2,80),('battle',1,2,104),('boss',1,2,104),('win',0,2,96),('lose',0,2,80),('wind',1,2,56),('river',1,2,72),('cricket',1,2,56),('fauna',0,1,48),('steps',0,1,48),('estep',0,1,48),('ui',0,2,72)]
def run(j):
    n,loop,ch,br=j; sr,x=wavfile.read(n+'.wav'); L=len(x)/sr
    if ch==1: x=x.astype(np.int32).mean(1).astype(np.int16)[:,None]
    if loop: k=int(PAD*sr); x=np.concatenate([x[-k:],x,x[:k]])
    wavfile.write(f'enc/{n}.wav',sr,x)
    subprocess.run(['ffmpeg','-y','-v','error','-i',f'enc/{n}.wav','-c:a','libopus','-b:a',f'{br}k','-vbr','on','-compression_level','10','-application','audio','-map_metadata','-1',f'{OUT}/{n}.ogg'],check=True)
    subprocess.run(['ffmpeg','-y','-v','error','-i',f'enc/{n}.wav','-c:a','libmp3lame','-b:a',f'{ {96:112,104:112,88:96,80:96,72:80,56:64,48:56}[br]}k','-ar','44100' if br>60 else '32000','-map_metadata','-1',f'{OUT}/{n}.mp3'],check=True)
    import os; return n,round(L,4),loop,os.path.getsize(f'{OUT}/{n}.ogg')//1024,os.path.getsize(f'{OUT}/{n}.mp3')//1024
with ThreadPoolExecutor(4) as ex: R=list(ex.map(run,[j for j in J if len(sys.argv)<2 or j[0] in sys.argv[1:]]))
for r in R: print(*r)
print('ogg',sum(r[3] for r in R),'KB  mp3',sum(r[4] for r in R),'KB')

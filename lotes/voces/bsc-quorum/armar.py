# Arma el reel BSC sin quorum en la sesion: uv run python lotes/voces/bsc-quorum/armar.py <lote en lotes/> <salida>
import sys,json,os,shutil,wave
V=os.path.dirname(os.path.abspath(__file__))+'/'; R=os.path.abspath(V+'../../..')
sys.path.insert(0,R+'/scripts/guineo'); import generar as g
A=json.load(open(V+'andrea.json'))
def voz(t,base,voice=None):
    a=A[t]; shutil.copy(V+a['wav'],base+'.wav')
    with wave.open(base+'.wav') as w: return base+'.wav',w.getnframes()/w.getframerate(),a['marcas']
g.voz=voz; g.main(os.path.abspath(sys.argv[1]),sys.argv[2])

"""Puts muscle activity measured by others into the four movements of the ankle viewer (motion.emg). Right leg only; None = no measurement, drawn in grey-brown.
sprained steps : Gehring 2013, one real sprain of one player during a 180 degree cut, by time from foot contact (-200 to 300 ms). 1 = the mean amplitude of the same player's 16 uninjured cuts; 'band' is their range.
uninjured cut  : each muscle as a share of its own peak, by percent of stance. Scherpereel 2023 (8 muscles, median of 8-9 persons, -60 to 160 %), Maniar 2019 (5 muscles, 8 men, contact to toe-off)
                 with Oliveira 2013 before contact (22 men; cross-faded over the first tenth of stance), and Oliveira 2013 alone for the tensor fasciae latae and the trunk (up to toe-off).
uninjured run  : the runner's own surface EMG that already is in viewer_run.
usage: python3 ankle/make_emg.py   (after make_motion.py, make_motion_cut.py and make_motion_sprain.py, before viewer_meta_ankle.py)"""
import json,os
import numpy as np
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J=lambda p:json.load(open(f'{H}/{p}')); FIG=J('ankle/emg_figures.json'); CUT=J('ankle/cut_emg.json'); RUN=J('viewer_run/motion.json')
OF=dict(tibant='TA',perlong='PL',soleus='SOL',gaslat='GASLAT',gasmed='GASMED',vaslat='VL',vasmed='VM',recfem='RF',bflh='BF',semimem='MH',semiten='MH',grac='GRAC',tfl='TFL',glmax1='GMAX',glmax2='GMAX',glmax3='GMAX',glmed1='GMED',glmed2='GMED',glmed3='GMED')
SKIN=dict(EOB=['ext_obl_r'],RAB=['rect_abd_r'],ESP=['iliocost_lum_r','longissimus_r','spinalis_r'])
ser=lambda v:[None if not np.isfinite(x) else round(float(x),3) for x in v]
def pack(t,ch,skin={},band={},norm='',scale=100):
    return dict(channels={k:ser(v) for k,v in ch.items()},left={},of={m:c for m,c in OF.items() if c in ch},skin={n:ser(skin[k]) for k in skin for n in SKIN[k]},band={k:[ser(a),ser(b)] for k,(a,b) in band.items()},scale=scale,norm=norm,events={})
def inj(t):
    G=FIG['gehring']; ms=G['ms']; f=lambda v:np.interp(t*1e3,ms,np.array(v)/100,right=np.nan); M=G['muscles']
    return pack(t,{k:f(v['injury']) for k,v in M.items()},band={k:(f(v['low']),f(v['high'])) for k,v in M.items()},norm='1 = mean amplitude of the 16 uninjured cuts of the same player')
def cut(t,stance=.29):
    x=t/stance; pk=lambda v:v/np.nanmax(v); xs=np.array(CUT['x_percent_of_stance'])/100; ch={{'MGAS':'GASMED'}.get(k,k):pk(np.interp(x,xs,v['mean'])) for k,v in CUT['emg'].items()}
    O=FIG['oliveira']; M=FIG['maniar']; ox=np.array(O['x']); ox=np.where(ox<0,ox*O['before_per_stance'],ox); xm=np.array(M['percent_of_stance'])/100
    ol=lambda k:np.interp(x,ox,np.array(O['muscles'][k])/100,right=np.nan); w=np.clip(x/.1,0,1)
    for k,o in dict(PL='PL',SOL='SOL',VM='VM',MH='ST',GASLAT='GASMED').items(): ch[k]=(1-w)*np.nan_to_num(ol(o))+w*np.interp(x,xm,np.array(M['muscles'][k])/100,right=np.nan)
    ch['TFL']=ol('TFL'); return pack(t,ch,skin={k:ol(k) for k in SKIN},norm='1 = peak of each muscle in this movement')
def run(t):
    E=RUN['emg']['channels']; a,b=RUN['events']['RFS1'],RUN['events']['RFS2']; tr=np.array(RUN['time']); u=a+np.mod(t,b-a); u=np.where(u>tr[-1],u-(b-a),u)
    return pack(t,{k:np.interp(u,tr,v) for k,v in E.items()},norm='1 = peak of each muscle in this run')
if __name__=='__main__':
    for f,g in (('motion',inj),('motion_run',inj),('motion_cut_ok',cut),('motion_run_ok',run)):
        p=f'{H}/viewer_ankle/{f}.json'; m=json.load(open(p)); t=np.array(m['time']); m['emg']=g(t); json.dump(m,open(p,'w'),separators=(',',':'),ensure_ascii=False)
        i=[int(np.argmin(abs(t-q/1e3))) for q in (-100,0,45,75,110,140,180,250,350)]; print(f,{k:[None if v[j] is None else round(v[j]*100) for j in i] for k,v in m['emg']['channels'].items()},list(m['emg']['skin']))

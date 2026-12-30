# -*- coding: utf-8 -*-
"""Build the Motion EMG Archive as a self-contained static site (GitHub Pages / any static host).
Run from the project root:  python3 mesh/build_site.py        -> dist/site/ (+ dist/motion-emg-archive.zip unless NO_ZIP=1)
Inputs: index.html (walking card), card_*/index.html, viewer*/ (4 viewers), card_data_*.json, docs/*.md, mesh/README.md,
CHANGELOG.md, dist/*_viewer_offline.html (built with mesh/build_offline.py when missing)."""
import pathlib,shutil,re,html,zipfile,os,sys,json,subprocess,datetime
ROOT=pathlib.Path('.'); OUT=pathlib.Path('dist/site'); TOP='motion-emg-archive'
SITE='Motion EMG Archive'; SITE_KO='동작 근전도 아카이브'
BASE_URL='https://kkh4325.github.io/motion-anatomy-archive/'; REPO_URL='https://github.com/kkh4325/motion-anatomy-archive'
sys.path.insert(0,str((ROOT/'mesh').resolve())); import site_emg
TODAY=datetime.date.today().isoformat()
if OUT.exists(): shutil.rmtree(OUT)
for d in ['gait/viewer','run/viewer','stairs/viewer','stairs2/viewer','stairsup/viewer','stairsup2/viewer','sts/viewer','sit/viewer','pitch/viewer','pitch2/viewer','lift/viewer','hamstring','elbow','src/elbow','ankle','ankle/viewer','src/ankle','src/card3d','src/lift','src/hamstring','src/sts','src/sit','src/pitch','src/sit/ref','src/stairs','src/stairs_lencioni','src/stairs_up','docs','src/mesh','src/emg','src/trunk','src/rajagopal_sim','offline','emg','methods','data','changelog']:
    (OUT/d).mkdir(parents=True,exist_ok=True)
VIEWER_ART='https://claude.ai/artifact/7dYTJuGimxFX9G12V25d79'; CARD_ART='https://claude.ai/artifact/Wivv31sHkRrzmZKoKXwM7v'
RUN_VIEWER_ART='https://claude.ai/artifact/M6C5z5aELKrnYLwPdwiXxK'; RUN_CARD_ART='https://claude.ai/artifact/8U1ypF7WFp1K2dwNe6sdyD'
STAIRS_VIEWER_ART='https://claude.ai/artifact/NxaYZW9XSUbiQKsayhcPnf'; STAIRS_CARD_ART='https://claude.ai/artifact/8hm7Zcvw3durz32NVDRvig'
_AU=json.loads((ROOT/'stairs_lencioni/artifact_urls.json').read_text()) if (ROOT/'stairs_lencioni/artifact_urls.json').exists() else {'viewer':'STAIRS2_VIEWER_URL','card':'STAIRS2_CARD_URL'}
STAIRS2_VIEWER_ART=_AU['viewer']; STAIRS2_CARD_ART=_AU['card']
STAIRSUP_VIEWER_URL=BASE_URL+'stairsup/viewer/index.html'; STAIRSUP_CARD_URL=BASE_URL+'stairsup/index.html'   # Card 04 lives on the site only (no claude.ai artifact)
STAIRSUP2_VIEWER_URL=BASE_URL+'stairsup2/viewer/index.html'; STAIRSUP2_CARD_URL=BASE_URL+'stairsup2/index.html'   # Card 04b (site only)
STS_VIEWER_URL=BASE_URL+'sts/viewer/index.html'; STS_CARD_URL=BASE_URL+'sts/index.html'   # Card 05 (sit-to-stand)
SIT_VIEWER_URL=BASE_URL+'sit/viewer/index.html'; SIT_CARD_URL=BASE_URL+'sit/index.html'   # Card 06 (stand-to-sit)
PITCH_VIEWER_URL=BASE_URL+'pitch/viewer/index.html'; PITCH_CARD_URL=BASE_URL+'pitch/index.html'; PITCH2_VIEWER_URL=BASE_URL+'pitch2/viewer/index.html'; PITCH2_CARD_URL=BASE_URL+'pitch2/index.html'   # Cards 07, 08 (baseball pitch; OpenBiomechanics data, CC BY-NC-SA 4.0: no offline bundle, not in the EMG archive because it has no EMG)
LIFT_VIEWER_URL=BASE_URL+'lift/viewer/index.html'; LIFT_CARD_URL=BASE_URL+'lift/index.html'   # Card 09 (lifting: stoop and squat in one viewer; not in the EMG archive because its EMG has no maximal-contraction reference)
ELBOW_CARD_URL=BASE_URL+'elbow/index.html'   # Card 11 (injury card: pitching, inner elbow; 100 pitchers of OpenBiomechanics, CC BY-NC-SA 4.0)
ANKLE_CARD_URL=BASE_URL+'ankle/index.html'   # Card 12 (injury card: ankle sprain; curves read from Kristianslund 2011 and literature; its viewer shares the meshes of the running viewer)
HAM_CARD_URL=BASE_URL+'hamstring/index.html'   # Card 10 (injury card: running, hamstring; group data and literature, no viewer of its own)
# ---------------------------------------------------------------- cards + viewers (artifact links -> relative links)
def relink(text,pairs):
    tot=0
    for a,b in pairs:
        tot+=text.count(a); text=text.replace(a,b)
    return text,tot
for key,src_card,src_viewer,card_pairs,viewer_pairs in [
    ('gait',ROOT/'index.html',ROOT/'viewer',[(VIEWER_ART,'viewer/index.html'),(RUN_CARD_ART,'../run/index.html'),(STAIRS_CARD_ART,'../stairs/index.html'),(STAIRS2_CARD_ART,'../stairs2/index.html')],[(CARD_ART,'../index.html'),(VIEWER_ART,'')]),
    ('run',ROOT/'card_run/index.html',ROOT/'viewer_run',[(RUN_VIEWER_ART,'viewer/index.html'),(HAM_CARD_URL,'../hamstring/index.html'),(CARD_ART,'../gait/index.html'),(STAIRS_CARD_ART,'../stairs/index.html'),(STAIRS2_CARD_ART,'../stairs2/index.html')],[(RUN_CARD_ART,'../index.html'),(CARD_ART,'../../gait/index.html'),(VIEWER_ART,''),(RUN_VIEWER_ART,'')]),
    ('stairs',ROOT/'card_stairs/index.html',ROOT/'viewer_stairs',[(STAIRS_VIEWER_ART,'viewer/index.html'),(STAIRSUP_CARD_URL,'../stairsup/index.html'),(CARD_ART,'../gait/index.html'),(RUN_CARD_ART,'../run/index.html'),(STAIRS2_CARD_ART,'../stairs2/index.html')],[(STAIRS_CARD_ART,'../index.html'),(CARD_ART,'../../gait/index.html'),(RUN_CARD_ART,'../../run/index.html'),(VIEWER_ART,''),(RUN_VIEWER_ART,''),(STAIRS_VIEWER_ART,'')]),
    ('stairs2',ROOT/'card_stairs2/index.html',ROOT/'viewer_stairs2',[(STAIRS2_VIEWER_ART,'viewer/index.html'),(STAIRSUP2_CARD_URL,'../stairsup2/index.html'),(STAIRS_CARD_ART,'../stairs/index.html'),(CARD_ART,'../gait/index.html'),(RUN_CARD_ART,'../run/index.html')],[(STAIRS2_CARD_ART,'../index.html'),(STAIRS_CARD_ART,'../../stairs/index.html'),(CARD_ART,'../../gait/index.html'),(RUN_CARD_ART,'../../run/index.html'),(VIEWER_ART,''),(RUN_VIEWER_ART,''),(STAIRS_VIEWER_ART,''),(STAIRS2_VIEWER_ART,'')]),
    ('stairsup',ROOT/'card_stairsup/index.html',ROOT/'viewer_stairsup',[(STAIRSUP_VIEWER_URL,'viewer/index.html'),(STAIRSUP2_CARD_URL,'../stairsup2/index.html'),(STAIRS_VIEWER_ART,'../stairs/viewer/index.html'),(STAIRS_CARD_ART,'../stairs/index.html'),(STAIRS2_CARD_ART,'../stairs2/index.html'),(CARD_ART,'../gait/index.html'),(RUN_CARD_ART,'../run/index.html')],[(STAIRSUP_CARD_URL,'../index.html'),(STAIRSUP_VIEWER_URL,''),(STAIRS_CARD_ART,'../../stairs/index.html'),(CARD_ART,'../../gait/index.html'),(RUN_CARD_ART,'../../run/index.html'),(VIEWER_ART,''),(RUN_VIEWER_ART,''),(STAIRS_VIEWER_ART,''),(STAIRS2_VIEWER_ART,'')]),
    ('stairsup2',ROOT/'card_stairsup2/index.html',ROOT/'viewer_stairsup2',[(STAIRSUP2_VIEWER_URL,'viewer/index.html'),(STAIRS2_VIEWER_ART,'../stairs2/viewer/index.html'),(STAIRSUP_VIEWER_URL,'../stairsup/viewer/index.html'),(STAIRS2_CARD_ART,'../stairs2/index.html'),(STAIRSUP_CARD_URL,'../stairsup/index.html'),(STAIRS_CARD_ART,'../stairs/index.html'),(CARD_ART,'../gait/index.html'),(RUN_CARD_ART,'../run/index.html')],[(STAIRSUP2_CARD_URL,'../index.html'),(STAIRSUP2_VIEWER_URL,''),(STAIRS2_CARD_ART,'../../stairs2/index.html'),(STAIRS_CARD_ART,'../../stairs/index.html'),(CARD_ART,'../../gait/index.html'),(RUN_CARD_ART,'../../run/index.html'),(VIEWER_ART,''),(RUN_VIEWER_ART,''),(STAIRS_VIEWER_ART,''),(STAIRS2_VIEWER_ART,'')]),
    ('sts',ROOT/'card_sts/index.html',ROOT/'viewer_sts',[(STS_VIEWER_URL,'viewer/index.html'),(SIT_CARD_URL,'../sit/index.html'),(STAIRSUP2_CARD_URL,'../stairsup2/index.html'),(STAIRSUP_CARD_URL,'../stairsup/index.html'),(STAIRS2_CARD_ART,'../stairs2/index.html'),(STAIRS_CARD_ART,'../stairs/index.html'),(CARD_ART,'../gait/index.html'),(RUN_CARD_ART,'../run/index.html')],[(STS_CARD_URL,'../index.html'),(STS_VIEWER_URL,''),(CARD_ART,'../../gait/index.html'),(VIEWER_ART,'')]),
    ('sit',ROOT/'card_sit/index.html',ROOT/'viewer_sit',[(SIT_VIEWER_URL,'viewer/index.html'),(STS_VIEWER_URL,'../sts/viewer/index.html'),(STS_CARD_URL,'../sts/index.html'),(STAIRSUP2_CARD_URL,'../stairsup2/index.html'),(STAIRS2_CARD_ART,'../stairs2/index.html'),(STAIRS_CARD_ART,'../stairs/index.html'),(CARD_ART,'../gait/index.html'),(RUN_CARD_ART,'../run/index.html')],[(SIT_CARD_URL,'../index.html'),(SIT_VIEWER_URL,''),(CARD_ART,'../../gait/index.html'),(VIEWER_ART,'')]),
    ('pitch',ROOT/'card_pitch/index.html',ROOT/'viewer_pitch',[(PITCH_VIEWER_URL,'viewer/index.html'),(PITCH2_CARD_URL,'../pitch2/index.html'),(ELBOW_CARD_URL,'../elbow/index.html'),(SIT_CARD_URL,'../sit/index.html'),(STS_CARD_URL,'../sts/index.html'),(STAIRSUP2_CARD_URL,'../stairsup2/index.html')],[(PITCH_CARD_URL,'../index.html'),(PITCH_VIEWER_URL,''),(CARD_ART,'../../gait/index.html'),(VIEWER_ART,'')]),
    ('pitch2',ROOT/'card_pitch2/index.html',ROOT/'viewer_pitch2',[(PITCH2_VIEWER_URL,'viewer/index.html'),(PITCH_CARD_URL,'../pitch/index.html'),(ELBOW_CARD_URL,'../elbow/index.html'),(SIT_CARD_URL,'../sit/index.html'),(STS_CARD_URL,'../sts/index.html'),(STAIRSUP2_CARD_URL,'../stairsup2/index.html')],[(PITCH2_CARD_URL,'../index.html'),(PITCH2_VIEWER_URL,''),(CARD_ART,'../../gait/index.html'),(VIEWER_ART,'')]),
    ('lift',ROOT/'card_lift/index.html',ROOT/'viewer_lift',[(LIFT_VIEWER_URL,'viewer/index.html'),(STS_CARD_URL,'../sts/index.html'),(SIT_CARD_URL,'../sit/index.html')],[(LIFT_CARD_URL,'../index.html'),(LIFT_VIEWER_URL,''),(CARD_ART,'../../gait/index.html'),(VIEWER_ART,'')])]:
    card,n=relink(src_card.read_text(encoding='utf-8'),card_pairs); (OUT/key/'index.html').write_text(card,encoding='utf-8')
    for f in ['index.html','scene.json','motion.json','three.min.js','muscles_mesh.json','muscles_skin.json','collision.json','literature_foot.json']:
        if (src_viewer/f).exists(): shutil.copy(src_viewer/f, OUT/key/'viewer'/f)
    v,m=relink((OUT/key/'viewer/index.html').read_text(encoding='utf-8'),viewer_pairs); (OUT/key/'viewer/index.html').write_text(v,encoding='utf-8')
    mo,k=relink((OUT/key/'viewer/motion.json').read_text(encoding='utf-8'),viewer_pairs); (OUT/key/'viewer/motion.json').write_text(mo,encoding='utf-8')
    json.loads(mo)
    if key=='lift':   # the second movement of the same viewer
        mo2,k2=relink((src_viewer/'motion_squat.json').read_text(encoding='utf-8'),viewer_pairs); json.loads(mo2); (OUT/key/'viewer/motion_squat.json').write_text(mo2,encoding='utf-8'); mo+=mo2; k+=k2
    left=sum(x.count('claude.ai/artifact') for x in (card,v,mo))
    print(f'{key}: card links replaced {n}, viewer html {m}, motion meta {k}; artifact links left {left}')
_ham,_n=relink((ROOT/'card_hamstring/index.html').read_text(encoding='utf-8'),[(BASE_URL+'run/viewer/index.html','../run/viewer/index.html'),(BASE_URL+'run/index.html','../run/index.html')]); (OUT/'hamstring/index.html').write_text(_ham,encoding='utf-8'); print('hamstring: card links replaced',_n)
_elb,_n=relink((ROOT/'card_elbow/index.html').read_text(encoding='utf-8'),[(PITCH_VIEWER_URL,'../pitch/viewer/index.html'),(PITCH_CARD_URL,'../pitch/index.html'),(PITCH2_CARD_URL,'../pitch2/index.html'),(HAM_CARD_URL,'../hamstring/index.html')]); (OUT/'elbow/index.html').write_text(_elb,encoding='utf-8'); print('elbow: card links replaced',_n)
for _c in ('elbow','ankle'): shutil.copy(ROOT/'viewer/three.min.js', OUT/_c/'three.min.js')   # the 3D figure inside these two cards
_ank,_n=relink((ROOT/'card_ankle/index.html').read_text(encoding='utf-8'),[(BASE_URL+'ankle/viewer/index.html','viewer/index.html'),(BASE_URL+'stairs2/viewer/index.html','../stairs2/viewer/index.html'),(BASE_URL+'stairs2/index.html','../stairs2/index.html'),(BASE_URL+'run/index.html','../run/index.html'),(HAM_CARD_URL,'../hamstring/index.html'),(ELBOW_CARD_URL,'../elbow/index.html')]); (OUT/'ankle/index.html').write_text(_ank,encoding='utf-8'); print('ankle: card links replaced',_n)
# ---------------------------------------------------------------- offline single-file viewers (built when missing)
# Card 12's viewer: motions, ligaments and page are its own, the model meshes are those of the running viewer
for f in ('index.html','motion.json','motion_cut_ok.json','motion_run.json','motion_run_ok.json','ligaments.json'):
    t,_n=relink((ROOT/'viewer_ankle'/f).read_text(encoding='utf-8'),[(BASE_URL+'ankle/index.html','../index.html'),(BASE_URL+'ankle/viewer/index.html',''),(CARD_ART,'../../gait/index.html'),(VIEWER_ART,'')]); (OUT/'ankle/viewer'/f).write_text(t,encoding='utf-8')
    if f.endswith('.json'): json.loads(t)
for f in ('scene.json','muscles_mesh.json','muscles_skin.json','collision.json','three.min.js'): shutil.copy(ROOT/'viewer_run'/f, OUT/'ankle/viewer'/f)
for src,name in [('viewer','gait_viewer_offline.html'),('viewer_run','run_viewer_offline.html'),('viewer_stairs','stairs_viewer_offline.html'),('viewer_stairs2','stairs2_viewer_offline.html'),('viewer_stairsup','stairsup_viewer_offline.html'),('viewer_stairsup2','stairsup2_viewer_offline.html'),('viewer_sts','sts_viewer_offline.html'),('viewer_sit','sit_viewer_offline.html'),('viewer_lift','lift_viewer_offline.html')]:
    p=ROOT/'dist'/name
    if not p.exists():
        print('building',name); subprocess.run([sys.executable,'mesh/build_offline.py',src,str(p)],check=True)
    shutil.copy(p, OUT/'offline'/name)
# ---------------------------------------------------------------- sources
for f in ROOT.glob('*.py'): shutil.copy(f, OUT/'src'/f.name)
for f in ROOT.glob('mesh/*.py'): shutil.copy(f, OUT/'src/mesh'/f.name)
shutil.copy(ROOT/'mesh/README.md', OUT/'src/mesh/README.md')
for f in ROOT.glob('emg/*.py'): shutil.copy(f, OUT/'src/emg'/f.name)
for f in list(ROOT.glob('trunk/*.py'))+list(ROOT.glob('trunk/*.sh'))+list(ROOT.glob('trunk/so_*.json')): shutil.copy(f, OUT/'src/trunk'/f.name)
for f in ROOT.glob('rajagopal_sim/*.py'): shutil.copy(f, OUT/'src/rajagopal_sim'/f.name)
for f in ['card_data_walk.json','card_data_run.json','card_data_stairs.json','card_data_stairs2.json','card_data_stairsup.json','card_data_stairsup2.json','card_data_sts.json','card_data_sit.json','card_data_pitch.json','card_data_pitch2.json','card_data_stoop.json','card_data_squat.json']: shutil.copy(ROOT/f, OUT/'src'/f)
for f in list(ROOT.glob('sts/*.py'))+list(ROOT.glob('sts/*.sh'))+list(ROOT.glob('sts/*.json')): shutil.copy(f, OUT/'src/sts'/f.name)
for f in list(ROOT.glob('sit/*.py'))+list(ROOT.glob('sit/*.sh'))+list(ROOT.glob('sit/*.json')): shutil.copy(f, OUT/'src/sit'/f.name)
for f in list(ROOT.glob('pitch/*.py'))+list(ROOT.glob('pitch/*.json'))+list(ROOT.glob('pitch/*.md')): shutil.copy(f, OUT/'src/pitch'/f.name)
for f in list(ROOT.glob('lift/*.py'))+list(ROOT.glob('lift/*.json'))+list(ROOT.glob('lift/*.md')): shutil.copy(f, OUT/'src/lift'/f.name)
for f in list(ROOT.glob('hamstring/*.py'))+list(ROOT.glob('hamstring/*.json'))+list(ROOT.glob('hamstring/*.md')): shutil.copy(f, OUT/'src/hamstring'/f.name)
for f in list(ROOT.glob('elbow/*.py'))+list(ROOT.glob('elbow/*.json'))+list(ROOT.glob('elbow/*.md')): shutil.copy(f, OUT/'src/elbow'/f.name)
for f in list(ROOT.glob('ankle/*.py'))+list(ROOT.glob('ankle/*.json'))+list(ROOT.glob('ankle/*.md')): shutil.copy(f, OUT/'src/ankle'/f.name)
for f in sorted(ROOT.glob('card3d/*')):
    if f.is_file(): shutil.copy(f, OUT/'src/card3d'/f.name)
for f in list(ROOT.glob('sit/ref/*.py'))+list(ROOT.glob('sit/ref/*.json')): shutil.copy(f, OUT/'src/sit/ref'/f.name)
for f in list(ROOT.glob('stairs_up/*.py'))+list(ROOT.glob('stairs_up/*.json')): shutil.copy(f, OUT/'src/stairs_up'/f.name)
for f in list(ROOT.glob('stairs/*.py'))+list(ROOT.glob('stairs/*.json')): shutil.copy(f, OUT/'src/stairs'/f.name)
for f in list(ROOT.glob('stairs_lencioni/*.py'))+list(ROOT.glob('stairs_lencioni/*.json')): shutil.copy(f, OUT/'src/stairs_lencioni'/f.name)
# ---------------------------------------------------------------- page shell
CSS='''
:root{--bg:#f5f7fa;--surface:#fff;--text:#1b1f24;--text2:#5b646e;--line:#d6dde4;--accent:#1f6fd0;--warm:#a63a1e}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.6 -apple-system,"Pretendard","Noto Sans KR",system-ui,sans-serif}
header.top{background:#fff;border-bottom:1px solid var(--line)}header.top .in{max-width:1100px;margin:0 auto;padding:10px 20px;display:flex;flex-wrap:wrap;align-items:center;gap:6px 18px}
header.top .brand{font-weight:700;font-size:16px;color:var(--text);text-decoration:none;letter-spacing:-.01em}header.top .brand small{font-weight:400;color:var(--text2);font-size:12.5px;margin-left:6px}
header.top nav{display:flex;flex-wrap:wrap;gap:2px 4px;margin-left:auto}header.top nav a{font-size:13.5px;color:var(--text2);text-decoration:none;padding:5px 9px;border-radius:7px}header.top nav a:hover{background:#eef3f8;color:var(--text)}header.top nav a.on{background:#eef3f8;color:var(--accent);font-weight:600}
main{max-width:1100px;margin:0 auto;padding:30px 20px 60px}main.narrow{max-width:900px}
h1{font-size:27px;margin:0 0 6px;letter-spacing:-.02em}h1 small{font-weight:400;color:var(--text2);font-size:16px;margin-left:8px}
.lead{color:var(--text2);margin:0 0 22px;max-width:820px}
h2{font-size:19px;margin:34px 0 12px}h3{font-size:16px;margin:22px 0 8px}
.card{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:20px 22px;box-shadow:0 4px 18px rgba(0,0,0,.04)}
.card h3{margin:0 0 4px;font-size:20px}.card .meta{color:var(--text2);font-size:13px;margin-bottom:12px}
.btns{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
.btn{display:inline-block;padding:8px 14px;border-radius:9px;border:1px solid var(--line);background:#fff;color:var(--text);text-decoration:none;font-size:14px}
.btn.primary{background:var(--accent);border-color:var(--accent);color:#fff}.btn.warm{background:var(--warm);border-color:var(--warm);color:#fff}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}.chip{font-size:13px;padding:5px 10px;border-radius:999px;border:1px solid var(--line);background:#fff;color:var(--text);text-decoration:none}.chip span{color:var(--text2)}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px}.cards2{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px}
.note{border-left:3px solid var(--accent);padding:8px 14px;background:#eef3f8;border-radius:0 8px 8px 0;font-size:13px;margin:10px 0}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:14px 0 6px}.kpi{background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 12px}.kpi .l{font-size:12px;color:var(--text2)}.kpi .v{font-size:24px;font-weight:600}.kpi .s{font-size:11.5px;color:var(--text2)}
footer.site{margin-top:48px;color:var(--text2);font-size:12px;line-height:1.6;border-top:1px solid var(--line);padding-top:16px}a{color:var(--accent)}
ul{padding-left:20px}li{margin:3px 0}body{overflow-wrap:break-word;word-break:keep-all}code,a{overflow-wrap:anywhere}.tblwrap{overflow-x:auto;margin:10px 0}
@media (max-width:600px){h1 small{display:block;margin-left:0}main{padding:20px 14px 50px}}
table.doc{border-collapse:collapse;width:100%;font-size:13px;margin:10px 0}table.doc th,table.doc td{border:1px solid var(--line);padding:6px 8px;vertical-align:top;text-align:left}table.doc th{background:#eef3f8}
code{background:#eef3f8;padding:1px 5px;border-radius:4px;font-size:13px}pre{background:#eef3f8;padding:10px 12px;border-radius:8px;overflow:auto;font-size:12.5px;line-height:1.5}pre code{background:none;padding:0}
.upd{list-style:none;padding:0}.upd li{display:grid;grid-template-columns:110px 1fr;gap:12px;padding:8px 0;border-bottom:1px solid var(--line);font-size:14px}.upd li .d{color:var(--text2);font-variant-numeric:tabular-nums}.upd li b{display:block}
'''
NAV=[('index.html','홈'),('emg/index.html','EMG 아카이브'),('methods/index.html','만드는 법'),('data/index.html','자료·출처'),('changelog/index.html','업데이트')]
FOOT=('근육·몸통/팔 뼈 메시: BodyParts3D © DBCLS (CC BY-SA 2.1 JP) · 모델·데이터: OpenSim, Rajagopal et al. 2016 · 허리·배 근육 모델: Bruno et al. 2015 · Allaire et al. 2020 (ross-wilkinson 저장소, MIT) · '
      '계단 데이터: Camargo et al. 2021 (Mendeley Data, CC BY 4.0) · 계단 II 데이터: Lencioni et al. 2019 (Sci Data, figshare, CC BY 4.0) · 일어서기·앉기 데이터: Boo et al. 2025 Gait120 (Sci Data, figshare, CC BY 4.0) · 들어올리기 데이터: Mohseni et al. 2026 MMH (bioRxiv, CC BY 4.0) · 햄스트링 카드 데이터: Fukuchi et al. 2017 (PeerJ, figshare, CC BY 4.0) · 발 안쪽 근육·족저근막 색: 문헌 평균 곡선(Kelly 2015 · Zelik 2015 · Riddick 2019 · McDonald 2016 · Caravaggi 2009, 논문 그림에서 읽어 냄) · 렌더링: three.js (MIT). '
      '수치는 동작마다 예제 피험자 1명의 한 시행이며 규준치가 아닙니다. 허리·배 근육 색은 모델 추정입니다. 교육용 자료로, 진단과 치료 결정을 대신하지 않습니다. '
      f'글·그림 CC BY-SA 4.0, 코드 MIT · <a href="{REPO_URL}">GitHub 저장소</a> · 빌드 {TODAY}')
def page(title,body,depth=0,desc='',extra_css='',active=None,narrow=True):
    up='../'*depth
    nav=''.join(f'<a href="{up}{h}"{" class=\"on\"" if h==active else ""}>{t}</a>' for h,t in NAV)+f'<a href="{REPO_URL}">GitHub</a>'
    return (f'<!DOCTYPE html>\n<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{html.escape(title)} · {SITE}</title><meta name="description" content="{html.escape(desc or title)}"><style>{CSS}{extra_css}</style></head><body>\n'
            f'<header class="top"><div class="in"><a class="brand" href="{up}index.html">{SITE}<small>{SITE_KO}</small></a><nav>{nav}</nav></div></header>\n'
            f'<main{"" if not narrow else " class=narrow"}>\n{body}\n<footer class="site">{FOOT}</footer></main></body></html>\n')
# ---------------------------------------------------------------- markdown -> html (minimal converter)
def inline(s):
    s=html.escape(s,quote=False)
    s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s)
    s=re.sub(r'`([^`]+)`',r'<code>\1</code>',s)
    s=re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)',r'<a href="\2">\1</a>',s)
    def doi(m):
        d=m.group(1); tail=''
        if d.endswith('.'): d,tail=d[:-1],'.'
        return f'<a href="https://doi.org/{d}">{d}</a>'+tail
    s=re.sub(r'(?<!doi\.org/)(?<![">\w/])(10\.\d{4,9}/[^\s|,)<]+)',doi,s)
    return s
def md2body(md):
    out=[];lines=md.splitlines();i=0;inl=None
    def close():
        nonlocal inl
        if inl: out.append(f'</{inl}>'); inl=None
    while i<len(lines):
        L=lines[i]
        if L.startswith('```'):
            close(); i+=1; code=[]
            while i<len(lines) and not lines[i].startswith('```'): code.append(lines[i]); i+=1
            i+=1; out.append('<pre><code>'+html.escape('\n'.join(code),quote=False)+'</code></pre>'); continue
        if L.startswith('|'):
            close(); rows=[]
            while i<len(lines) and lines[i].startswith('|'):
                cells=[c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-{2,}:?',c) for c in cells): rows.append(cells)
                i+=1
            out.append('<div class="tblwrap"><table class="doc"><tr>'+''.join(f'<th>{inline(c)}</th>' for c in rows[0])+'</tr>'+''.join('<tr>'+''.join(f'<td>{inline(c)}</td>' for c in r)+'</tr>' for r in rows[1:])+'</table></div>'); continue
        m=re.match(r'^(#{1,3}) (.*)',L)
        if m: close(); out.append(f'<h{len(m.group(1))}>{inline(m.group(2))}</h{len(m.group(1))}>'); i+=1; continue
        m=re.match(r'^- (.*)',L)
        if m:
            if inl!='ul': close(); out.append('<ul>'); inl='ul'
            out.append(f'<li>{inline(m.group(1))}</li>'); i+=1; continue
        m=re.match(r'^\d+\. (.*)',L)
        if m:
            if inl!='ol': close(); out.append('<ol>'); inl='ol'
            out.append(f'<li>{inline(m.group(1))}</li>'); i+=1; continue
        if not L.strip(): close(); i+=1; continue
        close(); para=[L]; i+=1
        while i<len(lines) and lines[i].strip() and not re.match(r'^(#{1,3} |- |\d+\. |\||```)',lines[i]): para.append(lines[i]); i+=1
        out.append('<p>'+inline(' '.join(para))+'</p>')
    close(); return '\n'.join(out)
def md_page(md,title,depth,active,desc=''):
    return page(title,md2body(md),depth,desc,active=active)
# ---------------------------------------------------------------- docs
wl=(ROOT/'docs/data_wantlist.md').read_text(encoding='utf-8'); sr=(ROOT/'docs/stairs_refs.md').read_text(encoding='utf-8')
pipe=(ROOT/'mesh/README.md').read_text(encoding='utf-8'); methods_md=(ROOT/'docs/methods.md').read_text(encoding='utf-8'); chlog=(ROOT/'CHANGELOG.md').read_text(encoding='utf-8')
(OUT/'docs/pipeline.html').write_text(md_page(pipe,'파이프라인 상세 (BodyParts3D 메시·뷰어)',1,'methods/index.html'),encoding='utf-8')
(OUT/'docs/data_wantlist.md').write_text(wl,encoding='utf-8'); (OUT/'docs/data_wantlist.html').write_text(md_page(wl,'자료 요청 목록',1,'data/index.html'),encoding='utf-8')
(OUT/'docs/stairs_refs.html').write_text(md_page(sr,'계단 보행 참고 문헌',1,'data/index.html'),encoding='utf-8')
(OUT/'methods/index.html').write_text(md_page(methods_md,'만드는 법',1,'methods/index.html','측정 데이터에서 OpenSim 근골격 시뮬레이션, EMG 처리·비교, 3D 뷰어까지의 과정'),encoding='utf-8')
(OUT/'changelog/index.html').write_text(md_page(chlog,'업데이트 기록',1,'changelog/index.html'),encoding='utf-8')
ATTR='''# 출처와 라이선스 (Attribution)

이 아카이브는 아래 공개 자료를 가공해 만들었습니다. 재배포·수정 시 각 조건을 지켜 주세요.

## 사용한 자료
| 자료 | 용도 | 라이선스·조건 |
|---|---|---|
| **BodyParts3D** (Database Center for Life Science, DBCLS) · lifesciencedb.jp/bp3d · Mitsuhashi N, et al. Nucleic Acids Res 2009;37:D782 | 근육·몸통·팔 뼈의 3D 모양 (`gait/viewer/`, `run/viewer/`, `stairsup/viewer/`, `stairsup2/viewer/`, `stairs/viewer/`, `stairs2/viewer/`, `sts/viewer/`, `sit/viewer/`, `pitch/viewer/`, `pitch2/viewer/`, `lift/viewer/`의 `muscles_mesh.json`, `muscles_skin.json`, `collision.json`은 이 메시를 변형·가공한 파생물) | **CC BY-SA 2.1 JP**. 출처 표시를 유지하고, 파생 메시 파일은 같은 조건(저작자표시-동일조건변경허락)으로만 배포할 수 있습니다. 카드·뷰어 화면의 출처 문구를 지우지 마세요. |
| **OpenSim 4.6** 과 **Rajagopal 2016 전신 근골격 모델**, 예제 피험자의 보행·달리기 마커·지면반력·EMG (opensim-org/opensim-models 저장소, Pipelines/Rajagopal) | 뼈 자세·근육 경로·근활성(CMC)·관절 모멘트 계산 | OpenSim: Apache-2.0. 모델·데이터는 논문 인용 요청: Rajagopal A, et al. IEEE Trans Biomed Eng 2016;63(10):2068-79, doi 10.1109/TBME.2016.2586891. 저장소의 라이선스 파일을 함께 확인하세요. |
| **Bruno 2015 · Allaire 2020 요추·흉추 근육 모델**, ross-wilkinson/opensim-model-fullBodyMuscleActuated 저장소의 `cyclistFullBodyMuscle.osim`에서 요추·복부 근다발 166개의 경로·파라미터를 이식 (Bruno AG, Bouxsein ML, Anderson DE. J Biomech Eng 2015;137(8):081003, DOI 10.1115/1.4030408; 저장소 README에 따르면 Allaire 2020 갱신본) | 허리·배 근육의 **모델 추정** 활성도(정적 최적화, `motion.json`의 `activation_so`·`skin_act`) | 저장소: MIT. 모델은 논문 인용 요청. 이 값은 측정 EMG가 아니라 모델 추정이며, 화면·카드에 그렇게 표시돼 있습니다. |
| **Camargo 2021 계단·경사·평지 보행 데이터셋** (Mendeley Data; Camargo J, Ramanathan A, Flanagan W, Young A. J Biomech 2021;119:110320, DOI 10.1016/j.jbiomech.2021.110320) — 피험자 AB25의 계단 내려가기·오르기 시행(마커·계단 반력판·오른쪽 EMG 11채널)과 정적 시행 | 계단 내려가기 I·오르기 I 카드·뷰어 (`stairs/`, `stairsup/`). 2·4단 반력은 같은 피험자의 다른 시행에서 재구성, 몸통은 마커가 없어 고정(상지 합성 토글은 측정이 아님) | **CC BY 4.0**. 데이터셋과 논문을 인용하고 출처를 표시하세요. 원본 데이터 파일은 이 사이트에 포함하지 않았고(가공 결과만), 다른 피험자의 자료도 없습니다. |
| **Lencioni 2019 보행·계단 데이터셋** (Sci Data; Lencioni T, Carpinella I, Rabuffetti M, Marzegan A, Ferrarin M. Sci Data 2019;6:309, DOI 10.1038/s41597-019-0323-z; figshare 컬렉션 10.6084/m9.figshare.c.4494755) — 피험자 Subject22의 계단 내려가기·오르기 시행(머리·몸통·팔 포함 마커 29개, 첫 단 아래 반력판 1개, 오른쪽 EMG 8채널)과 기립 시행 | 계단 내려가기 II·오르기 II 카드·뷰어 (`stairs2/`, `stairsup2/`). 몸통·팔은 측정값, 왼발 반력은 질량중심 가속도로 재구성 | 논문·데이터 기술은 **CC BY 4.0**(figshare 파일은 CC0 표기). 데이터셋과 논문을 인용하고 출처를 표시하세요. 원본 데이터 파일은 포함하지 않았고(가공 결과만), 다른 피험자의 자료도 없습니다. |
| **Gait120 데이터셋** (Sci Data; Boo J, Seo D, Kim M, Koo S. Sci Data 2025;12:1023, DOI 10.1038/s41597-025-05391-0; figshare 10.6084/m9.figshare.27677016) — 피험자 S013의 의자에서 일어서기·의자에 앉기 시행(각각 마커 39개, 반력판 1개, 오른쪽 EMG 12채널과 최대 수의 수축)과 정적 시행 | 의자에서 일어서기 카드·뷰어 (`sts/`), 의자에 앉기 카드·뷰어 (`sit/`). 몸통·팔은 측정값, 의자가 받치는 힘과 좌우 발 반력 분배는 재구성 | **CC BY 4.0**. 데이터셋과 논문을 인용하고 출처를 표시하세요. 원본 데이터 파일은 포함하지 않았고(가공 결과만), 다른 피험자의 자료도 없습니다. |
| **MMH 데이터셋** (Mohseni M, Hulleck AA, El Rich M, Arjmand N. bioRxiv 2026, DOI 10.64898/2026.04.22.718747, 심사 전 논문) — 참가자 S04가 바닥의 2 kg 물건을 허리 굽혀 드는 시행과 쪼그려 앉아 드는 시행(마커 39개, 발마다 반력판 1개, 양쪽 다리 EMG 12채널). 10명 모두의 같은 두 동작은 요약 수치만 | 들어올리기 카드·뷰어 (`lift/`). 손에 걸린 힘은 물건 무게와 손 움직임으로 추정, 상자는 그림 | **CC BY 4.0**. 데이터셋과 논문을 인용하고 출처를 표시하세요. 원본 데이터 파일은 포함하지 않았습니다(가공 결과만). 10명 비교는 익명 번호별 요약값(`src/lift/survey_ten.json`)입니다. |
| **Fukuchi 2017 달리기 데이터셋** (PeerJ; Fukuchi RK, Fukuchi CA, Duarte M. PeerJ 2017;5:e3298, DOI 10.7717/peerj.3298; figshare 10.6084/m9.figshare.4543435) — 논문에 실린 28명이 세 속도로 달린 관절각·모멘트·일률 곡선과 발판의 힘 | 햄스트링 부상 카드 (`hamstring/`). 그룹 평균과 표준편차만 사용 | **CC BY 4.0**. 데이터셋과 논문을 인용하고 출처를 표시하세요. 원본 데이터 파일은 포함하지 않았습니다(`src/hamstring/speed_28.json`은 그룹 값). |
| **발 안쪽 근육·족저근막 문헌 곡선** (뷰어 v11; Kelly LA et al. J R Soc Interface 2015;12:20141076, DOI 10.1098/rsif.2014.1076 · Zelik KE et al. Eur J Appl Physiol 2015;115:691, DOI 10.1007/s00421-014-3056-x · Riddick R et al. J R Soc Interface 2019;16:20180680, DOI 10.1098/rsif.2018.0680 · McDonald KA et al. PLoS One 2016;11:e0152602, DOI 10.1371/journal.pone.0152602 · Caravaggi P et al. J Exp Biol 2009;212:2491, DOI 10.1242/jeb.025767) | 여섯 뷰어의 발 안쪽 근육(무지외전근·단지굴근·단무지신근·단지신근)과 족저근막 띠의 색 — 논문 그림에서 읽어 낸 **다른 사람들의 평균 곡선**을 이 피험자의 입각기·유각기에 맞춰 펼친 것(측정 아님). 읽어 낸 수치·방법은 저장소 `mesh/literature_src/` | 수치 데이터(집단 평균)만 사용, 논문 본문·그림은 포함하지 않음 · 재배포 시 DOI 출처 표기 |
| **OpenBiomechanics Project** (Driveline Baseball; Boddy K 등, openbiomechanics.org, github.com/drivelineresearch/openbiomechanics) — 익명 대학 투수 두 명의 직구 1개씩(2859_2, 2965_2)과 정적 시행의 마커·반력, 제공자가 계산한 팔 각도·속도·모멘트 | 투구 카드·뷰어 (`pitch/`, `pitch2/`). OpenSim으로 다시 계산하고 시간 축을 바꾼 가공물. 오타니 쇼헤이, 야마모토 요시노부 선수의 측정값이 아님 | **CC BY-NC-SA 4.0 (비영리·동일조건)**. `pitch/`와 `pitch2/`의 `index.html`, `viewer/motion.json`, `src/card_data_pitch.json`, `src/card_data_pitch2.json`, `src/pitch/`와 `src/trunk/so_pitch.json`, `so_pitch2.json`의 수치에 적용. 제공자의 안내: 이윤을 목적으로 하는 개인사업자도 비영리 조건의 대상이고, 프로 스포츠 구단·금융 분석 회사의 관계자는 별도 허가 없이 쓸 수 없음 |
| **OpenBiomechanics Project** (같은 자료의 투수 100명 전체) — 제공자가 계산한 팔꿈치 내반 모멘트, 관절각, 구속·체격 | 팔꿈치 부상 카드 (`elbow/`). 그룹 평균·표준편차·상관만 사용. 움직이는 그림은 투구 2859_2의 움직임을 5 ms 간격으로 다시 뽑아 BodyParts3D 뼈 모형(CC BY-SA 2.1 JP)에 입힌 것 | **CC BY-NC-SA 4.0 (비영리·동일조건)**. `elbow/index.html`과 `src/elbow/`의 JSON도 같은 라이선스 |
| **들어올리기의 몸통 근전도 문헌** (Vakos JP et al. Spine 1994;19:687, DOI 10.1097/00007632-199403001-00008 · Frost DM et al. J Electromyogr Kinesiol 2009;19:e403, DOI 10.1016/j.jelekin.2008.12.002 · Reimeir B et al. Wearable Technol 2023;4:e12, DOI 10.1017/wtc.2023.5 · Schwartz M et al. Int J Environ Res Public Health 2023;20:6468, DOI 10.3390/ijerph20156468) | 들어올리기 카드의 광배근·허리·배 근육 표, 뷰어의 광배근 색(**다른 사람들의 평균**, 굽혀 들기는 환산값) | 논문 인용. 집단 평균 수치만 옮겼고(일부는 그래프에서 읽음) 논문 파일과 그림은 포함하지 않음 |
| **발목 염좌 문헌** (Kristianslund E, Bahr R, Krosshaug T. J Biomech 2011;44:2576, DOI 10.1016/j.jbiomech.2011.07.014의 그림 1·2 · Fong DTP et al. Am J Sports Med 2012;40:2627, DOI 10.1177/0363546512458259의 표 2) | 발목 부상 카드 (`ankle/`). 그림의 곡선을 5 ms 간격으로 읽은 어림값과 표의 수치. 움직이는 그림은 그 각도를 BodyParts3D 뼈 모형(CC BY-SA 2.1 JP)에 입힌 것 | 논문 인용. 읽은 수치만 옮겼고 논문의 그림과 파일은 포함하지 않음 |
| **방향 바꾸기 광학 측정 데이터셋** (Nitschke M, Marzilger R, Leyendecker S, Eskofier BM, Koelewijn AD. Zenodo 2022, DOI 10.5281/zenodo.6949012) 참가자 07, vcut trial0091 | 발목 3D 뷰어의 방향 바꾸기 (`ankle/viewer/`). 마커에서 관절각을 다시 풀고, 크기와 시간을 바꿔 표준 몸 모형에 입힘. | CC BY 4.0, 변경함 |
| **방향 바꾸기와 접질림의 근전도** (Scherpereel K 외. Sci Data 2023;10:924, 데이터 DOI 10.35090/gatech/70296 · Gehring D 외. J Biomech 2013;46:175, DOI 10.1016/j.jbiomech.2012.09.016의 그림 1·2·3(접질린 한 번의 관절각과 근전도) · Maniar N 외. J Biomech 2019;82:186, DOI 10.1016/j.jbiomech.2018.10.021의 그림 1 · Oliveira AS 외. Neuroscience 2013;228:283, DOI 10.1016/j.neuroscience.2012.10.027의 그림 4) | 발목 3D 뷰어의 삐끗하는 움직임, 근육 색과 표시창 (`ankle/viewer/`) | 데이터는 CC BY 4.0(요약 곡선만 실음) · 논문은 그림에서 읽은 숫자만 싣고 그림은 싣지 않음 |
| **DiGiovine 1992** (J Shoulder Elbow Surg 1992;1(1):15-25, DOI 10.1016/S1058-2746(09)80011-6) 표 1의 수치 | 투구 뷰어와 카드의 던지는 팔·어깨 근육(다른 투수들의 구간 평균) | 논문 인용. 표의 수치만 옮겼고 논문 파일은 포함하지 않음 |
| **three.js** r128 (각 뷰어 폴더의 `three.min.js`) | 웹 3D 렌더링 | MIT |
| Perry & Burnfield, *Gait Analysis* 2nd ed. (2010); McFadyen & Winter, J Biomech 1988 (계단 위상) | 보행 8단계 위상 체계와 계단 5위상, 위상별 주동근 설명 | 교과서·논문 내용을 요약·인용. 그림·표를 그대로 복제하지 않았습니다. |

## 이 아카이브 자체의 글·코드
- 설명 글과 그림(카드·뷰어 화면·설명 문구·EMG 아카이브): **CC BY-SA 4.0** (BodyParts3D 파생 파일과 함께 배포하므로 동일조건변경허락). **예외: 투구(`pitch/`, `pitch2/`)의 카드와 움직임·수치 자료는 CC BY-NC-SA 4.0**.
- 파이썬 스크립트(`src/`, 저장소의 `.py`): **MIT**.
- 수치는 동작마다 예제 피험자 1명의 한 시행이며 규준치가 아닙니다(걷기·달리기·계단 I·계단 II·일어서기는 서로 다른 사람; 일어서기와 앉기는 같은 사람의 두 시행; 계단 오르기 I과 내려가기 I은 같은 사람의 같은 시행, 계단 오르기 II와 내려가기 II는 같은 사람·같은 계단의 두 시행). 계단 I 카드(Camargo)의 체간 수치는 몸통을 고정한 모델의 참고값이고, 계단 II 카드(Lencioni)의 몸통·팔 움직임은 측정값이지만 체간 근활성은 모델 추정(체간 EMG 없음)이며 왼발 반력은 재구성값입니다. 교육용 자료이며 진단·치료 결정을 대신하지 않습니다.
- 허리·배 근육의 색(SO)은 모델 추정이고, 달리기·계단의 다리 근육 색(CMC)은 같은 시행 EMG와의 일치도가 걷기보다 낮습니다(EMG 아카이브의 r 표 참고). 재배포할 때 이 안내를 함께 두세요.

## 개인정보
현재 포함된 동작 데이터는 공개 예제 피험자의 것뿐입니다. 환자 본인의 동작을 추가할 때는 그 파일을 공개 사이트에 올리지 말고, 동의를 받은 범위에서만 쓰세요.
'''
(OUT/'ATTRIBUTION.md').write_text(ATTR,encoding='utf-8'); (OUT/'docs/attribution.html').write_text(md_page(ATTR,'출처와 라이선스',1,'data/index.html'),encoding='utf-8')
# ---------------------------------------------------------------- data page
DS=[('걷기','Rajagopal 2016 예제 피험자 (subject11), 자유 속도 1.26 m/s, 85 kg','마커 · 지면반력 · 표면 EMG 10채널(오른쪽)','opensim-models 저장소 (Rajagopal 2016 논문 인용)','gait/index.html'),
    ('달리기','Rajagopal 2016 예제 피험자(걷기와 다른 사람), 트레드밀 약 3.8 m/s, 73 kg','마커 · 지면반력 · 표면 EMG 11채널(오른쪽)','opensim-models 저장소 (Rajagopal 2016 논문 인용)','run/index.html'),
    ('계단 오르기 I','Camargo 2021, AB25 (계단 내려가기 I과 같은 사람, 같은 시행의 오르기 구간), 단 높이 18 cm(7인치), 53 kg','마커(다리·골반) · 계단 반력판 · 표면 EMG 11채널(오른쪽, 외복사근 포함)','Mendeley Data, CC BY 4.0','stairsup/index.html'),
    ('계단 오르기 II','Lencioni 2019, Subject22 (계단 내려가기 II와 같은 사람·같은 계단; 바닥에서 두 단 계단에 올라서는 한 걸음), 단 높이 18 cm, 71 kg','마커 29개(머리·몸통·팔 포함) · 반력판 1개 · 표면 EMG 8채널(오른쪽)','figshare 컬렉션 10.6084/m9.figshare.c.4494755, CC BY 4.0 / CC0','stairsup2/index.html'),
    ('계단 내려가기 I','Camargo 2021, AB25, 단 높이 18 cm(7인치), 53 kg','마커(다리·골반) · 계단 반력판 · 표면 EMG 11채널(오른쪽, 외복사근 포함)','Mendeley Data, CC BY 4.0','stairs/index.html'),
    ('계단 내려가기 II','Lencioni 2019, Subject22, 단 높이 18 cm, 71 kg','마커 29개(머리·몸통·팔 포함) · 반력판 1개 · 표면 EMG 8채널(오른쪽)','figshare 컬렉션 10.6084/m9.figshare.c.4494755, CC BY 4.0 / CC0','stairs2/index.html'),
    ('의자에서 일어서기','Gait120(Boo 등 2025), S013 (남, 26세), 등받이 없는 49 cm 의자, 맨발, 스스로 정한 속도, 81 kg','마커 39개(머리·몸통·팔 포함) · 반력판 1개(두 발) · 표면 EMG 12채널(오른쪽)과 최대 수의 수축','figshare 10.6084/m9.figshare.27677016, CC BY 4.0','sts/index.html'),
    ('의자에 앉기','Gait120(Boo 등 2025), S013 (일어서기와 같은 사람·같은 49 cm 의자), 맨발, 스스로 정한 속도, 81 kg','마커 39개(머리·몸통·팔 포함) · 반력판 1개(두 발) · 표면 EMG 12채널(오른쪽)과 최대 수의 수축','figshare 10.6084/m9.figshare.27677016, CC BY 4.0','sit/index.html'),
    ('야구 투구 (오타니형)','OpenBiomechanics 2859_2, 익명 대학 투수(오른손, 185 cm, 94 kg), 직구 147 km/h. 오타니 선수의 측정값 아님','마커 45개(머리·몸통·팔 포함) 360 Hz · 반력판 3개 · 근전도 없음(팔은 DiGiovine 1992 문헌 평균)','openbiomechanics.org, CC BY-NC-SA 4.0 (비영리)','pitch/index.html'),
    ('야구 투구 (야마모토형)','OpenBiomechanics 2965_2, 익명 대학 투수(오른손, 185 cm, 87 kg), 직구 139 km/h. 야마모토 선수의 측정값 아님','마커 45개(머리·몸통·팔 포함) 360 Hz · 반력판 3개 · 근전도 없음(팔은 DiGiovine 1992 문헌 평균)','openbiomechanics.org, CC BY-NC-SA 4.0 (비영리)','pitch2/index.html'),
    ('바닥의 물건 들어올리기','MMH(Mohseni 등 2026), S04 (남, 25세, 173 cm, 65 kg), 바닥의 2 kg 물건을 가슴 높이까지. 허리 굽혀 들기와 쪼그려 앉아 들기, 각 1회','마커 39개(머리·몸통·팔 포함) 120 Hz · 반력판 2개 · 표면 EMG 12채널(양쪽 다리 6근육, 최대 수축 측정 없음)','doi 10.64898/2026.04.22.718747, CC BY 4.0','lift/index.html'),
    ('달리기, 햄스트링 부담 (부상 카드)','Fukuchi 2017, 달리기에 익숙한 28명(남 27, 22~51세), 트레드밀 2.5 · 3.5 · 4.5 m/s. 그룹 평균만 사용','저자들이 공개한 관절각 · 모멘트 · 일률 곡선과 발판의 힘 · 근전도 없음','figshare 10.6084/m9.figshare.4543435, CC BY 4.0','hamstring/index.html'),
    ('투구, 팔꿈치 안쪽 부담 (부상 카드)','OpenBiomechanics Project, 투수 100명의 직구 397개(대학 75, 독립 리그 12, 고교 7, 마이너 6). 그룹 값만 사용, 그림의 움직임은 투구 2859_2','자료 제공자가 계산한 팔꿈치 내반 모멘트 · 관절각 · 구속 · 근전도 없음','openbiomechanics.org, CC BY-NC-SA 4.0','elbow/index.html'),
    ('방향 바꾸기, 발목 접질림 (부상 카드)','Kristianslund 2011, 엘리트 여자 핸드볼 선수 한 명(22세)이 실험실에서 우연히 접질린 1회와 문제없던 2회. 그 밖의 사례는 Fong 2012의 표','논문 그림에서 읽은 관절각 · 모멘트 곡선(어림값) · 뷰어의 삐끗하는 움직임과 근전도는 다른 선수(Gehring 2013)','doi 10.1016/j.jbiomech.2011.07.014 (논문 인용)','ankle/index.html')]
dsrows=''.join(f'<tr><td><a href="../{u}">{html.escape(a)}</a></td><td>{html.escape(b)}</td><td>{html.escape(c)}</td><td>{inline(d)}</td></tr>' for a,b,c,d,u in DS)
DATA_BODY=f'''<h1>자료·출처</h1>
<p class="lead">아카이브에 들어 있는 동작 자료, 각 자료의 출처와 라이선스, 그리고 아직 구하지 못한 자료의 목록입니다. 원본 측정 파일은 여기 포함하지 않았고(가공 결과만), 모두 공개 예제 피험자의 자료입니다.</p>
<h2>동작 자료</h2>
<div class="tblwrap"><table class="doc"><tr><th>동작</th><th>피험자·조건</th><th>측정 항목</th><th>출처·라이선스</th></tr>{dsrows}</table></div>
<h2>문서</h2>
<div class="cards">
 <div class="card"><h3 style="font-size:16px">출처와 라이선스</h3><p style="font-size:14px;color:var(--text2)">BodyParts3D(CC BY-SA 2.1 JP), OpenSim·Rajagopal 2016, Bruno 2015 체간 모델, Camargo 2021, Lencioni 2019, Gait120 2025, three.js. 재배포 시 지켜야 할 조건.</p><a class="btn" href="../docs/attribution.html">보기</a></div>
 <div class="card"><h3 style="font-size:16px">자료 요청 목록</h3><p style="font-size:14px;color:var(--text2)">체간·상지 근전도 문헌, 새 동작 데이터셋, 스포츠 근전도 논문·서적의 DOI 목록과 쓰임새.</p><a class="btn" href="../docs/data_wantlist.html">목록 보기</a></div>
 <div class="card"><h3 style="font-size:16px">계단 보행 참고 문헌</h3><p style="font-size:14px;color:var(--text2)">계단 내려가기 카드를 만들 때 검토한 데이터셋·논문과 채택 여부.</p><a class="btn" href="../docs/stairs_refs.html">보기</a></div>
 <div class="card"><h3 style="font-size:16px">오프라인 파일</h3><p style="font-size:14px;color:var(--text2)">인터넷 없는 진료실·태블릿용 단일 파일 뷰어(각 약 17 MB).</p><a class="btn" href="../offline/gait_viewer_offline.html" download>걷기</a> <a class="btn" href="../offline/run_viewer_offline.html" download>달리기</a> <a class="btn" href="../offline/stairsup_viewer_offline.html" download>계단 오르기 I</a> <a class="btn" href="../offline/stairsup2_viewer_offline.html" download>계단 오르기 II</a> <a class="btn" href="../offline/stairs_viewer_offline.html" download>계단 내려가기 I</a> <a class="btn" href="../offline/stairs2_viewer_offline.html" download>계단 내려가기 II</a> <a class="btn" href="../offline/sts_viewer_offline.html" download>일어서기</a> <a class="btn" href="../offline/sit_viewer_offline.html" download>앉기</a> <a class="btn" href="../offline/lift_viewer_offline.html" download>들어올리기</a></div>
 <div class="card"><h3 style="font-size:16px">공유와 배포 안내</h3><p style="font-size:14px;color:var(--text2)">노션 삽입, QR, 오프라인 배포, 저장소에서 사이트가 만들어지는 방식, 지켜야 할 조건.</p><a class="btn" href="../docs/share_guide.html">안내 보기</a></div>
 <div class="card"><h3 style="font-size:16px">소스 코드</h3><p style="font-size:14px;color:var(--text2)">OpenSim 파이프라인, EMG 처리, 메시 정합, 카드·사이트 빌더. 사이트의 <code>src/</code>와 GitHub 저장소.</p><a class="btn" href="{REPO_URL}">GitHub</a></div>
</div>
<h2>환자 자료에 대하여</h2>
<p>이 사이트는 공개 데이터셋의 예제 피험자만 다룹니다. 환자 본인의 동작을 같은 파이프라인으로 만들더라도 그 파일은 공개 저장소·사이트에 올리지 말고, 동의를 받은 범위 안에서 오프라인 파일이나 비공개 폴더로만 쓰세요.</p>'''
(OUT/'data/index.html').write_text(page('자료·출처',DATA_BODY,1,'동작 자료의 출처·라이선스·요청 목록',active='data/index.html'),encoding='utf-8')
# ---------------------------------------------------------------- EMG archive page
emg_body,emg_css,n_rows,n_ch=site_emg.build(ROOT)
(OUT/'emg/index.html').write_text(page('EMG 아카이브',f'<h1>EMG 아카이브 <small>같은 근육, 여덟 동작</small></h1>'+emg_body,1,'걷기·달리기·계단 오르기·내려가기·일어서기·앉기에서 잰 표면 근전도를 근육별로 비교하고 CMC 추정과 겹쳐 봅니다',extra_css=emg_css,active='emg/index.html',narrow=False),encoding='utf-8')
print('emg page: rows',n_rows,'channels',n_ch)
# ---------------------------------------------------------------- landing
KM=[('heel','발뒤꿈치 닿기','3%'),('stand','한 다리로 서기','25%'),('push','발끝으로 땅 밀기','52%'),('lift','발 들어 앞으로 보내기','74%'),('brake','내려놓기 전 속도 줄이기','90%'),('trunk','몸통 세우기','50%')]
kml=''.join(f'<a class="chip" href="gait/viewer/index.html#simple-km{i}">{k} <span>{p}</span></a>' for i,k,p in KM)
RKM=json.loads(ROOT.joinpath('viewer_run/motion.json').read_text(encoding='utf-8'))['meta']['km']
SKM=json.loads(ROOT.joinpath('viewer_stairs/motion.json').read_text(encoding='utf-8'))['meta']['km']
S2KM=json.loads(ROOT.joinpath('viewer_stairs2/motion.json').read_text(encoding='utf-8'))['meta']['km']
s2kml=''.join(f'<a class="chip" href="stairs2/viewer/index.html#simple-km{k["id"]}{"-srcso" if k["id"]=="trunk" else ""}">{k["ko"]} <span>{k["pct"]}%</span></a>' for k in S2KM)
S2=json.loads(ROOT.joinpath('card_data_stairs2.json').read_text(encoding='utf-8')); _s2m=max(x for x in S2['moments_Nm_per_kg']['knee_extension_moment'] if x is not None); _s2l=[-x for x in S2['angles']['lumbar_extension'] if x is not None]; _s2g=S2['stairs']['left_grf_reconstruction']['selfcheck_right_single_support']['rms_pctBW'][1]
skml=''.join(f'<a class="chip" href="stairs/viewer/index.html#simple-km{k["id"]}">{k["ko"]} <span>{k["pct"]}%</span></a>' for k in SKM)
SUKM=json.loads(ROOT.joinpath('viewer_stairsup/motion.json').read_text(encoding='utf-8'))['meta']['km']
sukml=''.join(f'<a class="chip" href="stairsup/viewer/index.html#simple-km{k["id"]}">{k["ko"]} <span>{k["pct"]}%</span></a>' for k in SUKM)
SU=json.loads(ROOT.joinpath('card_data_stairsup.json').read_text(encoding='utf-8')); _sum=max(x for x in SU['moments_Nm_per_kg']['knee_extension_moment'] if x is not None); _sug=max(x for x in SU['grf_BW']['vertical'] if x is not None); _suh=-min(x for x in SU['moments_Nm_per_kg']['hip_flexion_moment'] if x is not None); _sua=-min(x for x in SU['moments_Nm_per_kg']['ankle_dorsiflexion_moment'] if x is not None)
SD1=json.loads(ROOT.joinpath('card_data_stairs.json').read_text(encoding='utf-8')); _sdm=max(x for x in SD1['moments_Nm_per_kg']['knee_extension_moment'] if x is not None)
SU2KM=json.loads(ROOT.joinpath('viewer_stairsup2/motion.json').read_text(encoding='utf-8'))['meta']['km']
su2kml=''.join(f'<a class="chip" href="stairsup2/viewer/index.html#simple-km{k["id"]}{"-srcso" if k["id"]=="trunk" else ""}">{k["ko"]} <span>{k["pct"]}%</span></a>' for k in SU2KM)
SU2=json.loads(ROOT.joinpath('card_data_stairsup2.json').read_text(encoding='utf-8')); _su2m=max(x for x in SU2['moments_Nm_per_kg']['knee_extension_moment'] if x is not None); _su2g=max(x for x in SU2['grf_BW']['vertical'] if x is not None); _su2h=-min(x for x in SU2['moments_Nm_per_kg']['hip_flexion_moment'] if x is not None); _su2a=-min(x for x in SU2['moments_Nm_per_kg']['ankle_dorsiflexion_moment'] if x is not None); _su2l=[-x for x in SU2['angles']['lumbar_extension'] if x is not None]; _su2s=SU2['stairs']['left_grf_reconstruction']['selfcheck_right_single_support']['rms_pctBW'][1]
STKM=json.loads(ROOT.joinpath('viewer_sts/motion.json').read_text(encoding='utf-8'))['meta']['km']
stkml=''.join(f'<a class="chip" href="sts/viewer/index.html#simple-km{k["id"]}{"-srcso" if k["id"] in ("trunk","lean") else ""}">{k["ko"]} <span>{k["pct"]}%</span></a>' for k in STKM)
ST5=json.loads(ROOT.joinpath('card_data_sts.json').read_text(encoding='utf-8')); _so=round(ST5['sts']['seat_off_pct']); _stk=max(x for x in ST5['moments_Nm_per_kg']['knee_extension_moment'][_so:] if x is not None); _sth=-min(x for x in ST5['moments_Nm_per_kg']['hip_flexion_moment'][_so:] if x is not None); _stf=max(x for x in ST5['grf_BW']['feet_vertical'] if x is not None); _stl=ST5['sts']['kinematics']['trunk_lean_max_deg']; _stm=ST5['emg']['mvc']
SIKM=json.loads(ROOT.joinpath('viewer_sit/motion.json').read_text(encoding='utf-8'))['meta']['km']
sikml=''.join(f'<a class="chip" href="sit/viewer/index.html#simple-km{k["id"]}{"-srcso" if k["group"]=="trunk" else ""}">{k["ko"]} <span>{k["pct"]}%</span></a>' for k in SIKM)
SI6=json.loads(ROOT.joinpath('card_data_sit.json').read_text(encoding='utf-8')); _sc=round(SI6['sit']['seat_contact_pct']); _sik=max(x for x in SI6['moments_Nm_per_kg']['knee_extension_moment'][:_sc+1] if x is not None); _sih=-min(x for x in SI6['moments_Nm_per_kg']['hip_flexion_moment'][:_sc+1] if x is not None); _sif=max(x for x in SI6['grf_BW']['feet_vertical'] if x is not None); _siK=SI6['sit']['kinematics']; _sim=SI6['emg']['mvc']
PI7=json.loads(ROOT.joinpath('card_data_pitch.json').read_text(encoding='utf-8')); _pip=PI7['poi']; pikml=''.join(f'<a class="chip" href="pitch/viewer/index.html#simple-km{k["id"]}">{k["ko"]} <span>{k["pct"]:.0f}%</span></a>' for k in json.loads(ROOT.joinpath('viewer_pitch/motion.json').read_text(encoding='utf-8'))['meta']['km'])
PI8=json.loads(ROOT.joinpath('card_data_pitch2.json').read_text(encoding='utf-8')); _piq=PI8['poi']; pi2kml=''.join(f'<a class="chip" href="pitch2/viewer/index.html#simple-km{k["id"]}">{k["ko"]} <span>{k["pct"]:.0f}%</span></a>' for k in json.loads(ROOT.joinpath('viewer_pitch2/motion.json').read_text(encoding='utf-8'))['meta']['km'])
EB=json.loads(ROOT.joinpath('elbow/elbow_100.json').read_text(encoding='utf-8'))['summary']
HM=json.loads(ROOT.joinpath('hamstring/speed_28.json').read_text(encoding='utf-8'))['late_swing']
LS,LQ=[json.loads(ROOT.joinpath(f'card_data_{k}.json').read_text(encoding='utf-8')) for k in ('stoop','squat')]; LV=json.loads(ROOT.joinpath('lift/survey_ten.json').read_text(encoding='utf-8'))['summary']['lumbar_Nm_per_kg']
lkm=lambda f,h: ''.join(f'<a class="chip" href="lift/viewer/index.html#{h}simple-km{k["id"]}">{k["ko"]} <span>{k["pct"]:.0f}%</span></a>' for k in json.loads(ROOT.joinpath('viewer_lift/'+f).read_text(encoding='utf-8'))['meta']['km'])
liftkml,liftkml2=lkm('motion.json',''),lkm('motion_squat.json','liftsquat-')
rkml=''.join(f'<a class="chip" href="run/viewer/index.html#simple-km{k["id"]}{"-srcso" if k["id"]=="trunk" else ""}">{k["ko"]} <span>{k["pct"]}%</span></a>' for k in RKM)
# recent updates from CHANGELOG.md (## date · title, then bullets)
ups=[]
for sec in re.split(r'^## ',chlog,flags=re.M)[1:]:
    head,_,rest=sec.partition('\n'); bullets=[l[2:].strip() for l in rest.splitlines() if l.startswith('- ')]
    d,_,t=head.partition(' · '); ups.append((d.strip(),t.strip(),bullets))
def plain(x):
    x=re.sub(r'\*\*(.+?)\*\*',r'\1',x); x=x.replace('`',''); x=re.sub(r'\[([^\]]+)\]\([^)]*\)',r'\1',x); return x
def clip(x,n=170):
    x=plain(x)
    if len(x)<=n: return x
    cut=x[:n]; k=max(cut.rfind(' '),cut.rfind(','),cut.rfind('·'))
    return (cut[:k] if k>n*0.6 else cut).rstrip(' ,·')+'…'
upd=''.join(f'<li><span class="d">{html.escape(d)}</span><span><b>{html.escape(t)}</b>{html.escape(clip(b[0]) if b else "")}</span></li>' for d,t,b in ups[:5])
LAND=f'''<h1>{SITE} <small>{SITE_KO}</small></h1>
<p class="lead">사람의 동작을 측정 데이터(마커·지면반력·<b>표면 근전도</b>)로 OpenSim 근골격 모델에 재현하고, 실제 해부 메시 위에 어느 근육이 언제 일하는지 색으로 보여 주는 교육용 아카이브입니다. 근전도는 측정값이고, 근육 색의 일부(CMC·정적 최적화)는 모델 추정입니다. 치료사가 환자에게 설명할 때 쓰도록 만들었고, 동작은 하나씩 늘려 갑니다.</p>
<div class="kpis"><div class="kpi"><div class="l">동작</div><div class="v">11</div><div class="s">걷기 · 달리기 · 계단 오르기·내려가기 I · II · 일어서기 · 앉기 · 투구 두 유형 · 들어올리기</div></div><div class="kpi"><div class="l">측정 EMG 채널</div><div class="v">{n_ch}</div><div class="s">오른쪽 다리 표면 근전도, 근육 {n_rows}종</div></div><div class="kpi"><div class="l">3D 근육 모델</div><div class="v">80 + 145</div><div class="s">OpenSim 다리 근육 + BodyParts3D 몸통·팔·발 메시</div></div><div class="kpi"><div class="l">공개 데이터셋</div><div class="v">6</div><div class="s">Rajagopal 2016 · Camargo 2021 · Lencioni 2019 · Gait120 2025 · OpenBiomechanics · MMH 2026</div></div></div>

<h2>동작</h2>
<div class="card">
 <h3>걷기 <span style="font-weight:400;color:var(--text2);font-size:15px">· 자유 속도 보행 1.26 m/s</span></h3>
 <div class="meta">Rajagopal 2016 전신 모델 · OpenSim 4.6 (Scale → IK → RRA → CMC → ID) · 같은 시행 표면 EMG 10채널로 근활성 검증(r 평균 0.43) · BodyParts3D 실제 근육·뼈 메시 · 허리·배 근육은 정적 최적화 추정</div>
 <div class="btns">
  <a class="btn primary" href="gait/viewer/index.html">3D 뷰어 열기 (분석 모드)</a>
  <a class="btn warm" href="gait/viewer/index.html#simple">환자 설명 모드로 열기</a>
  <a class="btn" href="gait/index.html">보행 카드 (수치·그래프·검증)</a>
 </div>
 <div style="font-size:14px;color:var(--text2)">핵심 순간으로 바로 가기 (환자 설명 모드, 그 순간에서 멈춤):</div>
 <div class="chips">{kml}</div>
</div>

<div class="card" style="margin-top:14px">
 <h3>달리기 <span style="font-weight:400;color:var(--text2);font-size:15px">· 트레드밀 약 3.8 m/s</span></h3>
 <div class="meta">Rajagopal 2016 전신 모델 · OpenSim 4.6 (Scale → IK → RRA ×3 → CMC → ID) · 같은 시행 표면 EMG 11채널과 대조(걷기보다 일치도 낮음) · 허리·배 근육은 Bruno 2015 근다발 이식 + 정적 최적화 추정 · BodyParts3D 메시 · 걷기와 다른 피험자</div>
 <div class="btns">
  <a class="btn primary" href="run/viewer/index.html">3D 뷰어 열기 (분석 모드)</a>
  <a class="btn warm" href="run/viewer/index.html#simple">환자 설명 모드로 열기</a>
  <a class="btn" href="run/index.html">달리기 카드 (수치·그래프·검증)</a>
 </div>
 <div style="font-size:14px;color:var(--text2)">핵심 순간으로 바로 가기:</div>
 <div class="chips">{rkml}</div>
 <div class="note">달리기는 한 주기 0.68 s, 입각기 35%, 두 번의 공중기(30%). 지면반력 최대 2.75 BW(충격 봉우리 없음). 대퇴직근·슬괵근·광근의 CMC 크기는 EMG와 맞지 않아 환자 설명에 쓰지 않습니다(카드의 EMG 절 참고).</div>
</div>

<div class="card" style="margin-top:14px">
 <h3>계단 오르기 I <span style="font-weight:400;color:var(--text2);font-size:15px">· 단 높이 18 cm · Camargo 2021 공개 데이터셋 · 내려가기 I와 같은 사람</span></h3>
 <div class="meta">Rajagopal 2016 전신 모델 · OpenSim 4.6 (IK → RRA ×3 → CMC → ID, Scale은 내려가기 I과 공유) · 같은 시행 표면 EMG 11채널과 대조(r 평균 {SU['emg']['summary']['r_mean']:.2f}) · 같은 계단을 오르는 구간이라 <b>같은 사람의 오르기·내려가기를 나란히 비교</b>할 수 있음 · 몸통 마커가 없어 몸통·팔 고정(상지 합성 토글은 측정이 아님) · 2단 반력은 재구성</div>
 <div class="btns">
  <a class="btn primary" href="stairsup/viewer/index.html">3D 뷰어 열기 (분석 모드)</a>
  <a class="btn warm" href="stairsup/viewer/index.html#simple">환자 설명 모드로 열기</a>
  <a class="btn" href="stairsup/index.html">계단 오르기 카드 (수치·그래프·검증)</a>
 </div>
 <div style="font-size:14px;color:var(--text2)">핵심 순간으로 바로 가기:</div>
 <div class="chips">{sukml}</div>
 <div class="note">한 주기 {SU['source']['cycle']['duration_s']:.2f} s에 두 단({SU['simulation']['cycle_rise_m']*100:.0f} cm)을 올라가며, 발 전체로 디디고(접지 때 무릎 {SU['angles']['knee_flexion'][0]:.0f}° 굽힘) 몸을 끌어올리는 구간에 무릎 신전 모멘트가 {_sum:.2f} N·m/kg(내려가기 {_sdm:.2f})로 최대, 고관절 신전 {_suh:.2f}·발목 저측굴곡 {_sua:.2f} N·m/kg. 수직 반력 최대 {_sug:.2f} BW. 다리 근육의 CMC 크기는 EMG와 맞지 않는 곳이 있어 환자 설명에는 EMG 모드를 쓰고, 체간 수치는 참고용입니다.</div>
</div>

<div class="card" style="margin-top:14px">
 <h3>계단 오르기 II <span style="font-weight:400;color:var(--text2);font-size:15px">· 단 높이 18 cm · Lencioni 2019 공개 데이터셋 · 몸통·팔 측정 · 내려가기 II와 같은 사람</span></h3>
 <div class="meta">Rajagopal 2016 전신 모델 · OpenSim 4.6 (IK → RRA ×3 → CMC → ID, Scale은 내려가기 II와 공유) · 머리·몸통·팔 마커 29개로 <b>전신 움직임 측정</b>(요추·어깨·팔꿈치 자유) · 같은 시행 표면 EMG 8채널과 대조(r 평균 {SU2['emg']['summary']['r_mean']:.2f}) · 바닥에 선 자세에서 두 단 계단에 <b>올라서는 한 걸음</b>(정상 상태 보행이 아님) · 반력판이 첫 단 아래 하나라 왼발 반력은 질량중심 가속도로 재구성(자체 검사 오차 체중의 {_su2s}%) · 같은 사람의 <b>오르기·내려가기를 나란히 비교</b>할 수 있음</div>
 <div class="btns">
  <a class="btn primary" href="stairsup2/viewer/index.html">3D 뷰어 열기 (분석 모드)</a>
  <a class="btn warm" href="stairsup2/viewer/index.html#simple">환자 설명 모드로 열기</a>
  <a class="btn" href="stairsup2/index.html">계단 오르기 II 카드 (수치·그래프·검증)</a>
 </div>
 <div style="font-size:14px;color:var(--text2)">핵심 순간으로 바로 가기:</div>
 <div class="chips">{su2kml}</div>
 <div class="note">한 주기 {SU2['source']['cycle']['duration_s']:.2f} s에 몸이 바닥 높이에서 두 단({SU2['simulation']['cycle_rise_m']*100:.0f} cm) 위로 올라가며(오른발은 1단 → 윗단), 발 전체로 디디고(접지 때 무릎 {SU2['angles']['knee_flexion'][0]:.0f}° 굽힘) 몸을 끌어올리는 구간에 무릎 신전 모멘트가 {_su2m:.2f} N·m/kg(같은 사람의 내려가기 {_s2m:.2f})로 최대, 고관절 신전 {_su2h:.2f}·발목 저측굴곡 {_su2a:.2f} N·m/kg, 수직 반력 최대 {_su2g:.2f} BW. 몸통은 골반 기준 {min(_su2l):.0f}~{max(_su2l):.0f}° 앞으로 굽힌 채입니다(측정값). 다리 근육의 CMC 크기는 EMG와 맞지 않는 곳이 있어 환자 설명에는 EMG 모드를 쓰고, 허리·배 근육 색은 모델 추정(체간 EMG 없음)입니다.</div>
</div>

<div class="card" style="margin-top:14px">
 <h3>계단 내려가기 I <span style="font-weight:400;color:var(--text2);font-size:15px">· 단 높이 18 cm · Camargo 2021 공개 데이터셋</span></h3>
 <div class="meta">Rajagopal 2016 전신 모델 · OpenSim 4.6 (Scale → IK → RRA ×3 → CMC → ID) · 같은 시행 표면 EMG 11채널과 대조(일치도 낮음) · 계단을 실측 치수로 그린 뷰어 · 몸통 마커가 없어 몸통·팔 고정(상지 합성 토글은 측정이 아님) · 2·4단 반력은 재구성 · 걷기·달리기와 다른 피험자</div>
 <div class="btns">
  <a class="btn primary" href="stairs/viewer/index.html">3D 뷰어 열기 (분석 모드)</a>
  <a class="btn warm" href="stairs/viewer/index.html#simple">환자 설명 모드로 열기</a>
  <a class="btn" href="stairs/index.html">계단 카드 (수치·그래프·검증)</a>
 </div>
 <div style="font-size:14px;color:var(--text2)">핵심 순간으로 바로 가기:</div>
 <div class="chips">{skml}</div>
 <div class="note">한 주기 1.11 s에 두 단(36 cm)을 내려가며, 발끝부터 닿고(접지 때 발목 저측굴곡 29°) 무릎 신전 모멘트가 천천히 내리는 구간에 2.15 N·m/kg(걷기의 약 3배)로 최대입니다. 대퇴직근·광근·종아리·중둔근의 CMC 크기는 EMG와 맞지 않아 환자 설명에 쓰지 않고(EMG 모드 사용), 체간 수치는 참고용입니다.</div>
</div>

<div class="card" style="margin-top:14px">
 <h3>계단 내려가기 II <span style="font-weight:400;color:var(--text2);font-size:15px">· 단 높이 18 cm · Lencioni 2019 공개 데이터셋 · 몸통·팔 측정</span></h3>
 <div class="meta">Rajagopal 2016 전신 모델 · OpenSim 4.6 (Scale → IK → RRA ×3 → CMC → ID) · 머리·몸통·팔 마커 29개로 <b>전신 움직임 측정</b>(요추·어깨·팔꿈치 자유) · 같은 시행 표면 EMG 8채널과 대조 · 반력판이 첫 단 아래 하나라 왼발 반력은 질량중심 가속도로 재구성(자체 검사 오차 체중의 {_s2g}%) · 두 단 계단 · 다른 카드들과 다른 피험자</div>
 <div class="btns">
  <a class="btn primary" href="stairs2/viewer/index.html">3D 뷰어 열기 (분석 모드)</a>
  <a class="btn warm" href="stairs2/viewer/index.html#simple">환자 설명 모드로 열기</a>
  <a class="btn" href="stairs2/index.html">계단 II 카드 (수치·그래프·검증)</a>
 </div>
 <div style="font-size:14px;color:var(--text2)">핵심 순간으로 바로 가기:</div>
 <div class="chips">{s2kml}</div>
 <div class="note">한 주기 {S2['source']['cycle']['duration_s']} s에 한 단(18 cm)을 내려가며, 몸통은 골반 기준 {min(_s2l):.0f}~{max(_s2l):.0f}° 앞으로 굽힌 채 팔을 작게 흔듭니다(측정값). 무릎 신전 모멘트 최대 {_s2m:.2f} N·m/kg. 다리 근육의 CMC 크기는 EMG와 일치도가 낮아(r 평균 {S2['emg']['summary']['r_mean']:.2f}) 환자 설명에는 EMG 모드를 쓰고, 허리·배 근육 색은 모델 추정(체간 EMG 없음)입니다.</div>
</div>

<div class="card" style="margin-top:14px">
 <h3>의자에서 일어서기 <span style="font-weight:400;color:var(--text2);font-size:15px">· 의자 높이 49 cm · Gait120 공개 데이터셋 · 몸통·팔 측정</span></h3>
 <div class="meta">Rajagopal 2016 전신 모델 · OpenSim 4.6 (Scale → IK → RRA ×3 → CMC → ID) · 마커 39개로 <b>전신 움직임 측정</b> · 같은 시행 표면 EMG 12채널과 대조(r 평균 {ST5['emg']['summary']['r_mean']:.2f}), <b>최대 수의 수축 대비 %MVC</b>도 표시 · 의자가 받치는 힘은 측정이 없어 역동역학으로 재구성, 두 발이 반력판 하나 위라 좌우 분배는 가정 · 다른 카드들과 다른 피험자</div>
 <div class="btns">
  <a class="btn primary" href="sts/viewer/index.html">3D 뷰어 열기 (분석 모드)</a>
  <a class="btn warm" href="sts/viewer/index.html#simple">환자 설명 모드로 열기</a>
  <a class="btn" href="sts/index.html">일어서기 카드 (수치·그래프·검증)</a>
 </div>
 <div style="font-size:14px;color:var(--text2)">핵심 순간으로 바로 가기:</div>
 <div class="chips">{stkml}</div>
 <div class="note">{ST5['source']['cycle']['duration_s']:.2f} s 동안 몸통을 {_stl:.0f}°까지 숙였다가 {_so}%에 엉덩이가 의자에서 떨어지고, 두 발이 체중의 최대 {_stf:.2f}배를 받습니다. 엉덩이가 떨어진 뒤 한 다리 무릎 신전 모멘트 최대 {_stk:.2f}, 고관절 신전 {_sth:.2f} N·m/kg. 측정 EMG는 내측광근 {_stm['VM']['peak_mvc_pct']:.0f}%MVC, 외측광근 {_stm['VL']['peak_mvc_pct']:.0f}%MVC로 허벅지 앞 근육이 가장 컸습니다. 걷기와 달리 한 번 하는 동작이라 시작이 0%, 다 선 때가 100%입니다. 앉아 있는 동안의 대퇴직근과 대퇴이두근의 CMC 크기는 EMG와 맞지 않아 환자 설명에는 EMG 모드를 쓰는 편이 낫습니다.</div>
</div>

<div class="card" style="margin-top:14px">
 <h3>의자에 앉기 <span style="font-weight:400;color:var(--text2);font-size:15px">· 의자 높이 49 cm · 일어서기와 같은 사람 · 몸통·팔 측정</span></h3>
 <div class="meta">Rajagopal 2016 전신 모델 · OpenSim 4.6 (IK → RRA ×3 → CMC → ID, Scale은 일어서기 카드 것을 그대로) · 마커 39개로 <b>전신 움직임 측정</b> · 같은 시행 표면 EMG 12채널과 대조(r 평균 {SI6['emg']['summary']['r_mean']:.2f}), <b>최대 수의 수축 대비 %MVC</b>도 표시 · 의자가 받치는 힘은 역동역학으로 재구성, 좌우 발 분배는 가정</div>
 <div class="btns">
  <a class="btn primary" href="sit/viewer/index.html">3D 뷰어 열기 (분석 모드)</a>
  <a class="btn warm" href="sit/viewer/index.html#simple">환자 설명 모드로 열기</a>
  <a class="btn" href="sit/index.html">앉기 카드 (수치·그래프·검증)</a>
 </div>
 <div style="font-size:14px;color:var(--text2)">핵심 순간으로 바로 가기:</div>
 <div class="chips">{sikml}</div>
 <div class="note">{SI6['source']['cycle']['duration_s']:.2f} s 동안 몸통을 {_siK['trunk_lean_max_deg']:.0f}°까지 숙이며 내려가 {_sc}%에 엉덩이가 의자에 닿습니다. 내려가는 속도는 최대 {-_siK['pelvis_vy_min_m_s']:.2f} m/s이고 두 발은 체중의 최대 {_sif:.2f}배를 받습니다. 의자에 닿기 전 한 다리 무릎 신전 모멘트 최대 {_sik:.2f}, 고관절 신전 {_sih:.2f} N·m/kg. 측정 EMG는 내측광근 {_sim['VM']['peak_mvc_pct']:.0f}%MVC, 외측광근 {_sim['VL']['peak_mvc_pct']:.0f}%MVC로, 허벅지 앞 근육이 늘어나면서 몸을 천천히 내려 줍니다. 서 있는 때가 0%, 앉은 때가 100%입니다. 대퇴직근과 대퇴이두근의 CMC 크기는 EMG와 맞지 않아 환자 설명에는 EMG 모드를 쓰는 편이 낫습니다.</div>
</div>

<div class="card" style="margin-top:14px">
 <h3>야구 투구 · 오타니형 <span style="font-weight:400;color:var(--text2);font-size:15px">· 오른손 직구 {_pip['pitch_speed_mph']*1.609344:.0f} km/h · 익명 대학 투수 · 오타니 선수의 측정값 아님</span></h3>
 <div class="meta">팔 각도가 오타니 쇼헤이의 공개 수치(약 33~35°)와 비슷한 투수를 OpenBiomechanics 공개 자료에서 골랐습니다 · 마커 45개, 반력판 3개 · 다리·몸통 근육은 <b>정적 최적화 추정</b>(크기는 믿지 말고 순서만) · 던지는 팔 근육은 <b>다른 투수들의 문헌 평균</b>(DiGiovine 1992) · 이 투수의 근전도 측정은 없음</div>
 <div class="btns">
  <a class="btn primary" href="pitch/viewer/index.html">3D 뷰어 열기 (분석 모드)</a>
  <a class="btn warm" href="pitch/viewer/index.html#simple">쉬운 설명 모드로 열기</a>
  <a class="btn" href="pitch/index.html">투구 카드 (수치·그래프·비교)</a>
 </div>
 <div style="font-size:14px;color:var(--text2)">핵심 순간으로 바로 가기:</div>
 <div class="chips">{pikml}</div>
 <div class="note">앞발은 {PI7['events_pct']['foot_contact']:.0f}%에 닿고 공은 {PI7['events_pct']['release']:.0f}%에 손을 떠납니다. 어깨는 바깥으로 최대 {_pip['max_shoulder_external_rotation']:.0f}° 젖혀지고, 그 직전에 팔꿈치 안쪽을 버티는 힘(내반 모멘트)이 {_pip['elbow_varus_moment']:.0f} N·m로 가장 큽니다. 앞발은 체중의 {max(x for x in PI7['grf_BW']['lead_v'] if x is not None):.2f}배를 받습니다. <b>이 동작의 자료는 CC BY-NC-SA 4.0(비영리)</b>이라 다른 동작과 조건이 다릅니다.</div>
</div>

<div class="card" style="margin-top:14px">
 <h3>야구 투구 · 야마모토형 <span style="font-weight:400;color:var(--text2);font-size:15px">· 오른손 직구 {_piq['pitch_speed_mph']*1.609344:.0f} km/h · 익명 대학 투수 · 야마모토 선수의 측정값 아님</span></h3>
 <div class="meta">몸을 앞으로 빠르게 보내고 상체를 덜 숙이며, 팔 각도(41°)가 야마모토 요시노부의 공개 수치(약 41~47°)와 비슷한 투수를 OpenBiomechanics 공개 자료에서 골랐습니다 · 카드에서 <b>오타니형 투수와 나란히 비교</b> · 다리·몸통 근육은 <b>정적 최적화 추정</b>(크기는 믿지 말고 순서만) · 던지는 팔 근육은 <b>다른 투수들의 문헌 평균</b>(DiGiovine 1992) · 이 투수의 근전도 측정은 없음</div>
 <div class="btns">
  <a class="btn primary" href="pitch2/viewer/index.html">3D 뷰어 열기 (분석 모드)</a>
  <a class="btn warm" href="pitch2/viewer/index.html#simple">쉬운 설명 모드로 열기</a>
  <a class="btn" href="pitch2/index.html">투구 카드 (수치·그래프·비교)</a>
 </div>
 <div style="font-size:14px;color:var(--text2)">핵심 순간으로 바로 가기:</div>
 <div class="chips">{pi2kml}</div>
 <div class="note">앞발은 {PI8['events_pct']['foot_contact']:.0f}%에 닿고 공은 {PI8['events_pct']['release']:.0f}%에 손을 떠납니다. 어깨는 바깥으로 최대 {_piq['max_shoulder_external_rotation']:.0f}° 젖혀지고, 그 직전에 팔꿈치 안쪽을 버티는 힘(내반 모멘트)이 {_piq['elbow_varus_moment']:.0f} N·m로 가장 큽니다. 앞발은 체중의 {max(x for x in PI8['grf_BW']['lead_v'] if x is not None):.2f}배를 받습니다. <b>이 동작의 자료는 CC BY-NC-SA 4.0(비영리)</b>이라 다른 동작과 조건이 다릅니다.</div>
</div>

<div class="card" style="margin-top:14px">
 <h3>바닥의 물건 들어올리기 <span style="font-weight:400;color:var(--text2);font-size:15px">· 허리 굽혀 들기와 쪼그려 앉아 들기 비교 · 2 kg</span></h3>
 <div class="meta">MMH 공개 데이터셋(2026)의 같은 사람이 같은 물건을 두 방법으로 든 기록 · 마커 39개, 반력판 2개, <b>양쪽 다리 표면 EMG 12채널</b> · 한 뷰어 안에서 단추로 두 방법을 바꿔 봄(약 24 MB) · 근육 색은 <b>정적 최적화 추정</b> · 같은 자료의 10명으로 방향이 같은지 확인</div>
 <div class="btns">
  <a class="btn primary" href="lift/viewer/index.html">3D 뷰어 열기 (분석 모드)</a>
  <a class="btn warm" href="lift/viewer/index.html#simple">환자 설명 모드로 열기</a>
  <a class="btn" href="lift/index.html">들어올리기 카드 (나란히 비교)</a>
 </div>
 <div style="font-size:14px;color:var(--text2)">허리 굽혀 들기의 핵심 순간:</div>
 <div class="chips">{liftkml}</div>
 <div style="font-size:14px;color:var(--text2);margin-top:8px">쪼그려 앉아 들기의 핵심 순간:</div>
 <div class="chips">{liftkml2}</div>
 <div class="note">허리를 펴는 모멘트의 최대는 굽혀 들 때 {LS['peaks']['lumbar']['peak']:.0f}, 앉아 들 때 {LQ['peaks']['lumbar']['peak']:.0f} N·m입니다. 앉아 들면 그 대신 무릎 앞쪽이 두 다리 합쳐 {LQ['peaks']['knee_both']['peak']:.0f} N·m를 맡습니다. 10명 중 {LV['n_stoop_larger']}명에서 굽혀 들 때 허리 부담이 더 컸지만 평균 차이는 {abs(LV['squat_mean']/LV['stoop_mean']-1)*100:.0f}%로 작습니다. 어느 자세가 옳은지 가리는 카드가 아닙니다.</div>
</div>

<h2>위험이 커지는 순간 <span style="font-weight:400;color:var(--text2);font-size:14px">· 부상 카드</span></h2>
<div class="card">
 <h3>달리기, 햄스트링 부담이 커지는 순간 <span style="font-weight:400;color:var(--text2);font-size:15px">· 같은 28명의 시속 9 km와 16 km 비교</span></h3>
 <div class="meta">다치는 장면을 재현한 것이 아니라, 햄스트링이 <b>길어진 채로 버티는 구간</b>이 어디이고 속도에 따라 얼마나 커지는지 봅니다 · Fukuchi 2017 공개 자료의 28명 평균 · 전력 질주는 다른 연구의 값 · 반대 의견과 예방 운동의 엇갈린 근거를 함께 정리</div>
 <div class="btns">
  <a class="btn primary" href="hamstring/index.html">햄스트링 카드 열기</a>
  <a class="btn" href="run/viewer/index.html#simple-kmbrake">3D로 보기 (달리기, 착지 준비)</a>
 </div>
 <div class="note">발이 닿기 직전 무릎에서 받아내는 에너지는 시속 9 km에서 {HM['knee_absorbed_work_J_kg']['mean'][0]:.2f}, 16 km에서 {HM['knee_absorbed_work_J_kg']['mean'][2]:.2f} J/kg로 {HM['knee_absorbed_work_J_kg']['mean'][2]/HM['knee_absorbed_work_J_kg']['mean'][0]:.1f}배입니다. 28명 모두 커졌습니다. 근육의 최대 길이는 선 자세보다 {(HM['bf_length_max']['mean'][0]-1)*100:.1f}%에서 {(HM['bf_length_max']['mean'][2]-1)*100:.1f}%로 조금만 늘었습니다. 부상을 예측하는 숫자는 아닙니다.</div>
</div>

<div class="card">
 <h3>투구, 팔꿈치 안쪽 부담이 커지는 순간 <span style="font-weight:400;color:var(--text2);font-size:15px">· 투수 100명의 직구</span></h3>
 <div class="meta">팔꿈치 안쪽이 벌어지려는 힘이 <b>언제, 얼마나</b> 커지는지 던지는 몸과 팔꿈치 확대 3D로 봅니다 · OpenBiomechanics Project 투수 100명 평균(CC BY-NC-SA 4.0) · 인대의 한계와 근육의 몫, 구속과 폼의 관계, 프로 투수 305명 추적 연구와 반대 의견을 함께 정리</div>
 <div class="btns">
  <a class="btn primary" href="elbow/index.html">팔꿈치 카드 열기</a>
  <a class="btn" href="pitch/viewer/index.html#simple-kmmer">3D로 보기 (팔 최대로 젖히기)</a>
 </div>
 <div class="note">부담은 공을 놓을 때가 아니라 팔이 가장 뒤로 젖혀지기 {-EB['t_peak_mer']['mean']:.0f} ms 전에 최대가 됩니다. 평균 {EB['peak']['mean']:.0f} N·m이고, 100명 모두 젖힘이 끝나기 전에 최대였습니다. 공을 놓는 순간에는 {EB['at_br']['mean']:.0f} N·m로 거의 사라집니다. 부상을 예측하는 숫자는 아닙니다.</div>
</div>

<div class="card">
 <h3>발목을 삐끗하는 0.2초 <span style="font-weight:400;color:var(--text2);font-size:15px">· 접질린 한 번과 문제없던 두 번</span></h3>
 <div class="meta">방향을 바꾸다 발목이 안쪽으로 꺾일 때 <b>어디서부터 갈라지는지</b> 두 발을 나란히 놓은 3D로 봅니다 · 실험실에서 우연히 접질린 한 사람의 기록(Kristianslund 2011)과 실제 부상 아홉 사례 · 근육 반응 시간, 발끝 방향에 대한 오해, 균형 훈련과 보조기의 근거를 함께 정리</div>
 <div class="btns">
  <a class="btn primary" href="ankle/index.html">발목 카드 열기</a>
  <a class="btn" href="ankle/viewer/index.html">온몸 3D로 보기</a>
 </div>
 <div class="note">발이 닿고 0.05초 안에 안쪽 꺾임이 16°로, 문제없던 두 번(5°와 6°)과 이미 갈라졌습니다. 꺾는 힘은 138 ms에 79 N·m로 가장 컸습니다. 한 사람의 한 번이라 부상을 예측하는 숫자는 아닙니다.</div>
</div>

<h2>EMG 아카이브</h2>
<div class="card">
 <h3 style="font-size:18px">같은 근육, 여덟 동작 <span style="font-weight:400;color:var(--text2);font-size:14px">· 측정 EMG {n_ch}채널 · 근육 {n_rows}종</span></h3>
 <p style="font-size:14px;color:var(--text2);margin:6px 0 10px">가자미근·비복근·전경골근·광근·대퇴직근·슬괵근·둔근 등을 걷기·달리기·계단 오르기 I·II·내려가기 I·II·일어서기·앉기에서 나란히 놓고, 같은 시행의 CMC 추정과 겹쳐 타이밍이 맞는지(상관 r·지연·on/off 일치) 봅니다. 각 칸에서 그 근육만 남긴 뷰어 장면으로 바로 갑니다. 크기는 시행별 최대값 기준이라 동작 간 크기 비교는 하지 않습니다.</p>
 <a class="btn primary" href="emg/index.html">EMG 아카이브 열기</a>
</div>

<h2>사용법</h2>
<div class="cards2">
 <div class="card"><h3 style="font-size:16px">근육 고르기·벗기기 (모든 뷰어)</h3><p style="font-size:14px;color:var(--text2)">뷰어 아래쪽 <b>근육 고르기·벗기기</b> 버튼으로 겉층 근육을 벗겨 깊은 근육(가자미근·후경골근·소둔근·다열근 등)을 드러내거나, 고른 근육만 남기거나 숨깁니다(3D 화면에서 근육을 클릭해도 골라짐). 벗긴 근육을 반투명으로 남길 수도 있습니다. 층 구분은 교과서식 대략적 분류이며 절개 단면이 아닙니다.</p><div class="chips"><a class="chip" href="gait/viewer/index.html#L1-vback-p50">걷기 뒷면, 겉층 벗김</a><a class="chip" href="gait/viewer/index.html#iso.soleus_r.soleus_l.tibpost_r.tibpost_l-ghost-vback-p50">가자미근·후경골근만</a><a class="chip" href="stairs2/viewer/index.html#iso.soleus_r.soleus_l.gasmed_r.gasmed_l-ghost-vside-p10-pause">계단 II 종아리, 10%</a></div></div>
 <div class="card"><h3 style="font-size:16px">장면 코드 (주소 끝의 #)</h3><p style="font-size:14px;color:var(--text2)">뷰어의 <b>링크 복사</b>가 지금 보는 순간·근육군·시점·보기 설정을 주소로 만듭니다. <code>simple</code> 환자 설명 모드 · <code>p25</code> 주기 25% · <code>km…</code> 핵심 순간 · <code>g…</code> 근육군 · <code>v</code>+시점 · <code>s25</code> 0.25배속 · <code>srcemg</code>/<code>srcso</code> 활성도 소스 · <code>L1</code>/<code>L2</code> 벗기기 · <code>ghost</code> 반투명 · <code>iso.</code>/<code>hide.</code> 근육 선택. 붙임표(-)로 이어 씁니다. 예: <code>#simple-kmstand-vfront-s25</code></p><p style="font-size:13px;color:var(--text2)">허리·배 근육 색은 <code>srcso</code>(모델 추정)일 때만 보입니다. 노션 <code>/embed</code>나 QR 코드에 장면 코드가 붙은 주소를 넣으면 그 순간에서 바로 열립니다.</p></div>
 <div class="card"><h3 style="font-size:16px">휴대폰에서 보기</h3><p style="font-size:14px;color:var(--text2)">폰에서는 뷰어 패널이 접혀서 시작합니다. 위쪽 <b>자세히</b>·<b>더 보기</b>로 설명을 펼치고, 아래 <b>설정</b>에서 시점·근육군·활성도 소스·표시 항목을 바꿉니다. 한 손가락으로 돌리고 두 손가락으로 키우거나 옮기며, 근육을 <b>짧게 누르면 이름</b>, <b>길게 누르면 선택</b>됩니다. 뷰어 하나가 약 17 MB라 와이파이를 권합니다(첫 화면은 9.5 MB를 먼저 받고 몸통·팔 근육은 뒤에 붙습니다).</p><div class="chips"><a class="chip" href="gait/viewer/index.html#simple-kmstand">걷기 환자 모드</a><a class="chip" href="stairsup2/viewer/index.html#simple-kmpullup">계단 오르기 II 환자 모드</a></div></div>
</div>

<h2>최근 업데이트</h2>
<ul class="upd">{upd}</ul>
<p><a href="changelog/index.html">전체 기록 보기</a></p>

<h2>자료</h2>
<div class="cards">
 <div class="card"><h3 style="font-size:16px">만드는 법</h3><p style="font-size:14px;color:var(--text2)">측정 데이터 → OpenSim(Scale·IK·RRA·CMC·ID) → 체간 정적 최적화 → EMG 처리·비교 → BodyParts3D 메시 정합 → 뷰어·카드. 스크립트는 <code>src/</code>.</p><a class="btn" href="methods/index.html">과정 보기</a></div>
 <div class="card"><h3 style="font-size:16px">자료·출처</h3><p style="font-size:14px;color:var(--text2)">동작별 데이터셋과 라이선스, 자료 요청 목록, 참고 문헌, 오프라인 파일.</p><a class="btn" href="data/index.html">보기</a></div>
 <div class="card"><h3 style="font-size:16px">오프라인 파일</h3><p style="font-size:14px;color:var(--text2)">인터넷 없는 진료실·태블릿용. 파일 하나(각 약 17 MB)를 내려받아 두 번 클릭하면 같은 뷰어가 열립니다.</p><a class="btn" href="offline/gait_viewer_offline.html" download>걷기</a> <a class="btn" href="offline/run_viewer_offline.html" download>달리기</a> <a class="btn" href="offline/stairsup_viewer_offline.html" download>계단 오르기 I</a> <a class="btn" href="offline/stairsup2_viewer_offline.html" download>계단 오르기 II</a> <a class="btn" href="offline/stairs_viewer_offline.html" download>계단 내려가기 I</a> <a class="btn" href="offline/stairs2_viewer_offline.html" download>계단 내려가기 II</a> <a class="btn" href="offline/sts_viewer_offline.html" download>일어서기</a> <a class="btn" href="offline/sit_viewer_offline.html" download>앉기</a> <a class="btn" href="offline/lift_viewer_offline.html" download>들어올리기</a></div>
</div>'''
(OUT/'index.html').write_text(page(SITE_KO,LAND,0,'측정 근전도와 OpenSim 근골격 시뮬레이션, 실제 해부 메시로 걷기·달리기·계단 오르내리기를 3D로 보여주는 교육용 아카이브',active='index.html',narrow=False).replace(f'<title>{SITE_KO} · {SITE}</title>',f'<title>{SITE} · {SITE_KO}</title>'),encoding='utf-8')
(OUT/'404.html').write_text(page('페이지를 찾을 수 없음',f'<h1>페이지를 찾을 수 없습니다</h1><p class="lead">주소가 바뀌었거나 아직 없는 페이지입니다. <a href="{BASE_URL}">첫 화면</a>으로 돌아가거나 위 메뉴를 쓰세요.</p>',0,active=None),encoding='utf-8')
(OUT/'.nojekyll').write_text('',encoding='utf-8'); (OUT/'robots.txt').write_text('User-agent: *\nAllow: /\n',encoding='utf-8')
# ---------------------------------------------------------------- share guide / site README
README=f'''# {SITE} · 공유와 배포 안내

이 폴더(사이트)는 그대로 어떤 정적 웹 호스팅에든 올릴 수 있습니다. 서버 프로그램이 필요 없습니다. 공개 주소: {BASE_URL}

```
index.html                 첫 화면(동작 목록·EMG 아카이브·사용법·업데이트)
gait/ run/ stairsup/ stairsup2/ stairs/ stairs2/ sts/ sit/ pitch/ pitch2/ lift/   동작별 카드(index.html)와 3D 뷰어(viewer/, 각 약 17 MB)
emg/index.html             EMG 아카이브: 같은 근육을 여덟 동작에서 비교, CMC 추정과 겹침
methods/index.html         만드는 법(파이프라인·EMG 처리·비교 지표·한계)
data/index.html            자료·출처·라이선스·요청 목록
changelog/index.html       업데이트 기록
offline/*_viewer_offline.html  인터넷 없이 열리는 단일 파일 뷰어(각 17 MB)
docs/                      파이프라인 상세, 자료 요청 목록, 참고 문헌, 출처, 이 안내
src/                       파이프라인·카드·사이트 스크립트와 카드 데이터 json
ATTRIBUTION.md             출처와 라이선스 조건
```

## 사이트가 만들어지는 방식
GitHub 저장소 {REPO_URL} 의 `main` 브랜치에 push하면 GitHub Actions가 `mesh/build_offline.py`와 `mesh/build_site.py`를 실행해 이 사이트를 만들고 GitHub Pages에 올립니다(워크플로 `.github/workflows/pages.yml`). 수정 순서: 로컬(또는 작업 세션)에서 데이터·카드·뷰어를 다시 만들고 → `CHANGELOG.md`에 한 줄 적고 → 커밋·push. 2–3분 뒤 반영됩니다.

## 공유 방법 비교
| 방법 | 장점 | 한계 | 이런 때 |
|---|---|---|---|
| **A. 공개 사이트 주소** ({BASE_URL}) | 무료, 주소가 안정적, 노션 `/embed`·QR·홈페이지 삽입 가능, 장면 코드 주소 그대로 전달 | 인터넷 필요. 첫 로딩 17 MB | 환자·동료에게 널리 공유, 노션 아카이브와 연결, 장기 운영 |
| **B. Claude 아티팩트 공유** (게시된 카드·뷰어의 Share 메뉴) | 가장 빠름 | 주소가 claude.ai 아래라 임베드가 어려움. 사이트보다 늦게 갱신될 수 있음 | 동료 몇 명에게 바로 보여 줄 때 |
| **C. 오프라인 파일 배포** (`offline/*_viewer_offline.html`) | 인터넷·계정 불필요. USB·메신저로 전달 | 카드(수치 페이지)는 포함되지 않음(뷰어만). 각 17 MB | 전파가 약한 진료실, 태블릿, 강의장 |

## 노션에 넣기
노션 페이지에서 `/embed` → 사이트 주소(예: `{BASE_URL}gait/viewer/index.html#simple-kmstand`)를 붙여 넣으면 페이지 안에서 바로 돌아갑니다. 동작별로 블록 하나씩 두면 아카이브 목차가 됩니다.

## 환자에게 주는 방법
- 주소를 QR 코드로 만들어 진료실 벽·안내문에 붙이면 환자가 집에서 휴대폰으로 같은 장면을 봅니다. 장면 코드가 붙은 주소(`#simple-kmstand`)로 만들면 그 순간에서 바로 시작합니다.
- 뷰어의 **환자 설명 모드**는 글씨가 크고 0.25배속이라 휴대폰에서도 읽힙니다. 폰에서는 설명 패널과 조작막대가 접혀서 시작하고(`더 보기`·`설정`), 모델이 그 사이 빈 공간에 맞춰집니다. 한 손가락 회전, 두 손가락 확대·이동, 짧게 누르면 근육 이름, 길게 누르면 선택.

## 로컬(내 컴퓨터)에서 여는 법
- `offline/*_viewer_offline.html`은 두 번 클릭으로 열립니다.
- `gait/viewer/index.html` 등은 데이터 파일을 fetch로 읽기 때문에 파일 탐색기에서 바로 열면 빈 화면입니다. 이 폴더에서 `python -m http.server 8000`을 실행하고 `http://localhost:8000/`으로 여세요(배포한 사이트에서는 문제없습니다).

## 지켜야 할 것
- **출처 표시 유지**: 카드·뷰어 화면과 `ATTRIBUTION.md`의 BodyParts3D(CC BY-SA 2.1 JP), OpenSim·Rajagopal 2016, Bruno 2015·Allaire 2020 체간 근육 모델(ross-wilkinson 저장소, MIT), Camargo 2021(CC BY 4.0), Lencioni 2019(CC BY 4.0), three.js 문구를 지우지 마세요. BodyParts3D에서 파생된 메시 파일(`muscles_mesh.json`, `muscles_skin.json`, `collision.json`)은 같은 조건으로만 재배포할 수 있습니다.
- **환자 데이터 금지**: 지금 사이트에는 공개 예제 피험자 자료만 있습니다. 환자 본인의 동작을 만들면 그 파일은 공개 저장소에 올리지 마세요(별도 비공개 폴더나 오프라인 파일로).
- 교육용 자료라는 안내문(첫 화면·카드 꼬리말)을 남겨 두세요.

## 다음 동작을 추가할 때
저장소의 `viewer_<동작>/`과 `card_<동작>/`을 기존 것과 같은 구조로 만들고(`trunk/merge_motion.py <동작>`이 뷰어를 템플릿에서 생성), `mesh/build_site.py`의 동작 목록과 `mesh/site_emg.py`의 `MOTIONS`에 한 줄씩 추가하면 첫 화면·EMG 아카이브에 함께 들어갑니다. 파이프라인은 `methods/`와 `src/mesh/README.md`에 단계별로 적혀 있습니다.
'''
(OUT/'README.md').write_text(README,encoding='utf-8'); (OUT/'docs/share_guide.html').write_text(md_page(README,'공유와 배포 안내',1,'data/index.html'),encoding='utf-8')
# ---------------------------------------------------------------- zip
tot=sum(p.stat().st_size for p in OUT.rglob('*') if p.is_file()); nf=sum(1 for p in OUT.rglob('*') if p.is_file())
if os.environ.get('NO_ZIP')!='1':
    zp=pathlib.Path('dist')/f'{TOP}.zip'
    with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(OUT.rglob('*')):
            if p.is_file(): z.write(p, f'{TOP}/{p.relative_to(OUT).as_posix()}')
    print('site files',nf,'total',round(tot/1e6,1),'MB; zip',round(zp.stat().st_size/1e6,1),'MB ->',zp)
else:
    print('site files',nf,'total',round(tot/1e6,1),'MB (no zip)')

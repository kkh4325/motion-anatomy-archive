# -*- coding: utf-8 -*-
"""Wording and published figures per pitching trial (key of pitch/trials.json). None of the trials is a measurement of the named player.
arm_deg: arm angle of the trial at release, line shoulder centre - ball seen from the front, measured from horizontal (own measure from the OpenBiomechanics joint centres; the
data set's own arm_slot variable is defined differently: 38.0 and 47.0 deg). pub_*: figures of the player as reported (search summaries of the linked pages, not the pages themselves)."""
_FG='https://blogs.fangraphs.com/does-toronto-or-indeed-humanity-stand-a-chance-against-the-dodgers-rotation/'
TYPES={
'pitch':{'no':'07','ko':'오타니형','player':'오타니 쇼헤이','short':'오타니','arm_deg':34,'pub_deg':'약 33~35°','pub_mph':98.4,'pub_mph_note':'2025년 평균','pub_height':'약 1.91~1.93 m','pub_mass':'–',
  'pub_src':'오타니 속도는 <a href="https://www.mlb.com/news/shohei-ohtani-different-pitcher-with-dodgers-2025">MLB.com</a>(2025년), 팔 각도는 <a href="'+_FG+'">FanGraphs</a>와 MLB.com의 보도 수치로, 구종과 시기에 따라 다르다(기사 원문이 아니라 검색 요약에서 옮긴 값).',
  'why':'팔 각도(34°)와 체격이 가까운','rubber':{'x':-0.055,'z':0.12,'w':0.61,'d':0.152},'finish_pct':96,'form':'','finish_desc':'뒷발이 떨어지고 몸이 앞다리 위로 넘어갔습니다. 허리와 배 근육 색은 모델 계산값입니다.',
  'ft_table':'몸이 앞다리 위로 넘어가며 남은 속도를 흡수한다.','dc_note':'공을 놓은 뒤 처음 1/3이다.'},
'pitch2':{'no':'08','ko':'야마모토형','player':'야마모토 요시노부','short':'야마모토','arm_deg':44,'pub_deg':'약 41~47°','pub_mph':95.4,'pub_mph_note':'2025년 평균','pub_height':'1.78 m','pub_mass':'80 kg',
  'pub_src':'야마모토의 팔 각도는 <a href="https://www.mlb.com/news/how-arm-slot-and-arm-angle-affect-pitches">MLB.com</a>의 47°와 <a href="https://www.mlb.com/news/yoshinobu-yamamoto-splitter-evolution">MLB.com</a>의 2025년 스플리터 41~46°, 속도는 <a href="https://baseballsavant.mlb.com/savant-player/yoshinobu-yamamoto-808967">Baseball Savant</a>의 2025년 포심 평균, 키와 체중은 <a href="https://www.espn.com/mlb/player/bio/_/id/4872587">ESPN</a>의 선수 소개다. 구종과 시기에 따라 다르며, 원문이 아니라 검색 요약에서 옮긴 값이다.',
  'why':'팔 각도(44°), 키, 체중, 공 속도가 함께 가까운','rubber':{'x':-0.055,'z':0.38,'w':0.61,'d':0.152},'finish_pct':99,'release_pct':87.0,'form':'<li><b>투구 폼이 다른 점</b>: 야마모토는 앞다리를 높이 들지 않고 낮게 내딛는 폼으로 바꿨다고 보도되었다(<a href="https://sports.yahoo.com/hern-ndez-yoshinobu-yamamotos-success-100048283.html">LA Times 칼럼, Yahoo Sports</a>, 검색 요약). 이 투수는 앞무릎을 키의 약 68%까지 높이 든다(프로 평균 58~60%, Escamilla 2018). 팔 높이와 체격이 비슷할 뿐 <b>폼까지 닮은 것은 아니다</b>.</li>\n ','finish_desc':'기록이 끝나는 순간입니다. 공을 놓은 뒤 0.17초까지만 담겨 있어 마무리 동작은 끝까지 나오지 않습니다.',
  'ft_table':'몸이 앞다리 위로 넘어간다. 기록이 짧아 이 단계의 앞부분만 담겼다.','dc_note':'기록이 동작 끝까지 이어지지 않아, 오타니형 투수(Card 07)의 감속 시간 119 ms를 그대로 썼다.'}}

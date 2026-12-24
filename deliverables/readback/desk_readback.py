# 리드백 페이지 컴퓨터 화면 배치: 왼쪽 고정 목차 + 넓은 본문 (page_readback.py 끝에서 exec)
import re
def _desk(html):
    secs = []
    def sec_id(m):
        title = m.group(1); i = len(secs) + 1; sid = f's{i}'
        secs.append([sid, title, []]); return f'<section class="band" id="{sid}" style="padding-top:0">\n<h2 class="sec">{title}</h2>'
    html = re.sub(r'<section class="band" style="padding-top:0">\n<h2 class="sec">([^<]+)</h2>', sec_id, html)
    # 첫 결론 절과 마지막 데이터시트 확인 절
    html = html.replace('<main>\n<section class="band">', '<main>\n<section class="band" id="s0">', 1)
    html = html.replace('<section class="band" style="padding-top:0">\n<div class="card"><h2>Microchip',
                        '<section class="band" id="sdat" style="padding-top:0">\n<h2 class="sec">데이터시트 확인</h2>\n<div class="dcards">\n<div class="card"><h2>Microchip', 1)
    a = html.find('id="sdat"'); b = html.find('</section>', a)
    html = html[:b] + '</div>\n' + html[b:]
    html = html[:a] + html[a:b].replace('<div class="card" style="margin-top:16px">', '<div class="card">') + html[b:]
    # 하위 항목: 그림, BOM 표, 데이터시트 카드
    for s in secs:
        sid = s[0]; a = html.find(f'id="{sid}"'); b = html.find('</section>', a); part = html[a:b]
        n = 0
        def addid(m):
            nonlocal n; n += 1; i = f'{sid}_{n}'; s[2].append((i, re.sub('<[^>]+>', '', m.group(2)))); return f'{m.group(1)} id="{i}">{m.group(2)}</h3>'
        part = re.sub(r'(<div class="fig"><h3)>(.*?)</h3>', addid, part)
        part = re.sub(r'(<h3 style="[^"]*")>(.*?)</h3>', addid, part)
        html = html[:a] + part + html[b:]
    dat = []
    a = html.find('id="sdat"'); b = html.find('</section>', a); part = html[a:b]
    def addc(m):
        i = f'sdat_{len(dat) + 1}'; dat.append((i, m.group(1))); return f'<div class="card" id="{i}"><h2>{m.group(1)}</h2>'
    part = re.sub(r'<div class="card"><h2>(.*?)</h2>', addc, part)
    html = html[:a] + part + html[b:]
    short = lambda t: re.sub(r'\s*\([^()]*\)$', '', re.sub(r'^그림 (\d) · ', r'그림 \1 ', t)).replace('로 확인해 반영한 것', '').replace('U_ADCA (채널 1–4), U_ADCB는 채널 5–8로 동일', 'U_ADCA·U_ADCB').replace('Microchip 데이터시트(DS20006391C)', 'MCP3564R 데이터시트')
    nav = ['<a href="#s0">결론</a>']
    for sid, t, subs in secs:
        nav.append(f'<a href="#{sid}">{t}</a>')
        nav += [f'<a class="d" href="#{i}">{short(x)}</a>' for i, x in subs]
    nav.append('<a href="#sdat">데이터시트 확인</a>')
    nav += [f'<a class="d" href="#{i}">{short(x)}</a>' for i, x in dat]
    aside = '<aside class="side" aria-label="목차"><div class="sidein"><p class="sidet">목차</p><nav>' + '\n'.join(nav) + '</nav></div></aside>'
    html = html.replace('<main>', '<div class="dwrap">' + aside + '\n<main>', 1).replace('</main>', '</main>\n</div>', 1)
    css = '''<style id="rbdesk">
body{min-width:1180px}
.band{padding-inline:max(40px,calc((100% - 1680px) / 2))}
.dwrap{display:grid;grid-template-columns:272px minmax(0,1fr);gap:0 8px;max-width:2000px;margin:0 auto}
.dwrap main{min-width:0}
.dwrap main .band{padding-inline:28px 40px}
.side{position:sticky;top:0;align-self:start;height:100vh;overflow:auto;border-right:1px solid var(--line);padding:22px 12px 22px 22px}
.sidet{font:600 13px Inter,sans-serif;letter-spacing:.06em;color:var(--mut);margin:0 0 10px;text-transform:uppercase}
.side nav{display:grid;gap:2px}
.side a{display:block;color:var(--ink);text-decoration:none;font:500 14px/1.35 Inter,sans-serif;padding:6px 10px;border-radius:6px}
.side a.d{font-size:13px;color:var(--mut);padding:4px 10px 4px 22px}
.side a:hover{background:var(--pane)}
.side a.on{background:var(--strip);color:#fff}
section[id],[id^="s"][id*="_"]{scroll-margin-top:16px}
.dcards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;align-items:start}
.grid{grid-template-columns:repeat(2,minmax(0,1fr))}
@media (min-width:1700px){.dcards{grid-template-columns:repeat(3,minmax(0,1fr))}}
.frame{max-height:calc(100vh - 140px)}
</style>'''
    html = html.replace('</style>', '</style>\n' + css, 1)
    js = '''<script>{const L=[...document.querySelectorAll('.side a')];const T=L.map(a=>document.getElementById(a.getAttribute('href').slice(1)));
function spy(){let k=0,best=-1e9;T.forEach((t,i)=>{if(!t)return;const y=t.getBoundingClientRect().top;if(y<120&&y>best+1){best=y;k=i}});L.forEach((a,i)=>a.classList.toggle('on',i===k));}
addEventListener('scroll',spy,{passive:true});spy();}</script>'''
    return html.replace('</main>\n</div>', '</main>\n</div>\n' + js, 1)
html = _desk(html)

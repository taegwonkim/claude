# 통합 회로도 페이지를 컴퓨터 화면 기준으로: 왼쪽 도구 패널(확대 단계, 시트 영역 바로가기), 화면 높이에 맞춘 도면 창,
# Ctrl+휠 확대, 끌어서 이동, 설명 카드 3열. 생성된 HTML에 한 번만 적용한다.
import re, sys, html
P = sys.argv[1]; s = open(P, encoding='utf-8').read()
assert 'id="udesk"' not in s
def one(a, b):
    global s; assert s.count(a) == 1, a[:70]; s = s.replace(a, b)

regs = re.findall(r'<rect class="reg" x="(\d+)" y="(\d+)" width="(\d+)" height="(\d+)"[^>]*/><text class="treg"[^>]*>([^<]*)', s)
assert len(regs) == 8, len(regs)
def short(t):
    t = html.unescape(t)
    m = re.match(r'(시트 [\d-]+) (.*?)( — (.*))?$', t)
    name = m.group(2); extra = m.group(4) or ''
    if '보드 1장' in extra: name += ' (보드 1개)'
    return m.group(1), name
order = sorted(range(len(regs)), key=lambda i: [int(x) for x in re.findall(r'\d+', short(regs[i][4])[0])] + [int(regs[i][1])])
btns = ''.join(f'<button type="button" class="rg" data-x="{regs[i][0]}" data-y="{regs[i][1]}" data-w="{regs[i][2]}" data-h="{regs[i][3]}">'
               f'<span class="n">{short(regs[i][4])[0].replace("시트 ", "")}</span>{html.escape(short(regs[i][4])[1])}</button>' for i in order)

# 기존 단일 확대 버튼 줄 → 왼쪽 패널 + 도면 창
a = s.find('<div class="bar">'); b = s.find('<div class="frame" id="frame">')
stat = re.search(r'<span class="stat">(.*?)</span>', s[a:b]).group(1).replace('연결 검사: ', '')
s = s[:a] + ('<div class="viewer"><aside class="tools">'
             '<p class="g">확대</p><div class="zm">'
             '<button type="button" data-z="fit" aria-pressed="true">화면 폭</button>'
             '<button type="button" data-z="0.75" aria-pressed="false">75 %</button>'
             '<button type="button" data-z="1" aria-pressed="false">100 %</button>'
             '<button type="button" data-z="1.5" aria-pressed="false">150 %</button></div>'
             '<p class="hint">Ctrl(⌘) + 휠로 확대·축소, 끌어서 이동합니다.</p>'
             '<p class="g">시트 영역 바로가기</p><div class="rgs">' + btns + '</div>'
             f'<p class="g">연결 검사</p><p class="hint">{stat}</p></aside>\n<div class="vmain">') + s[b:]
# 범례 뒤에서 viewer 닫기
k = s.find('</main>'); s = s[:k] + '</div></div>\n' + s[k:]

# 기존 확대 스크립트 제거
a = s.find('<script>{\nconst b=document.getElementById(\'zoom\')')
assert a > 0
b = s.find('</script>', a) + len('</script>'); s = s[:a] + s[b:]

css = '''<style id="udesk">
body{min-width:1180px}
header.band{padding:20px 28px}header h1{font-size:32px;margin:0 0 6px}header p{max-width:150ch;font-size:15px}
main.band{padding:16px 28px 8px}
section.band{padding:8px 28px 40px!important}
.viewer{display:grid;grid-template-columns:240px minmax(0,1fr);gap:20px;align-items:start}
.tools{position:sticky;top:12px;display:grid;gap:6px;max-height:calc(100vh - 24px);overflow-y:auto}
.tools .g{margin:10px 0 2px;font-size:12px;font-weight:600;letter-spacing:.04em;color:var(--mut)}
.tools .hint{margin:0;font-size:13px;color:var(--mut);line-height:1.45}
.zm{display:grid;grid-template-columns:1fr 1fr;gap:6px}
.tools button{min-height:34px;font-size:13.5px;padding:0 10px;text-align:left}
.zm button{text-align:center}
.rgs{display:grid;gap:4px}
.rg{display:block;width:100%;line-height:1.35;padding:7px 10px!important;min-height:0!important;background:var(--bg)!important;color:var(--ink)!important}
.rg:hover{background:var(--pane)!important}.rg.on{border-color:var(--strip)!important;box-shadow:inset 3px 0 0 var(--strip)}
.rg .n{display:inline-block;min-width:3.2em;font:500 12.5px "JetBrains Mono",monospace;color:var(--strip)}
.frame{height:calc(100vh - 24px);max-height:none;cursor:grab}
.frame.drag{cursor:grabbing;user-select:none}
.frame svg{width:100%}
.grid{grid-template-columns:repeat(3,minmax(0,1fr))!important}
</style>
<script>addEventListener("DOMContentLoaded",()=>{
const fr=document.getElementById("frame"),sv=document.getElementById("sch"),W=2560,zb=[...document.querySelectorAll(".zm button")],rb=[...document.querySelectorAll(".rg")];
let z=null;
const cur=()=>sv.getBoundingClientRect().width/W;
function setZ(nz,cx,cy){const o=cur(),r=fr.getBoundingClientRect();cx=cx??r.width/2;cy=cy??r.height/2;const px=(fr.scrollLeft+cx)/o,py=(fr.scrollTop+cy)/o;
 z=nz;sv.style.width=nz==null?"100%":(W*nz)+"px";sv.style.maxWidth="none";const n=cur();fr.scrollLeft=px*n-cx;fr.scrollTop=py*n-cy;
 zb.forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.z===(nz==null?"fit":String(nz)))));}
zb.forEach(b=>b.addEventListener("click",()=>setZ(b.dataset.z==="fit"?null:+b.dataset.z)));
fr.addEventListener("wheel",e=>{if(!(e.ctrlKey||e.metaKey))return;e.preventDefault();const r=fr.getBoundingClientRect();
 const nz=Math.min(2.5,Math.max(fr.clientWidth/W,cur()*(e.deltaY<0?1.15:1/1.15)));setZ(nz,e.clientX-r.left,e.clientY-r.top)},{passive:false});
let d=null;fr.addEventListener("pointerdown",e=>{if(e.button!==0)return;d={x:e.clientX,y:e.clientY,l:fr.scrollLeft,t:fr.scrollTop};fr.classList.add("drag");fr.setPointerCapture(e.pointerId)});
fr.addEventListener("pointermove",e=>{if(!d)return;fr.scrollLeft=d.l-(e.clientX-d.x);fr.scrollTop=d.t-(e.clientY-d.y)});
const up=()=>{d=null;fr.classList.remove("drag")};fr.addEventListener("pointerup",up);fr.addEventListener("pointercancel",up);
rb.forEach(b=>b.addEventListener("click",()=>{const x=+b.dataset.x,y=+b.dataset.y,w=+b.dataset.w,h=+b.dataset.h;
 const nz=Math.max(0.75,Math.min(1.5,(fr.clientWidth-40)/w,(fr.clientHeight-40)/h));setZ(nz);const n=cur();
 fr.scrollLeft=x*n-(fr.clientWidth-w*n)/2;fr.scrollTop=y*n-Math.max(20,(fr.clientHeight-h*n)/2);
 rb.forEach(o=>o.classList.toggle("on",o===b));fr.scrollIntoView({block:"start"})}));
});</script>
'''
k = s.find('</style>') + len('</style>'); s = s[:k] + '\n' + css + s[k:]
open(P, 'w', encoding='utf-8').write(s)
print('ok regions', len(regs))

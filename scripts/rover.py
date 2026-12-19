import math, os

W, H = 860, 420
GY = 334          # ground line
RX = 300          # rover origin x (rear)
S = 1.5           # world scale
V = 120.0         # world speed px/s
LOOP = 16.0
X0 = 940.0        # weed spawn x
X1 = -60.0
TAU_S = (X0 - (RX + 235 * S)) / V
TAU_E = (X0 - (RX + 165 * S)) / V
HITS = [2.0, 5.2, 8.4, 11.6, 14.8]
N = len(HITS)
LWIN = TAU_E - TAU_S
P = lambda t: t / LOOP * 100.0
f = lambda x: ('%.3f' % x).rstrip('0').rstrip('.')
pS, pE = P(TAU_S), P(TAU_E)
Ls = P(LWIN)
EVT = [P(h + LWIN) for h in HITS]          # event end percent for each window
WST = [P(h) for h in HITS]                 # window start percent
SH = [(TAU_S - h) % LOOP for h in HITS]    # weed phase shifts
CONF = ['0.97', '0.94', '0.98', '0.96', '0.95']
STAMP = ['00:03', '00:06', '00:09', '00:12', '00:16']

# ---------- dynamic keyframes ----------
def laser_kf():
    ang = [(-66.8, .952), (-33.7, .45), (0, .375), (45, .53)]
    off = [0, .5 * Ls, .7 * Ls, Ls]
    out = ['0%{opacity:0;transform:rotate(-66.8deg) scaleY(.952)}']
    for w in WST:
        out.append('%s%%{opacity:0;transform:rotate(-66.8deg) scaleY(.952)}' % f(w - .01))
        for o, (a, s) in zip(off, ang):
            out.append('%s%%{opacity:1;transform:rotate(%sdeg) scaleY(%s)}' % (f(w + o), f(a), f(s)))
        out.append('%s%%{opacity:0;transform:rotate(-66.8deg) scaleY(.952)}' % f(w + Ls + .01))
    out.append('100%{opacity:0}')
    return '@keyframes laser{' + ''.join(out) + '}'

def fire_kf():
    out = ['0%{opacity:0}']
    for w in WST:
        out.append('%s%%{opacity:0}%s%%{opacity:1}%s%%{opacity:1}%s%%{opacity:0}' % (f(w - .01), f(w), f(w + Ls), f(w + Ls + .01)))
    out.append('100%{opacity:0}')
    return '@keyframes fire{' + ''.join(out) + '}'

def counter_kf():
    out = []
    for k in range(N + 1):
        a = 0 if k == 0 else EVT[k - 1]
        b = 99.9 if k == N else EVT[k]
        if k == 0:
            out.append('@keyframes c0{0%%,%s%%{opacity:1}%s%%,100%%{opacity:0}}' % (f(b), f(b + .1)))
        else:
            tail = '%s%%{opacity:1;transform:scale(1)}%s%%,100%%{opacity:0}' % (f(b), f(b + .1)) if k < N else '%s%%{opacity:1;transform:scale(1)}100%%{opacity:0}' % f(b)
            out.append('@keyframes c%d{0%%,%s%%{opacity:0;transform:scale(1.6)}%s%%{opacity:1;transform:scale(1.25)}%s%%,%s}' % (
                k, f(a), f(a + .1), f(a + 2.6), tail))
    return ''.join(out)

def seg_kf():
    out = []
    for k in range(N):
        a = EVT[k]
        out.append('@keyframes sg%d{0%%,%s%%{transform:scaleX(0)}%s%%,99.4%%{transform:scaleX(1)}100%%{transform:scaleX(0)}}' % (k, f(a), f(a + 2.2)))
    return ''.join(out)

def log_kf():
    out = []
    for k in range(N):
        a = EVT[k]
        out.append('@keyframes lg%d{0%%,%s%%{opacity:0;transform:translateX(-14px)}%s%%,99%%{opacity:1;transform:translateX(0)}100%%{opacity:0}}' % (k, f(a), f(a + 2)))
    return ''.join(out)

def weed_kf():
    mv = P((X0 - X1) / V)
    s = ''
    s += '@keyframes wmove{0%%{transform:translateX(%spx)}%s%%{transform:translateX(%spx)}%s%%,100%%{transform:translateX(%spx)}}' % (f(X0), f(mv), f(X1), f(mv + .01), f(X0))
    s += ('@keyframes plant{0%%,%s%%{opacity:1;fill:#84cc16;transform:scale(1)}%s%%{fill:#facc15;transform:scale(1.05)}%s%%{fill:#b45309;transform:scale(.9,.8)}'
          '%s%%{opacity:1;fill:#44200a;transform:scale(.4,.1)}%s%%,%s%%{opacity:0;transform:scale(.4,.1)}%s%%,100%%{opacity:1;fill:#84cc16;transform:scale(1)}}'
          % (f(pS + .3), f(pS + 1.2), f(pS + 3.2), f(pE - .1), f(pE + .1), f(mv + .1), f(mv + .5)))
    s += '@keyframes bx{0%%,6.2%%{opacity:0;transform:scale(1.7)}8.4%%{opacity:1;transform:scale(1)}%s%%{opacity:1;transform:scale(1)}%s%%,100%%{opacity:0;transform:scale(1)}}' % (f(pE - .1), f(pE + .2))
    s += '@keyframes cy{0%%,%s%%{opacity:1}%s%%,100%%{opacity:0}}' % (f(pS - .7), f(pS))
    s += '@keyframes rd{0%%,%s%%{opacity:0}%s%%,100%%{opacity:1}}' % (f(pS - .7), f(pS))
    s += '@keyframes spk{0%%,%s%%{opacity:0;transform:scale(.3)}%s%%{opacity:1;transform:scale(1)}%s%%{opacity:1;transform:scale(1.3) rotate(45deg)}%s%%,100%%{opacity:0}}' % (f(pS), f(pS + .6), f(pE - .1), f(pE + .1))
    s += '@keyframes plus{0%%,%s%%{opacity:0;transform:translateY(0)}%s%%{opacity:1}%s%%{opacity:0;transform:translateY(-16px)}100%%{opacity:0}}' % (f(pE), f(pE + .8), f(pE + 7))
    return s

CSS = """
text{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace}
.st{animation:tw 3.4s ease-in-out infinite;animation-delay:var(--d,0s)}
@keyframes tw{0%,100%{opacity:.95}50%{opacity:.2}}
.sl{animation:slide linear infinite}
@keyframes slide{to{transform:translateX(-860px)}}
.au1{animation:au1 14s ease-in-out infinite alternate}
@keyframes au1{from{transform:translateX(-60px);opacity:.14}to{transform:translateX(60px);opacity:.32}}
.au2{animation:au2 18s ease-in-out infinite alternate}
@keyframes au2{from{transform:translateX(70px);opacity:.26}to{transform:translateX(-50px);opacity:.1}}
.s54{animation:s54 .643s linear infinite}@keyframes s54{to{transform:translateX(-54px)}}
.s120{animation:s120 1s linear infinite}@keyframes s120{to{transform:translateX(-120px)}}
.s105{animation:s105 .7s linear infinite}@keyframes s105{to{transform:translateX(-105px)}}
.s210{animation:s210 1.105s linear infinite}@keyframes s210{to{transform:translateX(-210px)}}
.spin{transform-box:fill-box;transform-origin:center;animation:spin 1.178s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.bob{animation:bob 1.3s ease-in-out infinite alternate}
@keyframes bob{from{transform:translateY(0)}to{transform:translateY(-1.3px)}}
.sway{transform-box:fill-box;transform-origin:50% 100%;animation:sway 2.6s ease-in-out infinite alternate}
@keyframes sway{from{transform:rotate(-1.6deg)}to{transform:rotate(1.6deg)}}
.gim{animation:gim 3.2s ease-in-out infinite alternate}
@keyframes gim{from{transform:rotate(-5deg)}to{transform:rotate(6deg)}}
.ping{transform-box:fill-box;transform-origin:center;animation:ping 1.8s ease-out infinite;animation-delay:var(--d,0s)}
@keyframes ping{0%{opacity:.8;transform:scale(.6)}100%{opacity:0;transform:scale(2.2)}}
.scan{animation:scan 2s ease-in-out infinite}
@keyframes scan{0%{opacity:0;transform:scale(.28)}14%{opacity:1}86%{opacity:1}100%{opacity:0;transform:scale(1)}}
.march{stroke-dasharray:4 4;animation:march 1s linear infinite}
@keyframes march{to{stroke-dashoffset:-16}}
.lid{animation:lid .5s ease-in-out infinite alternate}
@keyframes lid{from{transform:translateX(-8px)}to{transform:translateX(8px)}}
.probe{animation:probe 2.4s ease-in-out infinite alternate}
@keyframes probe{from{transform:translateY(0)}to{transform:translateY(8px)}}
.hb{animation:hb 2s ease-in-out infinite alternate}
@keyframes hb{from{opacity:.6}to{opacity:1}}
.ug{animation:ug 2.4s ease-in-out infinite alternate}
@keyframes ug{from{opacity:.08}to{opacity:.28}}
.led{animation:led 1.6s ease-in-out infinite;animation-delay:var(--d,0s)}
@keyframes led{0%,100%{opacity:.25}50%{opacity:1}}
.arc{animation:arc 1.8s ease-in-out infinite;animation-delay:var(--d,0s)}
@keyframes arc{0%,100%{opacity:.12}40%{opacity:1}}
.blink{animation:blink 1.2s ease-in-out infinite}
@keyframes blink{50%{opacity:.15}}
.glint{animation:glint 3.4s ease-in-out infinite}
@keyframes glint{0%{transform:translateX(-10px) skewX(-20deg)}70%,100%{transform:translateX(130px) skewX(-20deg)}}
.shine{animation:shine 3s ease-in-out infinite}
@keyframes shine{0%{transform:translateX(-80px) skewX(-20deg)}60%,100%{transform:translateX(400px) skewX(-20deg)}}
.pp{animation:pp 2.4s ease-in-out infinite}
@keyframes pp{50%{opacity:.6}}
.blip{animation:blip 3s ease-in-out infinite;animation-delay:var(--d,0s)}
@keyframes blip{0%,100%{opacity:.15}50%{opacity:1}}
.cn{transform-box:fill-box;transform-origin:0% 70%;opacity:0}
.c0{opacity:1;animation:c0 16s linear infinite}
.sg{transform-box:fill-box;transform-origin:left}
.lg{opacity:0}
.laser{opacity:0;animation:laser 16s linear infinite}
.fire{opacity:0;animation:fire 16s linear infinite}
.wk{animation:wmove 16s linear infinite;animation-delay:var(--s,0s)}
.pl{transform-box:fill-box;transform-origin:50% 100%;fill:#84cc16;animation:plant 16s linear infinite;animation-delay:var(--s,0s)}
.bx{transform-box:fill-box;transform-origin:center;opacity:0;animation:bx 16s linear infinite;animation-delay:var(--s,0s)}
.cy{animation:cy 16s linear infinite;animation-delay:var(--s,0s)}
.rd{opacity:0;animation:rd 16s linear infinite;animation-delay:var(--s,0s)}
.ring{transform-box:fill-box;transform-origin:center;animation:ringspin 3s linear infinite}
@keyframes ringspin{to{transform:rotate(360deg)}}
.spk{transform-box:fill-box;transform-origin:center;opacity:0;animation:spk 16s linear infinite;animation-delay:var(--s,0s)}
.fl{animation:fl .09s steps(1) infinite}
@keyframes fl{0%{opacity:1}50%{opacity:.55}}
.plus{opacity:0;animation:plus 16s linear infinite;animation-delay:var(--s,0s)}
.ff{animation:ff var(--t,6s) ease-in-out infinite alternate}
@keyframes ff{0%{transform:translate(0,0);opacity:.2}50%{opacity:1}100%{transform:translate(var(--x,12px),var(--y,-8px));opacity:.3}}
.mist{animation:slide linear infinite}
.sparkline{stroke-dasharray:6 3;animation:spl 1.6s linear infinite}
@keyframes spl{to{stroke-dashoffset:-18}}
.pipw{animation:pipw 3.2s linear infinite}
@keyframes pipw{from{transform:translateX(200px)}to{transform:translateX(14px)}}
.pipp{transform-box:fill-box;transform-origin:50% 100%;fill:#84cc16;animation:pipp 3.2s linear infinite}
@keyframes pipp{0%,72%{opacity:1;fill:#84cc16;transform:scale(1)}78%{fill:#b45309;transform:scale(.9,.8)}86%{opacity:1;fill:#44200a;transform:scale(.4,.1)}86.5%,99.9%{opacity:0}100%{opacity:1;fill:#84cc16;transform:scale(1)}}
.pipb{opacity:0;animation:pipb 3.2s linear infinite}
@keyframes pipb{0%,18%{opacity:0}24%{opacity:1}86%{opacity:1}87%,100%{opacity:0}}
.pipc{animation:pipc 3.2s linear infinite}
@keyframes pipc{0%,60%{opacity:1}62%,100%{opacity:0}}
.pipr{opacity:0;animation:pipr 3.2s linear infinite}
@keyframes pipr{0%,60%{opacity:0}62%,100%{opacity:1}}
.pipf{opacity:0;transform-box:fill-box;transform-origin:center;animation:pipf 3.2s linear infinite}
@keyframes pipf{0%,73%{opacity:0;transform:scale(.3)}75%{opacity:1;transform:scale(1)}84%{opacity:0;transform:scale(1.8)}100%{opacity:0}}
"""
CSS += laser_kf() + fire_kf() + counter_kf() + seg_kf() + log_kf() + weed_kf()
for k in range(N):
    CSS += '.s%d{animation:sg%d 16s linear infinite}.l%d{animation:lg%d 16s linear infinite}' % (k, k, k, k)
for k in range(1, N + 1):
    CSS += '.c%d{animation:c%d 16s linear infinite}' % (k, k)

# ---------- helpers ----------
def tile(x, y, color, icon, w=22, extra=''):
    return ("<g transform='translate(%s %s)'%s><rect width='%d' height='%d' rx='6' fill='%s' fill-opacity='.14' stroke='%s' stroke-opacity='.5'/>"
            "<g transform='translate(%s %s) scale(%s)' stroke='%s' fill='none' stroke-width='1.1' stroke-linecap='round' stroke-linejoin='round'><use href='#ic-%s'/></g></g>"
            % (x, y, extra, w, w, color, color, f((w - 12 * 1.1) / 2), f((w - 12 * 1.1) / 2), '1.1', color, icon))

def card(x, y, w, h):
    return ("<rect x='%d' y='%d' width='%d' height='%d' rx='12' fill='url(#card)' fill-opacity='.93' stroke='url(#bord)' stroke-width='1.2'/>"
            "<path d='M%d %dH%d' stroke='#fff' stroke-opacity='.07'/>" % (x, y, w, h, x + 14, y + 1.5, x + w - 14))

def spokes():
    out = ''
    for i in range(6):
        a = math.radians(i * 60 - 90)
        out += 'M%s %sL%s %s' % (f(3.6 * math.cos(a)), f(3.6 * math.sin(a)), f(8.2 * math.cos(a)), f(8.2 * math.sin(a)))
    return out

# ---------- defs ----------
defs = """
<linearGradient id='sky' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#050914'/><stop offset='.45' stop-color='#0e1838'/><stop offset='.8' stop-color='#262358'/><stop offset='1' stop-color='#4a2f63'/></linearGradient>
<linearGradient id='hz' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#a855f7' stop-opacity='0'/><stop offset='.6' stop-color='#a855f7' stop-opacity='.16'/><stop offset='1' stop-color='#f97316' stop-opacity='.22'/></linearGradient>
<linearGradient id='cta' x1='0' y1='0' x2='1' y2='0' spreadMethod='reflect'><stop offset='0' stop-color='#4ade80'/><stop offset='.5' stop-color='#22d3ee'/><stop offset='1' stop-color='#a78bfa'/><animateTransform attributeName='gradientTransform' type='translate' from='-1 0' to='1 0' dur='4s' repeatCount='indefinite'/></linearGradient>
<linearGradient id='acc' x1='0' y1='0' x2='1' y2='0' spreadMethod='reflect'><stop offset='0' stop-color='#4ade80'/><stop offset='.5' stop-color='#22d3ee'/><stop offset='1' stop-color='#a78bfa'/><animateTransform attributeName='gradientTransform' type='translate' from='-1 0' to='1 0' dur='3s' repeatCount='indefinite'/></linearGradient>
<radialGradient id='moonGlow'><stop offset='0' stop-color='#fde68a' stop-opacity='.35'/><stop offset='1' stop-color='#fde68a' stop-opacity='0'/></radialGradient>
<radialGradient id='bloom'><stop offset='0' stop-color='#fef9c3' stop-opacity='.75'/><stop offset='1' stop-color='#fef9c3' stop-opacity='0'/></radialGradient>
<radialGradient id='cbloom'><stop offset='0' stop-color='#67e8f9' stop-opacity='.7'/><stop offset='1' stop-color='#67e8f9' stop-opacity='0'/></radialGradient>
<radialGradient id='ffg'><stop offset='0' stop-color='#fde68a'/><stop offset='.35' stop-color='#fde68a' stop-opacity='.5'/><stop offset='1' stop-color='#fde68a' stop-opacity='0'/></radialGradient>
<linearGradient id='aur' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#34d399' stop-opacity='0'/><stop offset='.5' stop-color='#22d3ee' stop-opacity='.5'/><stop offset='1' stop-color='#a78bfa' stop-opacity='0'/></linearGradient>
<linearGradient id='steel' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#4a5a78'/><stop offset='.12' stop-color='#33415b'/><stop offset='.55' stop-color='#1d283c'/><stop offset='1' stop-color='#0d1424'/></linearGradient>
<linearGradient id='solar' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#2a52c9'/><stop offset='1' stop-color='#0b1b4d'/></linearGradient>
<linearGradient id='soil' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#17361f'/><stop offset='1' stop-color='#040806'/></linearGradient>
<linearGradient id='rim' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#e2e8f0'/><stop offset='1' stop-color='#475569'/></linearGradient>
<radialGradient id='tire' cx='.38' cy='.32' r='.75'><stop offset='0' stop-color='#34405c'/><stop offset='.65' stop-color='#0e1526'/><stop offset='1' stop-color='#04070d'/></radialGradient>
<radialGradient id='lens' cx='.35' cy='.35' r='.8'><stop offset='0' stop-color='#a78bfa'/><stop offset='.5' stop-color='#3b1d8a'/><stop offset='1' stop-color='#0a0420'/></radialGradient>
<linearGradient id='wedge' gradientUnits='userSpaceOnUse' x1='163' y1='-124' x2='290' y2='0'><stop offset='0' stop-color='#22d3ee' stop-opacity='.34'/><stop offset='1' stop-color='#22d3ee' stop-opacity='.04'/></linearGradient>
<linearGradient id='beamL' gradientUnits='userSpaceOnUse' x1='160' y1='-67' x2='320' y2='-10'><stop offset='0' stop-color='#fef3c7' stop-opacity='.32'/><stop offset='1' stop-color='#fef3c7' stop-opacity='0'/></linearGradient>
<linearGradient id='card' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#13203a'/><stop offset='1' stop-color='#0a1122'/></linearGradient>
<linearGradient id='bord' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#22d3ee' stop-opacity='.65'/><stop offset='.5' stop-color='#334155' stop-opacity='.6'/><stop offset='1' stop-color='#a78bfa' stop-opacity='.65'/></linearGradient>
<linearGradient id='fog' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#a5b4fc' stop-opacity='0'/><stop offset='.5' stop-color='#a5b4fc' stop-opacity='.09'/><stop offset='1' stop-color='#a5b4fc' stop-opacity='0'/></linearGradient>
<linearGradient id='pipbg' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#0b1b14'/><stop offset='1' stop-color='#04100a'/></linearGradient>
<radialGradient id='vig' cx='.5' cy='.5' r='.75'><stop offset='.62' stop-color='#000' stop-opacity='0'/><stop offset='1' stop-color='#000' stop-opacity='.55'/></radialGradient>
<clipPath id='clip'><rect width='860' height='420' rx='14'/></clipPath>
<clipPath id='pill'><rect x='540' y='11' width='306' height='28' rx='14'/></clipPath>
<clipPath id='sol'><polygon points='28,-94 124,-94 132,-106 36,-106'/></clipPath>
<clipPath id='pip'><rect width='184' height='76' rx='6'/></clipPath>
<filter id='glow' x='-30%' y='-60%' width='160%' height='220%'><feGaussianBlur stdDeviation='3' result='b'/><feMerge><feMergeNode in='b'/><feMergeNode in='SourceGraphic'/></feMerge></filter>
<pattern id='tea' width='36' height='26' patternUnits='userSpaceOnUse' patternTransform='scale(1.5)'><path d='M-2 26C0 12 8 5 18 5C28 5 36 12 38 26Z' fill='#14532d'/><path d='M3 24C6 14 11 9 18 9C25 9 30 14 33 24Z' fill='#166534'/><path d='M-2 26C0 12 8 5 18 5C28 5 36 12 38 26' fill='none' stroke='#4ade80' stroke-width='1' opacity='.6'/><circle cx='12' cy='13' r='1' fill='#86efac' opacity='.8'/><circle cx='23' cy='11' r='1' fill='#86efac' opacity='.8'/><circle cx='18' cy='17' r='.9' fill='#bbf7d0' opacity='.6'/></pattern>
<pattern id='sA' width='80' height='28' patternUnits='userSpaceOnUse' patternTransform='scale(1.5)'><ellipse cx='14' cy='10' rx='5' ry='2.2' fill='#0a1810'/><ellipse cx='52' cy='18' rx='6' ry='2.4' fill='#0a1810'/><ellipse cx='68' cy='6' rx='3' ry='1.4' fill='#1f3a2a'/><path d='M30 20L27 12M30 20L30 11M30 20L33 12' stroke='#3a8f52' stroke-width='1.2' stroke-linecap='round' fill='none'/><circle cx='40' cy='8' r='1.3' fill='#2f4638'/></pattern>
<pattern id='sB' width='70' height='36' patternUnits='userSpaceOnUse' patternTransform='scale(1.5)'><ellipse cx='12' cy='12' rx='7' ry='3' fill='#081209'/><ellipse cx='46' cy='26' rx='8' ry='3' fill='#081209'/><ellipse cx='60' cy='9' rx='4' ry='1.8' fill='#18291f'/><path d='M28 28L24 17M28 28L28 15M28 28L32 17' stroke='#2f7a44' stroke-width='1.5' stroke-linecap='round' fill='none'/><circle cx='36' cy='10' r='1.8' fill='#25352b'/></pattern>
<pattern id='sC' width='140' height='38' patternUnits='userSpaceOnUse' patternTransform='scale(1.5)'><ellipse cx='20' cy='12' rx='10' ry='4' fill='#050b07'/><ellipse cx='88' cy='26' rx='12' ry='4.5' fill='#050b07'/><ellipse cx='122' cy='10' rx='6' ry='2.4' fill='#122018'/><path d='M60 30L54 16M60 30L60 14M60 30L66 16' stroke='#2a6b3d' stroke-width='1.8' stroke-linecap='round' fill='none'/><circle cx='44' cy='9' r='2.4' fill='#1e2b23'/><circle cx='104' cy='15' r='1.8' fill='#1e2b23'/></pattern>
<pattern id='haz' width='8' height='8' patternUnits='userSpaceOnUse' patternTransform='rotate(45)'><rect width='8' height='8' fill='#fbbf24'/><rect width='4' height='8' fill='#0b1220'/></pattern>
<pattern id='scl' width='4' height='3' patternUnits='userSpaceOnUse'><rect width='4' height='1' fill='#fff' fill-opacity='.04'/></pattern>

<g id='wheel'><circle r='15' fill='url(#tire)' stroke='#0a0f1c' stroke-width='1.5'/><circle r='13.2' fill='none' stroke='#3b4a63' stroke-width='3.2' stroke-dasharray='4 4.17'/><circle r='9' fill='#101a2e' stroke='url(#rim)' stroke-width='1.6'/><path d='%SP%' stroke='#94a3b8' stroke-width='1.8' stroke-linecap='round'/><circle r='3.4' fill='#0b1220' stroke='#22d3ee' stroke-width='1.2'/><circle r='1.4' fill='#67e8f9'/></g>
<g id='plant' stroke='#3f6212' stroke-width='.8' stroke-linejoin='round'><path d='M0 0V-16' stroke='#4d7c0f' stroke-width='2.2' fill='none'/><path d='M0 -4C8 -3 16 -6 21 -13C12 -15 4 -12 0 -4Z'/><path d='M0 -4C-8 -3 -16 -6 -21 -13C-12 -15 -4 -12 0 -4Z'/><path d='M0 -11C7 -12 13 -17 15 -25C8 -24 2 -19 0 -11Z'/><path d='M0 -11C-7 -12 -13 -17 -15 -25C-8 -24 -2 -19 0 -11Z'/><path d='M0 -16C-4 -23 -3 -31 0 -38C3 -31 4 -23 0 -16Z'/><path d='M0 -4L16 -11M0 -4L-16 -11M0 -11L11 -21M0 -11L-11 -21M0 -16V-33' fill='none' stroke='#365314' stroke-width='.7' opacity='.7'/></g>
<g id='boxc'><path d='M-25 -36V-45H-16M16 -45H25V-36M25 -3V6H16M-16 6H-25V-3' fill='none' stroke='#22d3ee' stroke-width='2'/><path d='M-6 -20H6M0 -26V-14' stroke='#22d3ee' stroke-width='1.2' opacity='.8'/></g>
<g id='boxr'><path d='M-25 -36V-45H-16M16 -45H25V-36M25 -3V6H16M-16 6H-25V-3' fill='none' stroke='#fb7185' stroke-width='2.4'/><path d='M-8 -20H8M0 -28V-12' stroke='#fb7185' stroke-width='1.4'/></g>
<g id='rays'><circle r='11' fill='#fb7185' opacity='.35'/><circle r='5' fill='#fff' opacity='.95'/><path d='M0 -7V-15M0 7V15M-7 0H-15M7 0H15M5 -5L11 -11M-5 -5L-11 -11M5 5L11 11M-5 5L-11 11' stroke='#fde68a' stroke-width='2' stroke-linecap='round'/></g>
<g id='cl'><ellipse cx='0' cy='0' rx='54' ry='8'/><ellipse cx='-22' cy='-6' rx='28' ry='7'/><ellipse cx='20' cy='-8' rx='24' ry='6'/></g>
<g id='clouds' fill='#c7b8f0' opacity='.09'><use href='#cl' x='120' y='150'/><use href='#cl' x='430' y='122'/><use href='#cl' x='720' y='168'/></g>
<path id='m1' d='M0 232L60 192L120 216L200 160L290 206L360 176L450 222L540 170L620 212L720 166L800 206L860 232V332H0Z'/>
<path id='m1r' d='M0 232L60 192L120 216L200 160L290 206L360 176L450 222L540 170L620 212L720 166L800 206L860 232' fill='none'/>
<path id='m2' d='M0 252Q90 208 190 240T380 234T570 242T760 228T860 252V332H0Z'/>
<path id='m3' d='M0 272Q110 250 220 268T440 264T660 270T860 272V332H0Z'/>
<path id='m3r' d='M0 282Q110 262 220 278T440 274T660 280T860 282M0 294Q110 274 220 290T440 286T660 292T860 294' fill='none'/>
<g id='vil' fill='#fde68a'><circle cx='90' cy='294' r='1.3'/><circle cx='97' cy='296' r='1'/><circle cx='210' cy='288' r='1.2'/><circle cx='330' cy='292' r='1.3'/><circle cx='338' cy='294' r='1'/><circle cx='480' cy='296' r='1.2'/><circle cx='555' cy='293' r='1.3'/><circle cx='640' cy='297' r='1'/><circle cx='732' cy='289' r='1.2'/><circle cx='790' cy='294' r='1.3'/></g>
<g id='ic-bat'><rect x='.8' y='2.8' width='8.8' height='6.4' rx='1.4'/><path d='M10.6 5v2'/><path d='M5.7 4.1L4.3 6.1H5.9L4.9 8'/></g>
<g id='ic-wifi'><path d='M1.2 4.4a6.4 6.4 0 0 1 9.6 0M3.1 6.4a3.8 3.8 0 0 1 5.8 0'/><path d='M6 8.7v.01' stroke-width='1.9'/></g>
<g id='ic-pin'><path d='M6 11s3.8-3.2 3.8-6.2A3.8 3.8 0 0 0 2.2 4.8C2.2 7.8 6 11 6 11z'/><circle cx='6' cy='4.8' r='1.3'/></g>
<g id='ic-speed'><path d='M1.8 9.2a5 5 0 1 1 8.4 0'/><path d='M6 7.2l2.2-2.6'/><path d='M6 7.2v.01' stroke-width='1.8'/></g>
<g id='ic-leaf'><path d='M2 10c0-4.4 2.8-7.8 8-8 .2 5.2-3.2 8-7.4 8'/><path d='M2 10l4.6-4.6'/></g>
<g id='ic-target'><circle cx='6' cy='6' r='4.6'/><circle cx='6' cy='6' r='1.5'/><path d='M6 .4v2M6 9.6v2M.4 6h2M9.6 6h2'/></g>
<g id='ic-chip'><rect x='3' y='3' width='6' height='6' rx='1'/><path d='M5 1v2M7 1v2M5 9v2M7 9v2M1 5h2M1 7h2M9 5h2M9 7h2'/></g>
<g id='ic-check'><path d='M2.4 6.3l2.5 2.5 4.7-5'/></g>
<g id='ic-cam'><rect x='.8' y='3' width='7.2' height='6' rx='1.2'/><path d='M8 5.2l3.2-1.5v4.6L8 6.8'/></g>
<g id='ic-globe'><circle cx='6' cy='6' r='5'/><ellipse cx='6' cy='6' rx='2.2' ry='5'/><path d='M1 6h10'/></g>
<g id='ic-bolt'><path d='M6.8 1L3 6.6h2.6L5.2 11 9 5.4H6.4z'/></g>
<g id='ic-list'><path d='M3.8 3h7M3.8 6h7M3.8 9h7M1 3h.01M1 6h.01M1 9h.01' stroke-width='1.4'/></g>
""".replace('%SP%', spokes())

# ---------- scene ----------
sc = []
add = sc.append

# sky
add("<rect width='860' height='420' fill='url(#sky)'/>")
stars = [(40,70,1.2,0),(96,120,1,.6),(150,90,1.4,1.2),(240,66,1,1.8),(300,104,1.2,.3),(352,74,1.5,2.2),(410,98,1,.9),(470,64,1.2,1.5),(520,92,1,2.6),(580,68,1.3,.4),(650,84,1,1.1),(700,70,1.2,2),(760,98,1,.2),(820,72,1.4,1.7),(60,160,1,1.4),(130,196,1.2,.8),(210,150,1,2.4),(330,168,1.2,.1),(430,150,1,1.9),(540,170,1.3,.7),(620,150,1,2.9),(690,190,1.2,1.3),(790,176,1,.5),(845,130,1.2,2.1)]
add("<g fill='#e5e7eb'>" + ''.join("<circle class='st' cx='%d' cy='%d' r='%s' style='--d:%ss'/>" % s for s in stars) + "</g>")
add("<g stroke='#e5e7eb' stroke-width='1' stroke-linecap='round' fill='none'><path class='st' d='M260 124V132M256 128H264' style='--d:.5s'/><path class='st' d='M505 118V126M501 122H509' style='--d:1.6s'/><path class='st' d='M722 146V154M718 150H726' style='--d:2.3s'/></g>")
add("<rect y='150' width='860' height='190' fill='url(#hz)'/>")
add("<g class='au1'><path d='M-60 140C100 80 250 160 420 110S720 80 920 130V180C730 140 560 200 400 160S110 200 -60 180Z' fill='url(#aur)'/></g>")
add("<g class='au2'><path d='M-60 180C120 130 280 200 440 160S740 130 920 170V215C740 180 580 235 420 205S130 240 -60 218Z' fill='url(#aur)'/></g>")
add("<circle cx='650' cy='118' r='52' fill='url(#moonGlow)'/><path d='M650 98A20 20 0 0 0 650 138A11 20 0 0 1 650 98Z' fill='#fde68a'/>")
add("<g class='sl' style='animation-duration:107s'><use href='#clouds'/><use href='#clouds' x='860'/></g>")
# landscape
add("<g transform='translate(0 40)'><g class='sl' style='animation-duration:172s'><use href='#m1' fill='#1b2650'/><use href='#m1r' stroke='#7c8fe0' stroke-opacity='.45'/><use href='#m1' x='860' fill='#1b2650'/><use href='#m1r' x='860' stroke='#7c8fe0' stroke-opacity='.45'/></g></g>")
add("<rect y='230' width='860' height='90' fill='url(#fog)'><animate attributeName='opacity' values='.6;1;.6' dur='9s' repeatCount='indefinite'/></rect>")
add("<g transform='translate(0 38)'><g class='sl' style='animation-duration:72s'><use href='#m2' fill='#141d3f'/><use href='#m2' x='860' fill='#141d3f'/></g></g>")
add("<g transform='translate(0 38)'><g class='sl' style='animation-duration:72s'><use href='#vil' class='st'/><use href='#vil' x='860' class='st' style='--d:1.2s'/></g></g>")
add("<g transform='translate(0 36)'><g class='sl' style='animation-duration:31s'><use href='#m3' fill='#0f2433'/><use href='#m3r' stroke='#1e6b46' stroke-opacity='.65'/><use href='#m3' x='860' fill='#0f2433'/><use href='#m3r' x='860' stroke='#1e6b46' stroke-opacity='.65'/></g></g>")
add("<rect y='306' width='860' height='30' fill='#0a1a12'/>")
add("<g class='s54'><rect x='0' y='295' width='960' height='40' fill='url(#tea)'/></g>")
add("<rect y='%d' width='860' height='%d' fill='url(#soil)'/>" % (GY, H - GY))
add("<g class='s120'><rect x='0' y='%d' width='1000' height='30' fill='url(#sA)'/></g>" % GY)
add("<g class='s105'><rect x='0' y='%d' width='1000' height='30' fill='url(#sB)'/></g>" % (GY + 30))
add("<g class='s210'><rect x='0' y='%d' width='1100' height='%d' fill='url(#sC)'/></g>" % (GY + 60, H - GY - 60))
add("<path d='M0 %s H860' stroke='#4ade80' stroke-opacity='.45'/>" % (GY + .5))

# weeds (plants)
for i in range(N):
    sft = f(-SH[i])
    add("<g transform='translate(0 %d)'><g class='wk' style='--s:%ss'><g transform='scale(1.5)'><g class='pl' style='--s:%ss'><use href='#plant'/></g></g></g></g>" % (GY, sft, sft))

# ---------- rover ----------
r = []
ra = r.append
ra("<ellipse cx='85' cy='2' rx='96' ry='6' fill='#000' opacity='.55'/>")
ra("<ellipse class='ug' cx='85' cy='-1' rx='86' ry='4' fill='#22d3ee'/>")
ra("<ellipse cx='235' cy='3' rx='90' ry='7' fill='#fef3c7' opacity='.08'/>")
ra("<polygon points='163,-124 250,0 330,0' fill='url(#wedge)'/>")
ra("<path class='march' d='M163 -124L250 0M163 -124L330 0' fill='none' stroke='#67e8f9' stroke-opacity='.55' stroke-width='1'/>")
ra("<g transform='translate(163 -124)'><g class='scan'><path d='M87 124H167' fill='none' stroke='#a5f3fc' stroke-width='2' stroke-linecap='round' vector-effect='non-scaling-stroke'/></g></g>")
ra("<polygon class='hb' points='160,-67 320,-36 320,0 160,-60' fill='url(#beamL)'/>")
ra("<g opacity='.55'><g transform='translate(31 -14) scale(.92)'><g class='spin'><use href='#wheel'/></g></g><g transform='translate(94 -14) scale(.92)'><g class='spin'><use href='#wheel'/></g></g><g transform='translate(157 -14) scale(.92)'><g class='spin'><use href='#wheel'/></g></g></g>")
ra("<g fill='none' stroke-linecap='round' stroke-linejoin='round'><path d='M22 -15L50 -34L85 -15M50 -34L60 -52M60 -52L112 -44L148 -15' stroke='#0b1220' stroke-width='7.5'/><path d='M22 -15L50 -34L85 -15M50 -34L60 -52M60 -52L112 -44L148 -15' stroke='#aab6c8' stroke-width='3.6'/><path d='M22 -15L50 -34L85 -15M50 -34L60 -52M60 -52L112 -44L148 -15' stroke='#fff' stroke-opacity='.25' stroke-width='1' transform='translate(0 -1)'/></g>")
ra("<path d='M96 -30l4 -5l-6 -3l6 -3l-6 -3l4 -5' fill='none' stroke='#64748b' stroke-width='1.4' stroke-linejoin='round'/>")
ra("<g fill='#1e293b' stroke='#94a3b8' stroke-width='1.4'><circle cx='50' cy='-34' r='3.6'/><circle cx='60' cy='-52' r='3.6'/><circle cx='112' cy='-44' r='3.6'/></g><g fill='#22d3ee'><circle cx='50' cy='-34' r='1'/><circle cx='60' cy='-52' r='1'/><circle cx='112' cy='-44' r='1'/></g>")
for cx in (22, 85, 148):
    ra("<g transform='translate(%d -15)'><g class='spin'><use href='#wheel'/></g><path d='M-10.5 -10.5A14.8 14.8 0 0 1 4 -14.3' fill='none' stroke='#fff' stroke-opacity='.18' stroke-width='1.6' stroke-linecap='round'/></g>" % cx)
ra("<g fill='none' stroke='#5b6b85' stroke-width='2.6' stroke-linecap='round'><path d='M3 -15A19 19 0 0 1 41 -15'/><path d='M66 -15A19 19 0 0 1 104 -15'/><path d='M129 -15A19 19 0 0 1 167 -15'/></g>")
# body group
ra("<g class='bob'>")
ra("<g class='probe'><rect x='2' y='-62' width='11' height='8' rx='2' fill='#1e293b' stroke='#22c55e'/><circle class='blink' cx='7.5' cy='-58' r='1.3' fill='#4ade80'/><rect x='6' y='-54' width='3' height='42' fill='#aab6c8'/><polygon points='6,-12 9,-12 7.5,-4' fill='#e2e8f0'/></g>")
ra("<rect x='34' y='-53' width='96' height='7' rx='2' fill='#0b1220' stroke='#1e293b'/>")
ra("<rect x='12' y='-88' width='146' height='38' rx='7' fill='url(#steel)' stroke='#64748b' stroke-width='1.1'/>")
ra("<path d='M16 -87H154' stroke='#67e8f9' stroke-opacity='.35' stroke-width='1'/>")
ra("<rect x='15' y='-84' width='140' height='5' rx='2.5' fill='#fff' opacity='.07'/>")
ra("<path d='M96 -86V-52' stroke='#0b1220' stroke-width='1.2'/><path d='M97.2 -86V-52' stroke='#fff' stroke-opacity='.08' stroke-width='.8'/>")
ra("<rect x='22' y='-55' width='126' height='2' rx='1' fill='url(#acc)'/>")
ra("<g fill='#7b8aa3'><circle cx='20' cy='-80' r='1.4'/><circle cx='150' cy='-80' r='1.4'/><circle cx='20' cy='-56' r='1.4'/><circle cx='150' cy='-56' r='1.4'/></g>")
ra("<g filter='url(#glow)'><circle class='led' cx='26' cy='-82' r='1.8' fill='#4ade80'/><circle class='led' cx='34' cy='-82' r='1.8' fill='#4ade80' style='--d:.25s'/><circle class='led' cx='42' cy='-82' r='1.8' fill='#fbbf24' style='--d:.5s'/><circle class='led' cx='50' cy='-82' r='1.8' fill='#22d3ee' style='--d:.75s'/><circle class='led' cx='58' cy='-82' r='1.8' fill='#a78bfa' style='--d:1s'/></g>")
ra("<text x='22' y='-65.5' font-size='12' font-weight='700' fill='#4ade80' letter-spacing='.4'>tanmoy-bot</text>")
ra("<text x='23' y='-58.4' font-size='5' fill='#9fb0c7' letter-spacing='1'>AWIR-01 \u00b7 AUTONOMOUS</text>")
ra("<rect x='100' y='-84' width='34' height='22' rx='3' fill='#03141c' stroke='#155e75'/><rect x='101' y='-83' width='32' height='20' rx='2.4' fill='url(#scl)'/><text class='blink' x='104' y='-76.5' font-size='6' font-weight='700' fill='#22d3ee'>SCAN</text><path class='hb' d='M103 -67l4 -3l3 5l4 -7l4 6l4 -3l4 4l4 -5' fill='none' stroke='#4ade80' stroke-width='1'/>")
ra("<circle cx='146' cy='-71' r='8.5' fill='#0b1220' stroke='#4ade80' stroke-width='1.4'/><g transform='translate(140.6 -76.4) scale(.9)' fill='none' stroke='#4ade80' stroke-width='1.1' stroke-linecap='round' stroke-linejoin='round'><use href='#ic-leaf'/></g>")
# solar
ra("<rect x='22' y='-94' width='104' height='6' rx='1.5' fill='#0f172a' stroke='#475569'/>")
ra("<g stroke='#0b1220' stroke-width='1.2'><path d='M30 -92V-88M44 -92V-88M110 -92V-88M122 -92V-88'/></g>")
ra("<polygon points='28,-94 124,-94 132,-106 36,-106' fill='url(#solar)' stroke='#60a5fa' stroke-width='1'/>")
ra("<g stroke='#93c5fd' stroke-width='.7' opacity='.75'><path d='M44 -94L52 -106M60 -94L68 -106M76 -94L84 -106M92 -94L100 -106M108 -94L116 -106M32 -100H128'/></g>")
ra("<g clip-path='url(#sol)'><rect class='glint' x='20' y='-110' width='12' height='20' fill='#fff' opacity='.45'/></g>")
# mast, lidar, cam
ra("<rect x='138' y='-134' width='4' height='46' fill='#64748b'/><rect x='132' y='-90' width='16' height='4' rx='1' fill='#475569'/>")
ra("<ellipse class='ping' cx='140' cy='-141' rx='14' ry='3.5' fill='none' stroke='#22d3ee' stroke-width='1.2'/><ellipse class='ping' cx='140' cy='-141' rx='14' ry='3.5' fill='none' stroke='#22d3ee' stroke-width='1.2' style='--d:.9s'/>")
ra("<rect x='130' y='-146' width='20' height='10' rx='3' fill='#1e293b' stroke='#22d3ee'/><ellipse cx='140' cy='-146' rx='10' ry='3' fill='#475569'/><rect x='131' y='-145' width='18' height='2' rx='1' fill='#fff' opacity='.1'/>")
ra("<g class='lid'><rect x='139' y='-145' width='2' height='7' rx='1' fill='#a5f3fc'/></g>")
ra("<g transform='translate(140 -124)'><g class='gim'><path d='M0 0H6' stroke='#94a3b8' stroke-width='2'/><rect x='6' y='-6' width='18' height='11' rx='2' fill='#1e293b' stroke='#c084fc'/><circle cx='23' cy='-.5' r='4.2' fill='url(#lens)' stroke='#d8b4fe'/><circle cx='21.8' cy='-1.8' r='1.1' fill='#fff' opacity='.9'/><circle cx='23' cy='-.5' r='9' fill='url(#cbloom)' class='hb'/><circle class='blink' cx='9' cy='-3' r='1.1' fill='#ef4444'/></g></g>")
# antenna
ra("<g class='sway'><rect x='25' y='-140' width='2.5' height='52' fill='#8693a8'/><circle class='blink' cx='26.2' cy='-142' r='2.8' fill='#ef4444'/><g fill='none' stroke='#67e8f9' stroke-width='1.7' stroke-linecap='round'><path class='arc' d='M20.34 -147.66A8 8 0 0 1 31.66 -147.66'/><path class='arc' d='M16.1 -151.9A14 14 0 0 1 35.9 -151.9' style='--d:.25s'/><path class='arc' d='M11.86 -156.14A20 20 0 0 1 40.14 -156.14' style='--d:.5s'/></g></g>")
ra("<rect x='39' y='-112' width='2' height='12' fill='#8693a8'/><circle class='led' cx='40' cy='-113' r='1.6' fill='#fbbf24'/>")
# front
ra("<rect x='157' y='-60' width='7' height='15' rx='2' fill='url(#haz)' stroke='#0b1220' stroke-width='.8'/><rect x='156' y='-72' width='6' height='9' rx='2' fill='#fef9c3'/><circle class='hb' cx='162' cy='-67' r='16' fill='url(#bloom)'/>")
# arm
ra("<g fill='none' stroke-linecap='round' stroke-linejoin='round'><path d='M150 -46L170 -54L186 -44' stroke='#0b1220' stroke-width='7.5'/><path d='M150 -46L170 -54L186 -44' stroke='#aab6c8' stroke-width='4'/></g>")
ra("<g fill='#1e293b' stroke='#94a3b8' stroke-width='1.4'><circle cx='150' cy='-46' r='5.5'/><circle cx='170' cy='-54' r='4'/></g><g fill='#22d3ee'><circle cx='150' cy='-46' r='1.4'/><circle cx='170' cy='-54' r='1.2'/></g>")
ra("<g transform='translate(186 -44)'><circle r='4.5' fill='#0f172a' stroke='#f43f5e' stroke-width='1.5'/><rect x='-3' y='2' width='6' height='7' rx='1.5' fill='#0f172a' stroke='#f43f5e'/><circle class='fire' cy='9' r='4' fill='#fb7185' filter='url(#glow)'/><circle cy='9' r='1.4' fill='#fecdd3'/></g>")
ra("</g>")
# laser
ra("<g transform='translate(186 -35)'><g class='laser'><line x1='0' y1='0' x2='0' y2='56' stroke='#fb7185' stroke-width='7' stroke-linecap='round' opacity='.5' vector-effect='non-scaling-stroke' filter='url(#glow)'/><line x1='0' y1='0' x2='0' y2='56' stroke='#fff' stroke-width='1.8' stroke-linecap='round' vector-effect='non-scaling-stroke'/></g></g>")
add("<g transform='translate(%d %d) scale(%s)'>" % (RX, GY, S) + ''.join(r) + "</g>")

# detection overlays
for i in range(N):
    sft = f(-SH[i])
    st = "style='--s:%ss'" % sft
    add("<g transform='translate(0 %d)'><g class='wk' %s><g transform='scale(1.5)'>"
        "<g class='bx' %s><g class='cy' %s><use href='#boxc'/><circle class='ring' cx='0' cy='-20' r='11' fill='none' stroke='#22d3ee' stroke-width='1.2' stroke-dasharray='3 3'/>"
        "<rect x='-25' y='-64' width='66' height='14' rx='4' fill='#22d3ee'/><text x='-20' y='-54.5' font-size='8' font-weight='700' fill='#031318'>WEED %s</text>"
        "<rect x='-25' y='-47.5' width='66' height='2' rx='1' fill='#22d3ee' opacity='.35'/><rect x='-25' y='-47.5' width='%s' height='2' rx='1' fill='#a5f3fc'/></g>"
        "<g class='rd' %s><use href='#boxr'/><rect x='-25' y='-64' width='66' height='14' rx='4' fill='#fb7185'/><text x='-20' y='-54.5' font-size='8' font-weight='700' fill='#2a0309'>LOCK \u25b8 FIRE</text></g></g>"
        "<g transform='translate(0 -18)'><g class='spk' %s><g class='fl'><use href='#rays'/></g></g></g>"
        "<text class='plus' x='-8' y='-32' font-size='13' font-weight='700' fill='#4ade80' %s>+1</text></g></g></g>"
        % (GY, st, st, st, CONF[i], f(66 * float(CONF[i])), st, st, st))

# fireflies
ffs = [(70,350,10,-8,5),(180,372,-12,-6,6.5),(262,392,14,-10,4.5),(420,360,-10,-8,7),(560,388,12,-6,5.5),(700,356,-14,-9,6),(790,380,10,-7,4.8),(120,404,-9,-6,6.2)]
add(''.join("<g class='ff' style='--x:%dpx;--y:%dpx;--t:%ss'><circle cx='%d' cy='%d' r='6' fill='url(#ffg)'/></g>" % (x, y, t, cx, cy) for (cx, cy, x, y, t) in ffs))

# ---------- HUD: mission ----------
h = []
ha = h.append
ha(card(16, 60, 214, 140))
ha(tile(26, 68, '#4ade80', 'target'))
ha("<text x='54' y='81' font-size='10' font-weight='700' fill='#e2e8f0' letter-spacing='1.5'>MISSION</text><text x='54' y='90' font-size='6.5' fill='#7f93ad' letter-spacing='.6'>FIELD SWEEP \u00b7 BARAK VALLEY</text>")
ha("<rect x='160' y='70' width='60' height='16' rx='8' fill='#4ade80' fill-opacity='.14' stroke='#4ade80' stroke-opacity='.6'/><circle class='pp' cx='171' cy='78' r='3' fill='#4ade80'/><text x='178' y='81.2' font-size='7.5' font-weight='700' fill='#86efac' letter-spacing='1'>AUTO</text>")
ha(tile(26, 98, '#a3e635', 'leaf'))
ha("<text x='54' y='108' font-size='7.5' fill='#94a3b8' letter-spacing='.8'>WEEDS NEUTRALISED</text>")
ha("<g font-size='28' font-weight='700' fill='#4ade80'>" + ''.join("<text class='cn c%d' x='54' y='134'>%d/%d</text>" % (k, k, N) for k in range(N + 1)) + "</g>")
ha("<text x='160' y='134' font-size='7' fill='#7f93ad' letter-spacing='.6'>TARGETS</text>")
for k in range(N):
    ha("<rect x='%d' y='142' width='34' height='5' rx='2.5' fill='#1f2a3d'/><rect class='sg s%d' x='%d' y='142' width='34' height='5' rx='2.5' fill='url(#acc)' style='transform:scaleX(0)'/>" % (26 + k * 38.5, k, 26 + k * 38.5))
stats = [('#4ade80', 'bat', '87%', 'BATTERY'), ('#67e8f9', 'wifi', 'LoRa', 'LINK OK'), ('#fbbf24', 'pin', '3D', 'GPS FIX'), ('#c084fc', 'speed', '1.0', 'm/s')]
for k, (c, ic, v, lab) in enumerate(stats):
    x = 26 + k * 50
    ha(tile(x, 154, c, ic, w=20))
    ha("<text x='%d' y='165' font-size='9.5' font-weight='700' fill='#f1f5f9'>%s</text><text x='%d' y='173' font-size='5.8' fill='#7f93ad' letter-spacing='.5'>%s</text>" % (x + 24, v, x + 24, lab))
ha(tile(26, 177, '#f472b6', 'chip', w=16))
ha("<text x='47' y='188.5' font-size='8' font-weight='700' fill='#e2e8f0'>CV \u00b7 31 FPS</text>")
ha("<path class='sparkline' d='M118 188l5 -4l5 3l5 -6l5 7l5 -5l5 4l5 -7l5 6l5 -3l5 3l5 -5l5 4l5 -2' fill='none' stroke='#f472b6' stroke-width='1.3' stroke-linecap='round' stroke-linejoin='round'/>")
add(''.join(h))

# ---------- HUD: radar ----------
rd = []
rda = rd.append
rda(card(738, 60, 106, 140))
rda(tile(746, 67, '#4ade80', 'chip', w=18))
rda("<text x='770' y='79' font-size='9' font-weight='700' fill='#e2e8f0' letter-spacing='1'>LiDAR</text>")
rda("<g fill='none' stroke='#1f4a35' stroke-width='1'><circle cx='791' cy='134' r='13'/><circle cx='791' cy='134' r='26'/><circle cx='791' cy='134' r='40'/><path d='M751 134H831M791 94V174'/></g>")
rda("<g stroke='#2f6f4f' stroke-width='1'>" + ''.join("<path d='M%s %sL%s %s'/>" % (f(791 + 40 * math.sin(math.radians(a))), f(134 - 40 * math.cos(math.radians(a))), f(791 + 44 * math.sin(math.radians(a))), f(134 - 44 * math.cos(math.radians(a)))) for a in range(0, 360, 30)) + "</g>")
rda("<text x='788.5' y='91' font-size='6' fill='#4ade80'>N</text>")
rda("<g><path d='M791 134L791 94A40 40 0 0 1 816.7 103.2Z' fill='#22c55e' opacity='.24'/><line x1='791' y1='134' x2='791' y2='94' stroke='#4ade80' stroke-width='1.6'/><animateTransform attributeName='transform' type='rotate' from='0 791 134' to='360 791 134' dur='4s' repeatCount='indefinite'/></g>")
rda("<circle class='blip' cx='812' cy='116' r='2.6' fill='#fb7185'/><circle class='blip' cx='770' cy='148' r='2.6' fill='#22d3ee' style='--d:1.1s'/><circle class='blip' cx='804' cy='152' r='2.6' fill='#fbbf24' style='--d:2s'/>")
rda("<text x='750' y='190' font-size='7' fill='#7f93ad' letter-spacing='.5'>RANGE 12 m \u00b7 360\u00b0</text>")
add(''.join(rd))

# ---------- HUD: event log ----------
lg = []
la = lg.append
la(card(16, 296, 214, 112))
la(tile(24, 303, '#67e8f9', 'list', w=18))
la("<text x='48' y='315' font-size='9' font-weight='700' fill='#e2e8f0' letter-spacing='1.4'>EVENT LOG</text>")
la("<circle class='pp' cx='214' cy='311' r='3' fill='#f472b6'/>")
for k in range(N):
    y = 332 + k * 14
    la("<g class='lg l%d'><circle cx='30' cy='%d' r='5' fill='#4ade80' fill-opacity='.18' stroke='#4ade80' stroke-opacity='.7'/><g transform='translate(25 %s)' fill='none' stroke='#86efac' stroke-width='1.3' stroke-linecap='round' stroke-linejoin='round'><use href='#ic-check'/></g>"
       "<text x='40' y='%d' font-size='8' fill='#e2e8f0'>WEED #%d neutralised</text><text x='140' y='%d' font-size='8' fill='#4ade80'>%s</text><text x='178' y='%d' font-size='7.5' fill='#7f93ad'>%s</text></g>" % (k, y - 2.5, f(y - 8.5), y, k + 1, y, CONF[k], y, STAMP[k]))
add(''.join(lg))

# ---------- HUD: camera PiP ----------
pp = []
pa = pp.append
pa(card(640, 296, 204, 112))
pa(tile(648, 303, '#c084fc', 'cam', w=18))
pa("<text x='672' y='315' font-size='9' font-weight='700' fill='#e2e8f0' letter-spacing='1.2'>CAM-01 \u00b7 RGB</text>")
pa("<circle class='pp' cx='828' cy='311' r='3' fill='#ef4444'/><text x='808' y='314' font-size='7' font-weight='700' fill='#fca5a5'>REC</text>")
pa("<g transform='translate(650 324)'><g clip-path='url(#pip)'><rect width='184' height='76' fill='url(#pipbg)'/><path d='M0 36L22 30L46 38L78 26L112 36L146 28L184 38V58H0Z' fill='#0d2a1c'/><rect y='56' width='184' height='20' fill='#0a1c12'/><path d='M0 56.5H184' stroke='#4ade80' stroke-opacity='.4'/><path d='M0 64H184M0 71H184' stroke='#2f7a44' stroke-opacity='.25'/><rect width='184' height='76' fill='url(#scl)'/>"
          "<g transform='translate(0 58)'><g class='pipw'><g transform='scale(1.15)'><g class='pipp'><use href='#plant'/></g></g><g class='pipb'><g class='pipc'><path d='M-24 -42V-52H-15M15 -52H24V-42M24 -3V6H15M-15 6H-24V-3' fill='none' stroke='#22d3ee' stroke-width='1.6'/></g><g class='pipr'><path d='M-24 -42V-52H-15M15 -52H24V-42M24 -3V6H15M-15 6H-24V-3' fill='none' stroke='#fb7185' stroke-width='2'/></g></g></g></g>"
          "<g transform='translate(62 40)'><circle class='ring' r='14' fill='none' stroke='#67e8f9' stroke-width='1' stroke-dasharray='3 3' stroke-opacity='.8'/><path d='M-20 0H-8M8 0H20M0 -20V-8M0 8V20' stroke='#67e8f9' stroke-width='1' stroke-opacity='.8'/></g>"
          "<g transform='translate(62 48)'><g class='pipf'><use href='#rays'/></g></g>"
          "<text x='6' y='11' font-size='6' fill='#86efac' fill-opacity='.9'>1080p \u00b7 31fps</text><text x='178' y='71' font-size='6' text-anchor='end' fill='#86efac' fill-opacity='.9'>f/2.0 \u00b7 ISO 400</text>"
          "<path d='M4 4H12M4 4V12M180 4H172M180 4V12M4 72H12M4 72V64M180 72H172M180 72V64' stroke='#fff' stroke-opacity='.35' fill='none'/></g></g>")
pa("<text x='650' y='403' font-size='6.8' fill='#7f93ad' letter-spacing='.5'>YOLO weed-v3 \u00b7 conf \u2265 0.90 \u00b7 edge inference</text>")
add(''.join(pp))

# ---------- top bar ----------
add("<rect width='860' height='50' fill='#0a101c'/><rect y='49' width='860' height='1' fill='url(#bord)' opacity='.6'/>")
add("<circle cx='22' cy='25' r='6' fill='#ff5f57'/><circle cx='42' cy='25' r='6' fill='#febc2e'/><circle cx='62' cy='25' r='6' fill='#28c840'/>")
add("<text x='86' y='29' font-size='12' fill='#4ade80'>tanmoy-bot://autonomous-weed-interception</text>")
add("<rect x='392' y='15' width='54' height='20' rx='10' fill='#ef4444' fill-opacity='.14' stroke='#ef4444' stroke-opacity='.6'/><circle class='pp' cx='405' cy='25' r='3.6' fill='#ef4444'/><text x='413' y='28.6' font-size='9' font-weight='700' fill='#fca5a5' letter-spacing='1.2'>LIVE</text>")
add(tile(456, 14, '#67e8f9', 'wifi', w=22) + tile(482, 14, '#fbbf24', 'pin', w=22) + tile(508, 14, '#4ade80', 'bolt', w=22))
add("<g class='pp' filter='url(#glow)'><rect x='540' y='11' width='306' height='28' rx='14' fill='url(#cta)'/></g>")
add("<g clip-path='url(#pill)'><rect class='shine' x='520' y='6' width='26' height='38' fill='#fff' opacity='.55'/></g>")
add("<g transform='translate(547 17)' fill='none' stroke='#04130a' stroke-width='1.5' stroke-linecap='round'><use href='#ic-globe' transform='scale(1.3)'/></g>")
add("<text x='574' y='30' font-size='14' font-weight='700' fill='#04130a'>tanmoykanoo.netlify.app</text>")
add("<rect width='860' height='420' fill='url(#vig)'/>")

svg = ("<svg xmlns='http://www.w3.org/2000/svg' width='860' height='420' viewBox='0 0 860 420'>"
       "<title>tanmoy-bot autonomous weed interception rover</title>"
       "<defs>" + defs + "</defs><style>" + CSS + "</style>"
       "<g clip-path='url(#clip)'>" + '\n'.join(sc) + "</g>"
       "<rect x='.5' y='.5' width='859' height='419' rx='14' fill='none' stroke='#2a3a55'/></svg>")
out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'rover.svg')
os.makedirs(os.path.dirname(out_path), exist_ok=True)
open(out_path, 'w', encoding='utf-8').write(svg)
print(len(svg))

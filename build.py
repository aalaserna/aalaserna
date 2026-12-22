import os, json, math, random, urllib.request, urllib.parse
from html import escape
C=json.load(open('config.json', encoding='utf-8'))
NAME, ROLE = C['name'] or 'Your Name', C['headline']
USER = os.getenv('GITHUB_REPOSITORY_OWNER') or C['username'] or 'your-username'
R,K,B='#b3242b','#c49a6c','#7d8aa0'
F="Fredoka,sans-serif"
FONT="@font-face{font-family:Fredoka;font-weight:300 900;src:url(data:font/woff2;base64,"+open('fredoka.b64', encoding='ascii').read().strip()+") format('woff2')}"

def fetch():
    token,user=os.getenv('GITHUB_TOKEN'),os.getenv('GITHUB_REPOSITORY_OWNER')
    if not (token and user):  # sample numbers until the workflow runs
        random.seed(3)
        return dict(sample=True,days=[random.choice([0,0,1,2,4,7]) for _ in range(365)],followers=12,stars=34,langs=[('JavaScript',45),('Python',30),('HTML',15),('CSS',10)])
    q='''query($u:String!){user(login:$u){followers{totalCount}
    contributionsCollection{contributionCalendar{weeks{contributionDays{contributionCount}}}}
    repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:STARGAZERS,direction:DESC}){nodes{stargazerCount languages(first:10){edges{size node{name}}}}}}}'''
    req=urllib.request.Request('https://api.github.com/graphql',json.dumps({'query':q,'variables':{'u':user}}).encode(),{'Authorization':'bearer '+token})
    d=json.load(urllib.request.urlopen(req))['data']['user']
    sizes={}
    for r in d['repositories']['nodes']:
        for e in r['languages']['edges']: sizes[e['node']['name']]=sizes.get(e['node']['name'],0)+e['size']
    total=sum(sizes.values()) or 1
    return dict(sample=False,days=[x['contributionCount'] for w in d['contributionsCollection']['contributionCalendar']['weeks'] for x in w['contributionDays']],
        followers=d['followers']['totalCount'],stars=sum(r['stargazerCount'] for r in d['repositories']['nodes']),
        langs=[(n,round(s*100/total)) for n,s in sorted(sizes.items(),key=lambda i:-i[1])[:5]])

def text(x,y,s,z,c,a='middle'):
    return f'<text x="{x}" y="{y}" font-size="{z}" fill="{c}" text-anchor="{a}" font-family="{F}">{escape(str(s))}</text>'
def bow(x,y,c,s=1):
    return f'<g transform="translate({x} {y}) scale({s})" fill="{c}"><path d="M0 0C-18-22-42-18-38 0S-18 18 0 0C18-22 42-18 38 0S18 18 0 0ZM-4 4L-24 36L-12 32L-6 40L2 6ZM4 4L24 36L12 32L6 40L-2 6Z"/><circle r="8"/></g>'
def button(x,y,r=34):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{R}"/>'+''.join(f'<circle cx="{x+i*7}" cy="{y+j*7}" r="4" fill="#fff"/>' for i in(-1,1) for j in(-1,1))
def page(h,dark,body,label):
    bg,line=('#282a36','#8d9bb8') if dark else ('#f7f4ef',B)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {h}" role="img" aria-label="{label}"><defs><pattern id="g" width="32" height="32" patternUnits="userSpaceOnUse"><rect width="32" height="32" fill="{bg}"/><path d="M0 0H16V32H0ZM0 0H32V16H0Z" fill="{line}" opacity=".25"/></pattern></defs>'
      f'<rect width="1000" height="{h}" rx="22" fill="url(#g)" stroke="{R}" stroke-width="6"/>{body}</svg>')

d=fetch()
snap=C.get('snapshot')
if d['sample'] and snap:  # your totals; the day-by-day pattern is a placeholder
    days=[0]*365
    for i in range(snap['contributions']//4): days[i+i//4]=4
    d=dict(sample=True,days=days,followers=snap['followers'],stars=snap['stars'],langs=snap['langs'])
manual=[l.rsplit(' ',1) for l in C['shades'].splitlines() if l.strip()]
if manual: d['langs']=[(n,int(float(p.strip('%')))) for n,p in manual][:5]
days=d['days'][-365:]
if len(days)<365:
    days=[0]*(365-len(days))+days
best=run=0
for n in days:
    run=run+1 if n else 0; best=max(best,run)
def inside(x,y): return (x*x+y*y-1)**3-x*x*y**3<=0
step=.2
while True:
    pts=[(i*step,j*step) for i in range(-int(1.2/step),int(1.2/step)+1) for j in range(-int(1.3/step),int(1.3/step)+1) if inside(i*step,j*step)]
    if len(pts)>=len(days): break
    step*=.98
if len(pts)>365:
    pts=sorted(pts,key=lambda p:(p[1],p[0]))
    pts=[pts[round(i*(len(pts)-1)/364)] for i in range(365)]
else:
    pts=sorted(pts,key=lambda p:(p[1],p[0]))[:365]
assert len(pts)==365, "The diary heart must contain exactly 365 hearts"

def heartshape(x,y,s,c,extra=''):
    return f'<path transform="translate({x} {y}) scale({s})" d="M0 10C-22-4-14-24 0-12C14-24 22-4 0 10Z" fill="{c}" {extra}/>'
def star(x,y,r,c):
    p=' '.join(f'{x+(r if i%2==0 else r*.5)*math.sin(i*math.pi/5):.0f},{y-(r if i%2==0 else r*.5)*math.cos(i*math.pi/5):.0f}' for i in range(10))
    return f'<polygon points="{p}" fill="{c}" stroke="#fff" stroke-width="7" stroke-linejoin="round"/>'
def cat(x,y,s=1):
    return (f'<g class="c"><g transform="translate({x} {y}) scale({s})" stroke="#3a2222" stroke-width="3" stroke-linejoin="round"><path d="M-42 0L-40-52L-18-34Q0-42 18-34L40-52L42 0Q35 34 0 34T-42 0Z" fill="#f3d2a8"/>'
      '<path class="b" d="M-20-6v5M20-6v5" stroke-linecap="round" stroke-width="7"/><path d="M-8 9Q-4 15 0 9Q4 15 8 9M-30 8H-52M30 8H52" fill="none"/></g></g>')
STYLE='<style>.t{animation:t 2.4s ease-in-out infinite}@keyframes t{50%{opacity:.35}}.f{animation:f 4s ease-in-out infinite}@keyframes f{50%{translate:0 -7px}}.c{animation:c 1.6s ease-in-out infinite}@keyframes c{50%{translate:0 -10px}}.b{transform-box:fill-box;transform-origin:center;animation:b 3s infinite}@keyframes b{0%,90%,100%{scale:1 1}95%{scale:1 .1}}.w{animation:w 2.4s ease-in-out infinite}@keyframes w{50%{translate:0 -9px}}.n{animation:n 2.4s ease-in-out infinite}@keyframes n{50%{fill:#f28c9d}}.j{animation:j 1.4s ease-in-out infinite}@keyframes j{50%{translate:0 -8px}}@media(prefers-reduced-motion:reduce){.t,.f,.c,.b,.w,.n,.j{animation:none}}</style>'
def typed(name):
    W={' ': 241, '!': 242, '"': 378, '#': 730, '$': 450, '%': 794, '&': 702, "'": 189, '(': 364, ')': 364, '*': 477, '+': 506, ',': 224, '-': 411, '.': 217, '/': 498, '0': 572, '1': 383, '2': 577, '3': 572, '4': 549, '5': 501, '6': 526, '7': 533, '8': 547, '9': 526, ':': 225, ';': 218, '<': 560, '=': 452, '>': 560, '?': 481, '@': 839, 'A': 709, 'B': 619, 'C': 643, 'D': 667, 'E': 610, 'F': 619, 'G': 715, 'H': 662, 'I': 232, 'J': 536, 'K': 595, 'L': 565, 'M': 814, 'N': 683, 'O': 725, 'P': 597, 'Q': 792, 'R': 611, 'S': 546, 'T': 648, 'U': 688, 'V': 727, 'W': 953, 'X': 691, 'Y': 638, 'Z': 590, '[': 330, '\\': 500, ']': 330, '^': 496, '_': 783, '`': 410, 'a': 563, 'b': 563, 'c': 505, 'd': 565, 'e': 537, 'f': 405, 'g': 552, 'h': 554, 'i': 242, 'j': 236, 'k': 504, 'l': 301, 'm': 803, 'n': 563, 'o': 559, 'p': 552, 'q': 551, 'r': 423, 's': 458, 't': 411, 'u': 560, 'v': 564, 'w': 746, 'x': 523, 'y': 559, 'z': 540, '{': 361, '|': 206, '}': 361, '~': 555, '\xa0': 241, '¡': 243, '¢': 412, '£': 640, '¤': 642, '¥': 642, '¦': 204, '§': 531, '¨': 462, '©': 658, 'ª': 422, '«': 616, '¬': 498, '®': 658, '¯': 525, '°': 363, '±': 478, '²': 431, '³': 433, '´': 496, 'µ': 570, '¶': 545, '·': 207, '¸': 308, '¹': 305, 'º': 416, '»': 610, '¼': 745, '½': 762, '¾': 772, '¿': 475, 'À': 709, 'Á': 709, 'Â': 709, 'Ã': 709, 'Ä': 709, 'Å': 709, 'Æ': 1088, 'Ç': 643, 'È': 610, 'É': 610, 'Ê': 610, 'Ë': 610, 'Ì': 232, 'Í': 232, 'Î': 232, 'Ï': 232, 'Ð': 748, 'Ñ': 683, 'Ò': 725, 'Ó': 725, 'Ô': 725, 'Õ': 725, 'Ö': 725, '×': 474, 'Ø': 740, 'Ù': 688, 'Ú': 688, 'Û': 688, 'Ü': 688, 'Ý': 638, 'Þ': 602, 'ß': 587, 'à': 563, 'á': 563, 'â': 563, 'ã': 563, 'ä': 563, 'å': 563, 'æ': 859, 'ç': 496, 'è': 537, 'é': 537, 'ê': 537, 'ë': 537, 'ì': 225, 'í': 225, 'î': 225, 'ï': 225, 'ð': 569, 'ñ': 563, 'ò': 559, 'ó': 559, 'ô': 559, 'õ': 559, 'ö': 559, '÷': 467, 'ø': 559, 'ù': 560, 'ú': 560, 'û': 560, 'ü': 560, 'ý': 559, 'þ': 549, 'ÿ': 559}
    fs=min(88,int(900/max(len(name),1))); n=len(name)
    sp=fs*.12; adv=[W.get(c,600)*fs/1000+sp for c in name]; x0=500-(sum(adv)-sp)/2
    on=[.5+i*.16 for i in range(n)]; off=[on[-1]+3+(n-1-i)*.07 for i in range(n)]; T=off[0]+.6
    pc=lambda t:f'{t/T*100:.2f}%'
    css=''.join(f'.k{i}{{animation:k{i} {T:.2f}s step-end infinite}}@keyframes k{i}{{0%{{visibility:hidden}}{pc(on[i])}{{visibility:visible}}{pc(off[i])}{{visibility:hidden}}}}' for i in range(n))
    stops=[(0,0)]+[(on[i],sum(adv[:i+1])) for i in range(n)]+[(off[i],sum(adv[:i])) for i in reversed(range(n))]
    css+=f'.cur{{animation:cur {T:.2f}s step-end infinite}}@keyframes cur{{'+''.join(f'{pc(t)}{{translate:{x:.1f}px 0}}' for t,x in stops)+'}.bl{animation:bl .8s step-end infinite}@keyframes bl{50%{opacity:0}}'
    css+='@media(prefers-reduced-motion:reduce){[class^=k]{animation:none}.cur{display:none}}'
    letters=''.join(f'<tspan class="k{i}">{escape(c)}</tspan>' for i,c in enumerate(name))
    return (f'<style>{css}</style><text x="{x0:.1f}" y="210" xml:space="preserve" letter-spacing="{sp:.1f}" font-size="{fs}" font-weight="600" font-family="{F}" fill="{R}" stroke="#fffaf0" stroke-width="14" stroke-linejoin="round" paint-order="stroke">{letters}</text>'
      f'<g class="cur"><rect class="bl" x="{x0+4:.1f}" y="{210-fs*.75:.0f}" width="7" height="{fs*.9:.0f}" rx="3" fill="{R}" stroke="#fffaf0" stroke-width="2"/></g>')
for dark in(False,True):
    ink,paper=('#fbeae5','#46303a') if dark else ('#3a2222','#fffaf0')
    mode='dark' if dark else 'light'
    def save(name,svg): open(f'assets/{name}-{mode}.svg','w',encoding='utf-8').write(svg.replace('<defs>',STYLE.replace('<style>','<style>'+FONT)+'<defs>'))
    h=''.join(f'<circle cx="{i*40+20}" cy="12" r="22" fill="{R}"/><circle cx="{i*40+20}" cy="20" r="4" fill="#fff"/>' for i in range(25))
    h+=f'<path d="M40 55Q270 140 500 55Q730 140 960 55" fill="none" stroke="{K}" stroke-width="3"/>'
    for i in range(1,30):
        u=(i%15)/15; x=40+i*920/30; y=55+170*u*(1-u)
        h+=heartshape(round(x),round(y+12),.8,['#e58c9a','#f2c14e',B,R][i%4],f'class="t" style="animation-delay:{i%5*.4}s"')
    h+=bow(40,55,R,.6)+bow(500,55,R,.6)+bow(960,55,R,.6)
    for x in(50,810):
        h+=(f'<rect x="{x}" y="140" width="140" height="150" rx="6" fill="{"#242850" if dark else "#bfe0ee"}" stroke="#fffaf0" stroke-width="9"/><path d="M{x+70} 140v150M{x} 215h140" stroke="#fffaf0" stroke-width="6"/>'
          f'<path d="M{x} 140h55Q{x+45} 240 {x} 285ZM{x+140} 140h-55Q{x+95} 240 {x+140} 285Z" fill="{R}"/><rect x="{x-10}" y="125" width="160" height="24" rx="8" fill="{R}"/>')
    h+=f'<rect y="390" width="1000" height="90" fill="{K}" opacity=".55"/><ellipse cx="500" cy="440" rx="240" ry="24" fill="{R}" stroke="#fff" stroke-width="3" stroke-dasharray="10 8"/>'
    h+=typed(NAME)
    h+=f'<path d="M270 232H730L708 254L730 276H270L292 254Z" fill="{R}"/>{text(500,261,"HELLO, I AM @"+USER+(" · "+C["location"] if C["location"] else ""),19,"#fff")}'
    h+=f'<rect x="270" y="295" width="460" height="62" rx="31" fill="#fffaf0" stroke="#3a2222" stroke-width="3"/><path d="M485 356L500 376L515 356Z" fill="#fffaf0"/>{text(500,333,C['bubble'] or ROLE,min(21,int(820/max(len(C['bubble'] or ROLE),1))),'#3a2222')}'
    # teacup cat, camera, polaroid
    h+=cat(150,370,1.2)+f'<path d="M85 390H215Q205 455 150 455T85 390Z" fill="#fffaf0" stroke="{R}" stroke-width="5"/><path d="M213 400q40 0-8 35" fill="none" stroke="{R}" stroke-width="8"/>'+heartshape(150,425,1.4,R)
    h+=f'<g class="f"><rect x="450" y="392" width="100" height="62" rx="10" fill="#c9ccd3" stroke="#3a2222" stroke-width="3"/><circle cx="500" cy="423" r="23" fill="#3a2222" stroke="#fff" stroke-width="5"/><rect x="460" y="382" width="28" height="12" fill="{R}"/></g>'
    h+=f'<g transform="rotate(7 850 390)"><rect x="795" y="315" width="120" height="140" fill="#fffdf8" stroke="#3a2222" stroke-width="2"/><rect x="806" y="326" width="98" height="96" fill="#f3b6bd"/>{heartshape(855,386,1.8,R)}</g>{bow(855,315,B,.9)}'
    save('hero',page(480,dark,h,f'{escape(NAME)}: {escape(ROLE)}'))

    card='#3b2830' if dark else '#fffaf0'
    b=f'<rect x="25" y="75" width="950" height="510" rx="26" fill="{card}" stroke="{R}" stroke-width="5"/>'
    b+=''.join(f'<path d="M50 {y}q-45-18-42 10" fill="none" stroke="{K}" stroke-width="7" stroke-linecap="round"/>' for y in range(120,570,40))
    b+=text(85,135,"Dear diary,",44,R,"start")+text(85,165,"my year in hearts and stickers",19,ink,"start")+cat(875,62,.9)+text(810,62,C['cat']+' was here',17,R,'end')
    b+=''.join(heartshape(470+i*34,115-(i%2)*18,.6,'#e58c9a') for i in range(9))
    top=max(days) or 1
    hs=''.join(f'<text x="{240+x*115:.1f}" y="{350-y*105:.1f}" font-size="11" text-anchor="middle" fill="{R if n else K}" opacity="{.45+.55*n/top if n else .35:.2f}">♥</text>' for (x,y),n in zip(pts,days))
    b+=f'<g transform="rotate(-4 240 360)"><rect x="80" y="190" width="320" height="350" fill="#fffdf8" stroke="#3a2222" stroke-width="2"/><rect x="95" y="205" width="290" height="260" fill="#f6e3df"/>{hs}{text(240,498,"my year in ♡",26,"#3a2222")}{text(240,524,f"{sum(days):,} contributions",17,R)}<rect x="180" y="176" width="120" height="32" fill="#e58c9a" opacity=".75"/></g>'
    b+=heartshape(500,260,5.2,'#f5b8c0','stroke="#fff" stroke-width="1.5"')+star(625,240,78,'#f8dc8b')
    b+=f'<circle cx="750" cy="235" r="62" fill="#c5d3ea" stroke="#fff" stroke-width="7"/>'
    b+=''.join(f'<circle cx="{875+48*math.cos(i*math.pi/4):.0f}" cy="{235+48*math.sin(i*math.pi/4):.0f}" r="25" fill="#cbe8d5"/>' for i in range(8))+'<circle cx="875" cy="235" r="52" fill="#cbe8d5"/>'
    for x,v,l in((500,sum(days),'commits & more'),(625,best,'day streak'),(750,d['followers'],'followers'),(875,d['stars'],'stars')):
        b+=text(x,236,f'{v:,}',28,'#3a2222')+text(x,258,l,12,'#3a2222')
    b+=text(450,352,"favorite flavors ♡",21,ink,"start")
    for i,(n,p) in enumerate(d['langs']):
        x=455+i*104; fill=max(8,int(p*.9))
        b+=(f'<rect x="{x}" y="385" width="80" height="115" rx="20" fill="#ffffff" fill-opacity=".25"/><rect x="{x+5}" y="{495-fill}" width="70" height="{fill}" rx="10" fill="{[R,"#e58c9a","#f2c14e",B,K][i]}"/>'
            f'<rect x="{x}" y="385" width="80" height="115" rx="20" fill="none" stroke="{ink}" stroke-width="3"/><rect x="{x+10}" y="366" width="60" height="22" rx="5" fill="{R}"/>{bow(x+40,390,"#f5b8c0",.35)}{text(x+40,530,n,12,ink)}{text(x+40,552,f"{p}%",15,R)}')
    if d['sample']: b+=text(500,575,'snapshot totals; heart pattern is a placeholder until the action runs' if snap else 'sample numbers, not real stats yet',13,ink)
    save('diary',page(610,dark,b,f'Diary: {sum(days)} contributions, {best}-day streak, {d["followers"]} followers, {d["stars"]} stars'))

    e=text(500,35,"thanks for visiting ♡",24,R)+f'<path d="M50 85Q500 155 950 85" fill="none" stroke="{K}" stroke-width="4"/>'
    word=(C['beads'] or 'XOXO')[:8]; start=15-len(word)
    for i in range(31):
        u=i/30; x=50+900*u; y=85+140*u*(1-u); k=(i-start)//2
        e+=f'<g class="j" style="animation-delay:{i*.08:.2f}s">'
        if 0<=i-start<len(word)*2:
            if (i-start)%2==0: e+=f'<rect x="{x:.0f}" y="{y-24:.0f}" width="50" height="48" rx="10" fill="#fffaf0" stroke="#3a2222" stroke-width="3"/>{text(round(x+25),round(y+10),word[k],28,R)}'
        elif i%3==1: e+=heartshape(round(x),round(y+3),1,R)
        else: e+=f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{13 if i%3==0 else 8}" fill="{["#f5b8c0","#f8dc8b",B,"#fffaf0"][i%4]}"/>'
        e+='</g>'
    e+=cat(290,150,.5)+f'<g class="f">{heartshape(710,155,2,R)}</g>'
    save('end',page(190,dark,e,'XOXO, thanks for visiting'))

def rows(k): return [[p.strip() for p in l.split('|')] for l in C[k].splitlines() if l.strip()]
def badge(label,color='b3242b'):
    q=urllib.parse.quote(label.replace('-','--').replace('_','__'),safe='')
    return f'<img src="https://img.shields.io/badge/{q}-{color}?style=for-the-badge" alt="{escape(label)}" height="28">'
def links(items): return ' '.join(f'<a href="{escape(u)}">{badge(l,["b3242b","7d8aa0","c49a6c"][i%3])}</a>' for i,(l,u) in enumerate(items))
def pic(n,alt): return f'<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/{n}-dark.svg"><img alt="{escape(alt)}" src="./assets/{n}-light.svg" width="100%"></picture></p>'
top_links=([[C['website'].split('//')[-1].split('/')[0],C['website']]] if C['website'] else [])+([[C['email'],'mailto:'+C['email']]] if C['email'] else [])+[r[:2] for r in rows('socials') if len(r)>1]
support=[r[:2] for r in rows('support') if len(r)>1]
if C['sponsorBadge']: support=[['GitHub Sponsors','https://github.com/sponsors/'+USER]]+support
md=[pic('hero',NAME+': '+ROLE), f'<p align="center"><b>{escape(NAME)}</b> · {escape(ROLE)}</p>', f'<p align="center">{links(top_links)}</p>']
if support: md.append(f'<p align="center"><b>Support my work</b><br>{links(support)}</p>')
if C['intro']: md.append('**Dear diary,** '+C['intro'])
if C['now']: md.append('**Currently obsessed with:** '+C['now'])
if C['stack']: md.append('#### My tech stack\n\n'+' '.join(badge(x.strip()) for x in C['stack'].split(',') if x.strip()))
md+=['#### My diary', pic('diary','My GitHub diary: contributions, streak, followers, stars and languages')]
work=[(r+['']*5)[:5] for r in rows('projects')]
if work: md.append('#### Favourite things\n\n'+'\n'.join(f'- 🎀 **[{n}]({u or "https://github.com/"+USER+"/"+n})** {" · "+t if t else ""}<br><sub>{l}{" · ★ "+st if st else ""}</sub>' for n,t,l,st,u in work))
if C['thanks'].strip(): md.append('#### Thank you, sponsors\n\n'+C['thanks'])
md.append(f'<details><summary><sub>How to read my diary</sub></summary>\n\n- **The heart:** one tiny heart per day of the last year, oldest on the left. Red hearts are active days.\n- **Stickers:** contributions, longest streak, followers and stars.\n- **Jam jars:** top languages across public repositories.\n- **{C["cat"]}:** the resident cat. Not a metric.\n\n</details>')
md.append(pic('end','Thanks for visiting'))
open('README.md','w',encoding='utf-8').write('\n\n'.join(md)+'\n')

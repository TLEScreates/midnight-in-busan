#!/usr/bin/env python3
"""Build a portable, static Midnight in Busan website. Python 3 only."""
from pathlib import Path
import json, os, re, shutil, math, hashlib
from html import escape, unescape
from html.parser import HTMLParser
from datetime import date, datetime, timezone
from email.utils import format_datetime
from urllib.parse import urlparse, urlencode, quote
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'dist'
S = json.loads((ROOT / 'content/settings.json').read_text(encoding='utf-8'))
CATEGORIES = ['Life lately','Travel & adventures','Teaching & life abroad','Food & culture']
WORLD = json.loads((ROOT / 'content/world-map.json').read_text(encoding='utf-8'))
COUNTRY_NAMES = {d['country'] for d in WORLD}
COUNTRY_COLOURS = {'South Korea':'#d26561','Japan':'#d7aa54','United States':'#598abb','Taiwan':'#49a993'}
COUNTRY_PALETTE = ['#986fb7','#5a9abb','#d18a5d','#539d91','#cb7796','#9aaf62','#bb815e','#d898a0']
def country_colour(name):
    return COUNTRY_COLOURS.get(name, COUNTRY_PALETTE[int(hashlib.sha256(name.encode()).hexdigest()[:8],16)%len(COUNTRY_PALETTE)])

TITLE = S.get('title') or 'Midnight in Busan'
AUTHOR = S.get('author') or 'Emma'
TAGLINE = S.get('tagline') or ''
OWNER_REPO = os.environ.get('GITHUB_REPOSITORY','')
URL = (S.get('siteUrl') or '').rstrip('/')
if not URL and OWNER_REPO and '/' in OWNER_REPO:
    owner, repo = OWNER_REPO.split('/',1)
    URL = 'https://'+owner.lower()+'.github.io'+('' if repo.lower()==owner.lower()+'.github.io' else '/'+quote(repo))
EDITOR = 'https://app.pagescms.org/github/'+OWNER_REPO if OWNER_REPO else 'https://app.pagescms.org/'
def e(x):return escape(str(x or ''), quote=True)
def safe_url(x,mail=False):
    x=str(x or '').strip()
    try:
        uri=urlparse(x)
        return x if uri.scheme in (('http','https','mailto') if mail else ('http','https')) and (uri.netloc or uri.scheme=='mailto') else ''
    except ValueError:return ''
def media_path(x,pre=''):
    if not x:return ''
    x=str(x)
    if x.startswith('/media/'):x=x[1:]
    if x.startswith('media/') and '..' not in x.split('/') and (ROOT/x).is_file():
        return pre+quote(x,safe='/._-')
    return safe_url(x)
def text_only(h):return re.sub(r'\s+',' ',unescape(re.sub(r'<[^>]+>',' ',h or ''))).strip()
def pretty(d):
    try: dt=date.fromisoformat(d[:10]); return dt.strftime('%b')+' '+str(dt.day)+', '+str(dt.year)
    except (ValueError,TypeError):return str(d or '')
def readtime(p):return p.get('readingTime') or f"{max(1,math.ceil(len(text_only(p.get('body','')).split())/220))} min read"
def image(x,alt='',pre='',cls='',lazy=True):
    src=media_path(x,pre)
    if not src:return '<div class="no-photo" aria-hidden="true">☾</div>'
    return f'<img src="{e(src)}" alt="{e(alt)}"'+(f' class="{e(cls)}"' if cls else '')+(' loading="lazy"' if lazy else '')+' decoding="async">'
# Explicit allowlist keeps the public website safe when rich text is pasted into the editor.
class Cleaner(HTMLParser):
    tags={'p','br','h1','h2','h3','h4','h5','h6','strong','b','i','em','s','del','u','sub','sup','ul','ol','li','blockquote','code','pre','hr','a','img','div','figure','figcaption','table','thead','tbody','tr','th','td','span'}
    void={'br','hr','img'}
    def __init__(self,pre):super().__init__(convert_charrefs=True);self.pre=pre;self.out=[];self.stack=[];self.block=0
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style','iframe','object','embed'):
            self.block+=1;return
        if self.block or tag not in self.tags:return
        a=dict(attrs)
        if tag=='img':
            src=media_path(a.get('src'),self.pre)
            if not src:return
            self.out.append(f'<img src="{e(src)}" alt="{e(a.get("alt",""))}" loading="lazy" decoding="async">');return
        add=''
        if tag=='a':
            href=safe_url(a.get('href'),True)
            if href:add=f' href="{e(href)}" rel="noopener noreferrer"'
        if tag=='div' and a.get('class')=='photo-grid':add=' class="photo-grid"'
        if tag=='ol' and str(a.get('start','')).isdigit():add=f' start="{e(a["start"])}"'
        self.out.append('<'+tag+add+'>')
        if tag not in self.void:self.stack.append(tag)
    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs)
        if tag not in self.void:self.handle_endtag(tag)
    def handle_endtag(self,tag):
        if tag in ('script','style','iframe','object','embed'):
            if self.block:self.block-=1
            return
        if self.block or tag not in self.stack:return
        while self.stack:
            t=self.stack.pop();self.out.append('</'+t+'>')
            if t==tag:break
    def handle_data(self,data):
        if not self.block:self.out.append(e(data))
    def result(self):
        while self.stack:self.out.append('</'+self.stack.pop()+'>')
        return ''.join(self.out)
def clean(h,pre):
    parser=Cleaner(pre);parser.feed(h or '');parser.close();return parser.result()
posts=[]
for file in sorted((ROOT/'content/posts').glob('*.json')):
    p=json.loads(file.read_text(encoding='utf-8'))
    if p.get('published',True) is not True:continue
    p['slug']=file.stem
    countries=p.get('countries') or []
    if isinstance(countries,str):countries=[countries]
    p['countries']=list(dict.fromkeys(c for c in countries if c in COUNTRY_NAMES))
    if not p.get('title') or not p.get('date'):raise ValueError(f'Missing title/date in {file.name}')
    p['date']=str(p['date'])[:10];date.fromisoformat(p['date'])
    if not p.get('excerpt'):
        body=text_only(p.get('body',''));p['excerpt']=body[:155].rsplit(' ',1)[0]+'…' if len(body)>155 else body
    posts.append(p)
posts.sort(key=lambda p:(p['date'],p['slug']),reverse=True)
def country_counts():
    counts={}
    for p in posts:
        for c in p['countries']:counts[c]=counts.get(c,0)+1
    return counts
def country_url(name):return 'journal.html?'+urlencode({'country':name})
def post_url(p,pre=''):return pre+'posts/'+quote(p['slug'],safe='-_')+'.html'
def canonical(path):return URL+'/'+path if URL else ''
def social_links(cls=''):
    pairs=[('Instagram',S.get('instagram')),('Facebook',S.get('facebook')),(S.get('otherSocialLabel') or 'Social',S.get('otherSocial'))]
    return ''.join(f'<a class="{e(cls)}" href="{e(safe_url(v))}" rel="noopener noreferrer" target="_blank">{e(label)} ↗</a>' for label,v in pairs if safe_url(v))
def header(active,pre):
    def navlink(label,path,key):
        return f'<a href="{pre}{path}"'+(' aria-current="page"' if key==active else '')+f'>{label}</a>'
    left=navlink('Home','index.html','home')+navlink('Journal','journal.html','journal')
    right=navlink('Album','gallery.html','gallery')+navlink('Subscribe','subscribe.html','subscribe')
    return f'<a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="wrap header-inner centered-header"><nav class="nav-side nav-left" aria-label="Journal navigation">{left}</nav><a href="{pre}index.html" class="brand centered-brand"><span class="brand-mark" aria-hidden="true">☾</span><span class="brand-name">{e(TITLE)}</span></a><nav class="nav-side nav-right" aria-label="Album and subscription navigation">{right}</nav><button class="theme-btn centered-theme" aria-label="Switch to dark mode">☾</button></div></header>'
def footer(pre):
    return f'<footer class="foot"><div class="wrap foot-inner"><div><a class="brand" href="{pre}index.html"><span class="brand-mark" aria-hidden="true">☾</span><span class="brand-name">{e(TITLE)}</span></a><div class="foot-copy">A journal by {e(AUTHOR)} · Est. 2023</div></div><div class="foot-links">{social_links()}<a href="{pre}subscribe.html">Subscribe</a><a href="{pre}rss.xml">RSS</a><a href="{e(EDITOR)}" target="_blank" rel="noopener noreferrer">Editor sign-in ↗</a></div></div></footer>'
def layout(body,active='home',pre='',title=None,description=None,path='index.html',og_image=''):
    desc=description or TAGLINE
    meta=f'<meta name="follow.it-verification-code" content="R0nZ8jjtv5ReYPHHsyZr"/><meta name="description" content="{e(desc)}"><meta property="og:title" content="{e(title or TITLE)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="{ "article" if active=="post" else "website"}">'
    if URL: meta+=f'<link rel="canonical" href="{e(canonical(path))}"><meta property="og:url" content="{e(canonical(path))}">'
    if URL and og_image:
        imgpath=media_path(og_image)
        if imgpath:meta+=f'<meta property="og:image" content="{e(imgpath if imgpath.startswith("http") else canonical(imgpath))}">'
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+e((title+' · '+TITLE) if title and title!=TITLE else TITLE)+'</title>'+meta+f'<link rel="stylesheet" href="{pre}assets/style.css"><link rel="alternate" type="application/rss+xml" title="{e(TITLE)}" href="{pre}rss.xml"><link rel="icon" href="{pre}assets/favicon.svg" type="image/svg+xml"><script defer src="{pre}assets/app.js"></script></head><body>'+header(active if active!='post' else 'journal',pre)+f'<main id="main">{body}</main>'+footer(pre)+'<div class="lightbox" aria-hidden="true" role="dialog" aria-modal="true" aria-label="Photo viewer"><button class="lb-close" aria-label="Close photo">×</button><div class="lightbox-inner"><img alt=""><div class="lb-caption"></div><div class="lb-nav"><button class="lb-prev" aria-label="Previous photo">‹</button><button class="lb-next" aria-label="Next photo">›</button></div></div></div><div class="toast" role="status" hidden></div></body></html>'
def meta(p):
    return f'<div class="meta"><span class="cat">{e(p.get("category"))}</span><span class="sep">·</span><time datetime="{e(p["date"])}">{pretty(p["date"])}</time><span class="sep">·</span><span>{e(readtime(p))}</span></div>'
def card(p,pre='',attrs=False):
    link=post_url(p,pre)
    data=''
    if attrs:
        data=f' data-date="{e(p["date"])}" data-category="{e(p.get("category"))}" data-title="{e(p["title"].lower())}" data-countries="{e("|".join(p["countries"]))}" data-search="{e((p["title"]+" "+str(p.get("excerpt",""))+" "+str(p.get("category",""))+" "+" ".join(p["countries"])).lower())}"'
    return f'<article class="post-card"{data}><a class="card-photo" href="{e(link)}" aria-label="{e(p["title"])}">{image(p.get("cover"),p.get("coverAlt"),pre)}</a><div class="card-body">{meta(p)}<h3><a href="{e(link)}">{e(p["title"])}</a></h3><p>{e(p.get("excerpt"))}</p><a class="text-link" href="{e(link)}">Read story <span aria-hidden="true">→</span></a></div></article>'
def newsletter(pre=''):
    sub=safe_url(S.get('subscribeUrl'))
    cta=f'<a class="btn" href="{e(sub)}" target="_blank" rel="noopener noreferrer">Subscribe by email ↗</a>' if sub else f'<a class="btn" href="{pre}subscribe.html">Get updates</a>'
    return f'<div class="newsletter"><div><p class="eyebrow">From Korea to your inbox</p><h2>Stay in the know.</h2><p>Follow along with new stories, little moments and adventures.</p></div><div class="newsletter-actions">{cta}<a class="btn secondary" href="{pre}rss.xml">RSS feed</a></div></div>'
# Convert the bundled Equal Earth outlines and anchors to a standard Mercator map.
# The original coordinates were projected with scale 224 and translate (600,310).
# Invert Equal Earth first; then use the same geographic point in Mercator.
MAP_WIDTH, MAP_HEIGHT = 1200, 800
def mercator_point(x, y):
    a1, a2, a3, a4 = 1.340264, -0.081106, 0.000893, 0.003796
    projected_y = (310 - y) / 224
    theta = projected_y / a1
    for _ in range(8):
        t2 = theta * theta
        t6 = t2 ** 3
        t8 = t2 ** 4
        derivative = a1 + 3*a2*t2 + 7*a3*t6 + 9*a4*t8
        theta -= (theta*(a1+a2*t2+a3*t6+a4*t8)-projected_y) / derivative
    t2 = theta*theta
    derivative = a1+3*a2*t2+7*a3*t2**3+9*a4*t2**4
    lon = (x-600)/224 * 3*derivative/(2*math.sqrt(3)*math.cos(theta))
    lat = math.asin(max(-1,min(1,2*math.sin(theta)/math.sqrt(3))))
    lon = max(-math.pi, min(math.pi, lon))
    lat = max(math.radians(-85), min(math.radians(85), lat))
    scale = (MAP_WIDTH-24)/(2*math.pi)
    return round(MAP_WIDTH/2+scale*lon,1), round(557-scale*math.asinh(math.tan(lat)),1)
def mercator_path(path):
    return re.sub(r'([ML])(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)',
                  lambda m: m[1]+','.join(map(str,mercator_point(float(m[2]),float(m[3])))),path)

def world_map():
    counts=country_counts()
    land=[]; labels=[]
    # Country outlines are muted until hovered. Active destinations have a visible soft tint.
    for d in WORLD:
        name=d['country']; count=counts.get(name,0); path=mercator_path(d['path']); colour=country_colour(name)
        if path:
            if count:
                land.append(f'<a href="{e(country_url(name))}" class="map-country map-visited" style="--country:{colour}" data-map-country="{e(name)}" aria-label="{e(name)}: {count} stories"><title>{e(name)} · {count} {"story" if count==1 else "stories"}</title><path d="{e(path)}" fill-rule="evenodd"/></a>')
            else:
                land.append(f'<g class="map-country map-unvisited" aria-hidden="true"><title>{e(name)} · No stories yet</title><path d="{e(path)}" fill-rule="evenodd"/></g>')
        if count:
            x,y=mercator_point(*d['anchor'])
            # Space the East Asian destinations so individual countries are easy to select.
            dx,dy={'South Korea':(-111,-32),'Japan':(34,-13),'Taiwan':(24,40),'United States':(-12,38)}.get(name,(22,-20))
            tx,ty=x+dx,y+dy
            width= max(92, len(name)*7.6+34)
            tx=max(10,min(tx,MAP_WIDTH-10-width));ty=max(18,min(ty,MAP_HEIGHT-18))
            labels.append(f'<a href="{e(country_url(name))}" class="map-pin" data-map-country="{e(name)}" style="--country:{colour}" aria-label="{e(name)}: {count} stories"><title>{e(name)} · {count} {"story" if count==1 else "stories"}</title><path class="pin-line" d="M{x},{y} L{tx+width/2},{ty}"/><circle class="pin-ring" cx="{x}" cy="{y}" r="7"/><circle class="pin-dot" cx="{x}" cy="{y}" r="3.6"/><rect class="pin-label" x="{tx}" y="{ty-16}" width="{width}" height="29" rx="14.5"/><circle class="pin-swatch" cx="{tx+13}" cy="{ty-1.5}" r="4"/><text x="{tx+23}" y="{ty+3}" class="pin-text">{e(name)}</text></a>')
    chips=''.join(f'<a class="destination-chip" href="{e(country_url(c))}" data-map-country="{e(c)}" style="--country:{country_colour(c)}"><span class="destination-dot"></span>{e(c)} <span class="destination-number">{n}</span></a>' for c,n in sorted(counts.items(),key=lambda item:(-item[1],item[0])))
    return f'<section class="world-map-section" aria-label="Explore stories by country"><div class="map-stage"><svg class="world-map" viewBox="0 0 {MAP_WIDTH} {MAP_HEIGHT}" xmlns="http://www.w3.org/2000/svg" role="group" aria-label="World map of Emma’s journal destinations"><g class="map-land">{"".join(land)}</g><g class="map-pins">{"".join(labels)}</g></svg></div><div class="destination-bar"><span class="destination-instruction">Choose a destination</span><div class="destination-chips">{chips}</div></div></section>'
def home():
    featured=''
    if posts:
        p=posts[0]; link=post_url(p)
        featured=f'<section class="section wrap"><div class="section-heading"><div><p class="eyebrow">Fresh from the journal</p><h2>Latest story</h2></div><a class="text-link" href="journal.html">All posts →</a></div><article class="featured"><a class="featured-photo" href="{link}" aria-label="{e(p["title"])}">{image(p.get("cover"),p.get("coverAlt"),lazy=False)}</a><div class="featured-text">{meta(p)}<h3><a href="{link}">{e(p["title"])}</a></h3><p>{e(p.get("excerpt"))}</p><a class="btn" href="{link}">Read the story →</a></div></article></section>'
    others=''.join(card(p) for p in posts[1:4])
    recent=f'<section class="wrap" style="padding-bottom:56px"><div class="section-heading"><div><h2>More from the journal</h2></div><a class="text-link" href="journal.html">Browse the archive →</a></div><div class="post-grid">{others}</div></section>' if others else ''
    counts={c:len([p for p in posts if p.get('category')==c]) for c in CATEGORIES}
    categories=''.join(f'<a class="category-item" href="journal.html?{urlencode({"category":c})}"><div>{e(c)}<small>{n} stories</small></div><span aria-hidden="true">→</span></a>' for c,n in counts.items())
    return f'{world_map()}{featured}{recent}<section class="wrap" style="padding-bottom:56px"><div class="section-heading"><h2>Explore the journal</h2></div><div class="category-grid">{categories}</div></section><section class="wrap section">{newsletter()}</section>'
def journal():
    years=sorted({p['date'][:4] for p in posts},reverse=True)
    cat_options=''.join(f'<option value="{e(c)}">{e(c)}</option>' for c in CATEGORIES)
    country_options=''.join(f'<option value="{e(c)}">{e(c)} ({n})</option>' for c,n in sorted(country_counts().items()))
    year_options=''.join(f'<option value="{y}">{y}</option>' for y in years)
    return f'<section class="wrap page-title"><p class="eyebrow">The journal</p><h1 id="journal-title">Stories from my life abroad.</h1><p id="journal-description">All my updates, travel diaries, and everyday memories, from the very beginning.</p></section><section class="wrap archive-list"><div class="filters"><div class="filter-search"><input id="search" type="search" placeholder="Search stories..." aria-label="Search stories"></div><select id="country" aria-label="Filter by destination"><option value="">All destinations</option>{country_options}</select><select id="category" aria-label="Filter by category"><option value="">All categories</option>{cat_options}</select><select id="year" aria-label="Filter by year"><option value="">All years</option>{year_options}</select><select id="sort" aria-label="Sort posts"><option value="newest">Newest first</option><option value="oldest">Oldest first</option><option value="title">A to Z</option></select></div><div class="count" id="result-count" aria-live="polite">{len(posts)} posts</div><div class="post-grid" id="cards">{"".join(card(p,attrs=True) for p in posts)}</div><div class="empty" id="no-results" hidden>No stories found. Try another search or filter.</div></section>'
def gallery():
    tiles=[]
    for p in posts:
        src=media_path(p.get('cover'))
        if src:tiles.append(f'<button class="gallery-tile" aria-label="View photo from {e(p["title"])}">{image(p.get("cover"),p.get("coverAlt"))}<span>{e(p["title"])}</span></button>')
    return f'<section class="wrap page-title"><p class="eyebrow">Photo album</p><h1>Little moments, big memories.</h1><p>A collection of the photographs that have accompanied my stories. Tap any picture to see it in full.</p></section><section class="wrap gallery-grid">{"".join(tiles)}</section>'
def about():
    photo=image(S.get('profile'),'Portrait of '+AUTHOR,cls='profile-page',lazy=False)
    contact=safe_url('mailto:'+S.get('contactEmail',''),True) if S.get('contactEmail') else ''
    links=social_links('btn secondary')+(f'<a class="btn secondary" href="{e(contact)}">Email me</a>' if contact else '')
    journey=media_path(S.get("journeyMap"))
    mapblock=f'<section class="wrap" style="padding-bottom:36px"><div class="section-heading"><h2>The journey to Korea</h2></div><div class="post-cover">{image(S.get("journeyMap"),"Original illustrated journey map from Illinois to Busan")}</div></section>' if journey else ""
    return f'<section class="wrap about-page">{photo}<div><p class="eyebrow">Meet the author</p><h1>Hi, I’m {e(AUTHOR)}.</h1><p>{e(S.get("bio"))}</p><p>This is my journal of adventures, teaching, food and everyday life abroad — and a way to keep the people back home a little closer.</p><div class="links"><a class="btn" href="journal.html">Read my stories →</a>{links}</div></div></section>{mapblock}<section class="wrap section">{newsletter()}</section>'
def subscribe():
    sub=safe_url(S.get('subscribeUrl'))
    rss=canonical('rss.xml') if URL else 'rss.xml'
    if sub: info=f'<p>Enter your email on the subscription page and confirm your address. You’ll receive new-post alerts, and you can unsubscribe at any time.</p><div class="newsletter-actions"><a class="btn" href="{e(sub)}" target="_blank" rel="noopener noreferrer">Subscribe by email ↗</a></div>'
    else: info='<p>Email subscriptions are not active yet. You can still follow the journal using the RSS feed below.</p>'
    return f'<section class="wrap"><div class="simple-page"><p class="eyebrow">Stay in the know</p><h1>A little piece of Busan in your inbox.</h1>{info}<h2>Follow via RSS</h2><p>Use your favourite feed reader to receive new stories automatically.</p><div class="newsletter-actions"><a class="btn secondary" href="rss.xml">Open RSS feed</a><button class="btn secondary" data-copy="{e(rss)}">Copy feed link</button></div><a class="text-link" href="journal.html">← Back to the journal</a></div></section>'
def article(p,i):
    cover=media_path(p.get('cover'),'../')
    cv=f'<div class="post-cover">{image(p.get("cover"),p.get("coverAlt"),"../",lazy=False)}</div>' if cover else ''
    source=safe_url(p.get('originalUrl'))
    avatar=image(S.get('profile'),'Portrait of '+AUTHOR,'../')
    publicurl=canonical('posts/'+quote(p['slug'],safe='-_')+'.html')
    mail='mailto:?'+urlencode({'subject':p['title'],'body':publicurl}) if publicurl else ''
    share=f'<button class="btn secondary" data-share>Share post</button><button class="btn secondary" data-copy="{e(publicurl)}">Copy link</button>'+(f'<a class="btn secondary" href="{e(mail)}">Email</a>' if mail else '')
    previous=f'<a href="{post_url(posts[i+1],"../")}"><small>← Older story</small><strong>{e(posts[i+1]["title"])}</strong></a>' if i+1<len(posts) else '<span></span>'
    nxt=f'<a href="{post_url(posts[i-1],"../")}"><small>Newer story →</small><strong>{e(posts[i-1]["title"])}</strong></a>' if i>0 else '<span></span>'
    return f'<div class="wrap"><header class="post-header"><a class="crumb" href="../journal.html">← Back to journal</a>{meta(p)}<h1>{e(p["title"])}</h1></header>{cv}<article class="article"><div class="body">{clean(p.get("body",""),"../")}</div><div class="article-meta"><div class="byline">{avatar}<div><strong>Written by {e(AUTHOR)}</strong><div class="foot-copy">{pretty(p["date"])}</div></div></div><div class="share-buttons">{share}</div></div>{f"<p class=foot-copy>Originally published on <a href={e(source)} target=_blank rel=noopener>Midnight in Busan on Wix.</a></p>" if source else ""}</article><nav class="post-nav" aria-label="More stories">{previous}{nxt}</nav><section style="padding-bottom:54px">{newsletter("../")}</section></div>'
def write(path,body,**kwargs):
    file=OUT/path;file.parent.mkdir(parents=True,exist_ok=True);file.write_text(layout(body,path=path,**kwargs),encoding='utf-8')
def rss():
    channel=ET.Element('rss',version='2.0');c=ET.SubElement(channel,'channel')
    ET.SubElement(c,'title').text=TITLE;ET.SubElement(c,'link').text=URL or 'index.html';ET.SubElement(c,'description').text=TAGLINE
    ET.SubElement(c,'language').text='en'
    for p in posts[:30]:
        url=canonical('posts/'+quote(p['slug'],safe='-_')+'.html') or post_url(p)
        it=ET.SubElement(c,'item');ET.SubElement(it,'title').text=p['title'];ET.SubElement(it,'link').text=url;ET.SubElement(it,'guid',isPermaLink='true').text=url
        ET.SubElement(it,'description').text=p['excerpt'];ET.SubElement(it,'category').text=p.get('category','')
        dt=datetime.combine(date.fromisoformat(p['date']),datetime.min.time(),tzinfo=timezone.utc)
        ET.SubElement(it,'pubDate').text=format_datetime(dt,usegmt=True)
        if URL:
            im=media_path(p.get('cover'))
            if im and not im.startswith('http') and (ROOT/unescape(im)).is_file():
                ET.SubElement(it,'enclosure',url=canonical(im),length=str((ROOT/unescape(im)).stat().st_size),type='image/webp' if im.endswith('.webp') else 'image/jpeg')
    ET.ElementTree(channel).write(OUT/'rss.xml',encoding='utf-8',xml_declaration=True)
def build():
    if OUT.exists():shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT/'assets',OUT/'assets');shutil.copytree(ROOT/'media',OUT/'media')
    write('index.html',home(),active='home',og_image=S.get('hero'))
    write('journal.html',journal(),active='journal',title='Journal')
    write('gallery.html',gallery(),active='gallery',title='Photo album')
    write('about.html',about(),active='about',title='About '+AUTHOR)
    write('subscribe.html',subscribe(),active='subscribe',title='Subscribe')
    for i,p in enumerate(posts):write('posts/'+p['slug']+'.html',article(p,i),active='post',pre='../',title=p['title'],description=p['excerpt'],og_image=p.get('cover'))
    rss()
    if URL:
        sm=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
        for page in ['index.html','journal.html','gallery.html','about.html','subscribe.html']+[f'posts/{p["slug"]}.html' for p in posts]:
            entry=ET.SubElement(sm,'url');ET.SubElement(entry,'loc').text=canonical(page)
        ET.ElementTree(sm).write(OUT/'sitemap.xml',encoding='utf-8',xml_declaration=True)
        (OUT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+canonical('sitemap.xml')+'\n')
    # Only an explicitly supplied public verification HTML file is copied.
    for verification in (ROOT/'verification').glob('*.html'):
        if not (OUT/verification.name).exists():
            shutil.copy2(verification, OUT/verification.name)
    (OUT/'.nojekyll').touch()
    print(f'Built {len(posts)} articles, {len(list((OUT/"media").glob("*")))} media files.')
if __name__=='__main__':build()

(()=>{'use strict';
const root=document.documentElement;
function setTheme(t){
  t=t==='dark'?'dark':'light';root.dataset.theme=t;
  try{localStorage.setItem('mib-theme',t)}catch(e){}
  if(window.__previewMode){parent.postMessage({previewTheme:t},'*')}
  // file:// browsers sometimes isolate localStorage per document, so preserve the choice in local links.
  if(location.protocol==='file:'){
    document.querySelectorAll('a[href]').forEach(a=>{
      const href=a.getAttribute('href');
      if(!href||!/^((\.\.\/)*[^:#?]+\.html)(\?[^#]*)?(#.*)?$/.test(href))return;
      const [base,hash='']=href.split('#'),[path,query='']=base.split('?');
      const params=new URLSearchParams(query);params.set('theme',t);
      a.href=path+'?'+params.toString()+(hash?'#'+hash:'');
    })
  }
  const btn=document.querySelector('.theme-btn');
  if(btn){btn.textContent=t==='dark'?'☀':'☾';btn.setAttribute('aria-label',t==='dark'?'Switch to light mode':'Switch to dark mode')}
}
let theme=window.__previewTheme||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');
try{theme=window.__previewTheme||new URLSearchParams(location.search).get('theme')||localStorage.getItem('mib-theme')||theme}catch(e){}
setTheme(theme);
document.querySelector('.theme-btn')?.addEventListener('click',()=>setTheme(root.dataset.theme==='dark'?'light':'dark'));
const destinations=Array.from(document.querySelectorAll('[data-map-country]'));
function highlight(name,enabled){destinations.forEach(el=>{if(el.dataset.mapCountry===name)el.classList.toggle('is-active',enabled)})}
destinations.forEach(el=>{el.addEventListener('mouseenter',()=>highlight(el.dataset.mapCountry,true));el.addEventListener('mouseleave',()=>highlight(el.dataset.mapCountry,false));el.addEventListener('focus',()=>highlight(el.dataset.mapCountry,true));el.addEventListener('blur',()=>highlight(el.dataset.mapCountry,false))});
const search=document.querySelector('#search'),country=document.querySelector('#country'),category=document.querySelector('#category'),year=document.querySelector('#year'),sort=document.querySelector('#sort'),cards=document.querySelector('#cards');
if(cards){
 const items=Array.from(cards.querySelectorAll('.post-card'));
 const params=new URLSearchParams(window.__previewQuery||location.search);
 if(country&&params.has('country'))country.value=params.get('country');
 if(category&&params.has('category'))category.value=params.get('category');
 if(year&&params.has('year'))year.value=params.get('year');
 function filter(){
  let query=(search?.value||'').toLowerCase().trim(),dest=country?.value||'',cat=category?.value||'',y=year?.value||'',n=0;
  items.sort((a,b)=>sort?.value==='oldest'?a.dataset.date.localeCompare(b.dataset.date):sort?.value==='title'?a.dataset.title.localeCompare(b.dataset.title):b.dataset.date.localeCompare(a.dataset.date));
  items.forEach(card=>{let show=(!query||card.dataset.search.includes(query))&&(!dest||(card.dataset.countries||'').split('|').includes(dest))&&(!cat||card.dataset.category===cat)&&(!y||card.dataset.date.startsWith(y));card.hidden=!show;if(show)n++;cards.append(card)});
  document.querySelector('#result-count').textContent=n+' '+(n===1?'post':'posts');
  document.querySelector('#no-results').hidden=n!==0;
  const heading=document.querySelector('#journal-title'),desc=document.querySelector('#journal-description');
  if(heading)heading.textContent=dest?'Stories from '+dest+'.':'Stories from my life abroad.';
  if(desc)desc.textContent=dest?'Browse the journal entries connected to '+dest+'.':'All my updates, travel diaries, and everyday memories, from the very beginning.';
 }
 [search,country,category,year,sort].forEach(x=>x?.addEventListener('input',filter));filter()
}
let toastTimer;function toast(msg){const el=document.querySelector('.toast');if(!el)return;el.hidden=false;el.textContent=msg;clearTimeout(toastTimer);toastTimer=setTimeout(()=>el.hidden=true,2800)}
async function copy(value){try{if(navigator.clipboard&&window.isSecureContext){await navigator.clipboard.writeText(value);toast('Link copied');return}}catch(e){}window.prompt('Copy this link:',value)}
document.querySelectorAll('[data-copy]').forEach(x=>x.addEventListener('click',()=>copy(x.dataset.copy||location.href)));
document.querySelectorAll('[data-share]').forEach(x=>x.addEventListener('click',async()=>{if(navigator.share){try{await navigator.share({title:document.title,url:location.href});return}catch(e){if(e.name==='AbortError')return}}copy(location.href)}));
const box=document.querySelector('.lightbox'),big=box?.querySelector('img'),cap=box?.querySelector('.lb-caption');let index=0,last=null;
const images=Array.from(document.querySelectorAll('.body img,.post-cover img,.gallery-tile img'));
function open(i){if(!images.length||!box)return;index=(i+images.length)%images.length;const im=images[index];big.src=im.currentSrc||im.src;big.alt=im.alt||'Journal photograph';cap.textContent=(im.alt||'')+' · '+(index+1)+' / '+images.length;box.classList.add('open');box.setAttribute('aria-hidden','false');document.body.style.overflow='hidden';box.querySelector('.lb-close').focus()}
function close(){box?.classList.remove('open');box?.setAttribute('aria-hidden','true');document.body.style.overflow='';last?.focus()}
images.forEach((im,i)=>{const target=im.closest('.gallery-tile')||im;if(target===im){im.tabIndex=0;im.setAttribute('role','button');im.setAttribute('aria-label','View photo: '+(im.alt||'Journal photograph'));im.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();last=target;open(i)}})}target.addEventListener('click',()=>{last=target;open(i)})});
box?.querySelector('.lb-next').addEventListener('click',()=>open(index+1));box?.querySelector('.lb-prev').addEventListener('click',()=>open(index-1));box?.querySelector('.lb-close').addEventListener('click',close);box?.addEventListener('click',e=>{if(e.target===box)close()});document.addEventListener('keydown',e=>{if(!box?.classList.contains('open'))return;if(e.key==='Escape')close();if(e.key==='ArrowRight')open(index+1);if(e.key==='ArrowLeft')open(index-1)});
})();

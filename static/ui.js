document.querySelectorAll('[data-open]').forEach(b=>b.onclick=()=>document.getElementById(b.dataset.open).showModal())
document.querySelectorAll('[data-close]').forEach(b=>b.onclick=()=>b.closest('dialog').close())
const m=document.querySelector('#menu'),f=document.querySelector('[type=search]')
if(m)m.onclick=()=>document.body.classList.toggle('open')
setTimeout(()=>document.querySelectorAll('.toast').forEach(t=>t.remove()),6000)
const reveal=document.querySelector('#reveal')
if(reveal)reveal.onclick=()=>{const x=reveal.previousElementSibling; x.type=x.type==='password'?'text':'password';reveal.setAttribute('aria-label',x.type==='password'?'Show password':'Hide password');reveal.querySelector('i').style.setProperty('--i','url(/static/i/'+(x.type==='password'?'eye':'eye-off')+'.svg)')}
const el=s=>document.querySelector(s),rows=[...document.querySelectorAll('tbody tr')],pager=el('#pager')
let pageIndex=0
function showRows(reset){
 if(reset)pageIndex=0
 const status=el('#status')?.value,provider=el('#provider')?.value,term=f?.value.toLowerCase().trim()
 const list=rows.filter(r=>{
 r.hidden=true
 return (!status||r.querySelector('.pill')?.textContent===status)&&(!provider||r.dataset.provider===provider)&&(!term||[...r.cells].some(c=>c.firstChild?.textContent.toLowerCase().includes(term)))
 })
 list.slice(pageIndex*12,pager?pageIndex*12+12:undefined).forEach(r=>r.hidden=false)
 if(el('#empty'))el('#empty').hidden=!!list.length
 if(el('#counter'))el('#counter').textContent=list.length
 if(pager){
 pager.hidden=list.length<=12
 el('#prev').disabled=!pageIndex;el('#next').disabled=pageIndex*12+12>=list.length
 el('#pager span').textContent=(pageIndex+1)+' / '+Math.ceil(list.length/12)
 }
}
for(const field of [f,el('#status'),el('#provider')])if(field)field.oninput=()=>showRows(true)
if(pager)for(const [key,n] of [['#prev',-1],['#next',1]])el(key).onclick=()=>{pageIndex+=n;showRows();el('.list').scrollIntoView({block:'start'})}
showRows()
const find=el('#find')
if(find){
 document.addEventListener('keydown',e=>{
 if(e.key==='Escape')document.body.classList.remove('open')
 if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();if(!el('dialog[open]'))el('#jump').showModal()}
 })
 find.oninput=()=>document.querySelectorAll('.results a').forEach(a=>a.hidden=!a.textContent.toLowerCase().includes(find.value.toLowerCase()))
 find.onkeydown=e=>{if(e.key==='Enter')el('.results a:not([hidden])')?.click()}
}

/* OBRIX MOTION V5 */
(()=>{
const header=document.querySelector('main>header');
if(!header||document.querySelector('.v5-controls'))return;

const $=s=>document.querySelector(s);
const $$=s=>Array.from(document.querySelectorAll(s));
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;

function read(k){
 try{return localStorage.getItem('obrix-v5-'+k)}
 catch{return null}
}
function save(k,v){
 try{localStorage.setItem('obrix-v5-'+k,v)}
 catch{}
}

const icons={
 sidebar:'<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M9 4v16"/>',
 fullscreen:'<path d="M8 3H3v5M16 3h5v5M3 16v5h5M21 16v5h-5"/>',
 density:'<path d="M4 5h16M4 10h16M4 15h16M4 20h16"/>',
 top:'<path d="m5 12 7-7 7 7M12 5v15"/>'
};

function button(id,title,icon){
 const b=document.createElement('button');
 b.type='button';
 b.id=id;
 b.className='v5-btn';
 b.title=title;
 b.setAttribute('aria-label',title);
 b.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+icons[icon]+'</svg>';
 return b;
}

const collapse=button('v5-collapse','Toggle sidebar','sidebar');
header.prepend(collapse);

$$('aside a').forEach(a=>{
 a.title=a.textContent.trim();
 a.setAttribute('aria-label',a.title);
});

function sidebar(on){
 document.body.classList.toggle('v5-collapsed',on);
 collapse.setAttribute('aria-expanded',String(!on));
 save('sidebar',on?'1':'0');
}
sidebar(read('sidebar')==='1');
collapse.onclick=()=>sidebar(!document.body.classList.contains('v5-collapsed'));

const controls=document.createElement('div');
controls.className='v5-controls';

const clock=document.createElement('span');
clock.className='v5-clock';
function tick(){
 clock.textContent=new Date().toLocaleTimeString('en-IN',{
 hour:'2-digit',minute:'2-digit',second:'2-digit'
 });
}
tick();
setInterval(tick,1000);
controls.append(clock);

const density=button('v5-density','Toggle compact view','density');
controls.append(density);

function compact(on){
 document.body.classList.toggle('v5-compact',on);
 density.setAttribute('aria-pressed',String(on));
 density.style.color=on?'#24baff':'';
 save('compact',on?'1':'0');
}
compact(read('compact')==='1');
density.onclick=()=>compact(!document.body.classList.contains('v5-compact'));

if(document.fullscreenEnabled){
 const full=button('v5-fullscreen','Toggle fullscreen','fullscreen');
 controls.append(full);
 full.onclick=async()=>{
  try{
   if(document.fullscreenElement){
    await document.exitFullscreen();
   }else{
    await document.documentElement.requestFullscreen();
   }
  }catch{}
 };
}
header.append(controls);

const top=button('v5-top','Back to top','top');
top.classList.add('v5-top');
document.body.append(top);

function scrollCheck(){
 top.classList.toggle('visible',window.scrollY>380);
}
window.addEventListener('scroll',scrollCheck,{passive:true});
scrollCheck();
top.onclick=()=>window.scrollTo({
 top:0,behavior:reduced?'instant':'smooth'
});

document.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.metaKey||e.altKey)return;
 if(e.target.matches('input,textarea,select,[contenteditable]'))return;
 if(document.querySelector('dialog[open]'))return;
 if(e.key==='/'){
  const search=$('input[type=search]');
  const quick=$('.jump');
  if(search||quick){
   e.preventDefault();
   if(search){search.focus();search.select()}
   else quick.click();
  }
 }
});

if(!reduced){
 $$('.metrics big').forEach(el=>{
  const original=el.textContent.trim();
  const value=Number(original.replace(/[^0-9.]/g,''));
  if(!Number.isFinite(value)||value<=0)return;
  const currency=original.includes('₹');
  const start=performance.now();
  function animate(now){
   const n=Math.min((now-start)/750,1);
   const progress=1-Math.pow(1-n,4);
   if(n>=1){
    el.textContent=original;
    return;
   }
   el.textContent=(currency?'₹':'')+
    Math.round(value*progress).toLocaleString('en-IN');
   requestAnimationFrame(animate);
  }
  requestAnimationFrame(animate);
 });

 $$('tbody tr:not([hidden])').slice(0,12).forEach((r,i)=>{
  r.animate([
   {opacity:0,transform:'translateY(5px)'},
   {opacity:1,transform:'translateY(0)'}
  ],{
   duration:250,
   delay:i*22,
   easing:'ease-out',
   fill:'backwards'
  });
 });

 $$('.chart polyline').forEach(line=>{
  const len=line.getTotalLength();
  line.animate([
   {strokeDasharray:len,strokeDashoffset:len},
   {strokeDasharray:len,strokeDashoffset:0}
  ],{
   duration:1000,
   easing:'cubic-bezier(.22,1,.36,1)'
  });
 });
}

$$('form').forEach(form=>{
 form.addEventListener('submit',e=>{
  if(e.defaultPrevented)return;
  const b=e.submitter;
  if(!b||b.classList.contains('v5-loading'))return;
  b.classList.add('v5-loading');
  b.setAttribute('aria-busy','true');
 });
});

window.addEventListener('pageshow',()=>{
 $$('.v5-loading').forEach(b=>{
  b.classList.remove('v5-loading');
  b.removeAttribute('aria-busy');
 });
});
})();

(()=>{
const menu=document.querySelector('.user10'),rail=document.querySelector('.rail10');
if(!rail)return;
const current=rail.querySelector('[aria-current]');
const groups=[...rail.querySelectorAll('details')];
for(const entry of groups){
 const key='obrix.nav.'+entry.dataset.group;
 try{if(!entry.contains(current)&&localStorage.getItem(key)!=null)entry.open=localStorage.getItem(key)==='1'}catch{}
 entry.addEventListener('click',e=>{if(e.target.closest('summary')&&!entry.open)requestAnimationFrame(()=>{const pad=entry.getBoundingClientRect().bottom-rail.getBoundingClientRect().bottom;if(pad>0)rail.scrollTop+=pad+8})});entry.ontoggle=()=>{try{localStorage.setItem(key,entry.open?'1':'0')}catch{}};
}
if(current)requestAnimationFrame(()=>{const r=current.getBoundingClientRect(),p=rail.getBoundingClientRect();if(r.bottom>p.bottom)rail.scrollTop+=r.bottom-p.bottom+20});
if(menu){
 document.addEventListener('click',e=>{if(!menu.contains(e.target))menu.open=false});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&menu.open){menu.open=false;menu.querySelector('summary').focus()}});
 const img=menu.querySelector('img');if(img){img.onerror=()=>img.remove();if(img.complete&&!img.naturalWidth)img.remove()}
}
const block=document.querySelector('.plot10');if(!block)return;
const plot=block.querySelector('svg'),out=block.querySelector('output'),points=[...plot.querySelectorAll('circle')];
plot.setAttribute('tabindex','0');
let idx=points.length-1;
function mark(i){
 idx=Math.max(0,Math.min(points.length-1,i));
 points.forEach((p,k)=>p.style.opacity=k===idx?'1':'0');
 out.textContent=points[idx].dataset.label;out.hidden=false;
 out.style.left=Math.max(0,Math.min(block.clientWidth-out.offsetWidth,points[idx].getBoundingClientRect().left-block.getBoundingClientRect().left-out.offsetWidth/2))+'px';
}
plot.onpointermove=e=>mark(Math.round((e.clientX-plot.getBoundingClientRect().left)/plot.clientWidth*(points.length-1)));
plot.onfocus=()=>mark(idx);
plot.onkeydown=e=>{if(['ArrowRight','ArrowLeft'].includes(e.key)){e.preventDefault();mark(idx+(e.key==='ArrowRight'?1:-1))}};
plot.onpointerleave=plot.onblur=()=>{mark(points.length-1);out.hidden=true};
})();

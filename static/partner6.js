(()=>{
const box=document.querySelector('#wait6');
if(box && +box.dataset.seconds>0){
 const end=Date.now()+1000*Number(box.dataset.seconds);
 const tick=()=>{
 const left=Math.ceil((end-Date.now())/1000);
 box.textContent=left>0?'Use the next authenticator code in '+left+'s.':'Enter the new code from your authenticator.';
 if(left>0)setTimeout(tick,1000);
 };tick();
}
const hero=document.querySelector('.reseller5');
if(!hero||!matchMedia('(pointer:fine) and (prefers-reduced-motion:no-preference)').matches)return;
let frame;
hero.addEventListener('pointermove',e=>{
 cancelAnimationFrame(frame);
 frame=requestAnimationFrame(()=>{
 const r=hero.getBoundingClientRect();
 hero.style.setProperty('--mx',e.clientX-r.left+'px');
 hero.style.setProperty('--my',e.clientY-r.top+'px');
 });
});
hero.addEventListener('pointerleave',()=>{cancelAnimationFrame(frame);hero.style.removeProperty('--mx');hero.style.removeProperty('--my')});
})();

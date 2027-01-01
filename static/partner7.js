(()=>{
document.querySelectorAll('.badge7 img').forEach(img=>{
 const failed=()=>img.remove();
 img.addEventListener('error',failed);
 if(img.complete&&!img.naturalWidth)failed();
});
const otp=document.querySelector('.otp7');
if(otp)otp.addEventListener('paste',e=>{
 const code=e.clipboardData.getData('text').replace(/[\s-]/g,'');
 if(/^\d{6}$/.test(code)){e.preventDefault();otp.value=code;}
});
const toggle=document.querySelector('#time7');
if(!toggle)return;
const events=[...document.querySelectorAll('.event7')];
const fmt=new Intl.DateTimeFormat(undefined,{dateStyle:'medium',timeStyle:'short'});
let local=false;
for(const row of events)row.cells[0].dataset.utc=row.cells[0].textContent;
toggle.onclick=()=>{
 local=!local;
 toggle.textContent=local?'Use UTC':'Use local time';
 const th=document.querySelector('.list th');
 if(th)th.textContent=local?'Time (local)':'Time (UTC)';
 const summary=document.querySelector('.intro p');
 if(summary)summary.textContent='Latest 200 workspace actions · '+(local?fmt.resolvedOptions().timeZone:'UTC');
 for(const row of events){
 const c=row.cells[0];c.textContent=local?fmt.format(new Date(+c.dataset.time*1000)):c.dataset.utc;
 }
 if(typeof showRows==='function')showRows(true);
};
document.querySelector('#export7').onclick=()=>{
 const data=events.map(r=>({utc:new Date(+r.cells[0].dataset.time*1000).toISOString(),account:r.cells[1].textContent,action:r.cells[2].textContent,category:r.dataset.provider}));
 const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));
 a.download='obrix-activity.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
})();

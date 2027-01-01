(()=>{
const by=id=>document.getElementById(id);
if(by('print9'))by('print9').onclick=()=>window.print();
if(by('fold9')){
 try{if(localStorage.fold9==='1')document.body.classList.add('fold9')}catch{}
 by('fold9').onclick=()=>{const b=document.body.classList.toggle('fold9');try{localStorage.fold9=b?'1':'0'}catch{}};
}
const p=by('sample9');
if(!p)return;
p.classList.add('loading');
async function poll(){
 if(document.hidden)return;
 try{
 const res=await fetch(p.dataset.url);if(!res.ok)throw Error();
 const rows=await res.json(),r=rows.at(-1);
 p.textContent='CPU '+Number(r.cpu).toFixed(1)+'% · RAM '+Math.round(r.ram/1048576)+' MiB · Disk '+Math.round(r.disk/1048576)+' MiB';
 const ctx=by('plot9').getContext('2d');
 ctx.clearRect(0,0,620,96);
 for(const [k,col] of [['cpu','#51baff'],['ram','#45e5bb']]){
 const peak=Math.max(1,...rows.map(x=>x[k]));
 ctx.strokeStyle=col;ctx.beginPath();ctx.lineWidth=2;
 rows.forEach((s,i)=>ctx.lineTo(i*620/Math.max(1,rows.length-1),90-80*s[k]/peak));ctx.stroke();
 }
 by('plot9').title='CPU in blue and RAM in green, scaled to their own recent peaks';
 }catch{p.textContent='Metrics unavailable. Check the panel connection.'}
 finally{p.classList.remove('loading')}
}
poll();setInterval(poll,20000);
})();

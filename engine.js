const COLS=6,ROWS=4,CELLS=24,MAXWIN=5000;
const SYM=[['vide',42.5],['billets',20],['montre',13],['bague',10],['lingot',6],['diamant',3],['coffre',2.2]];
const SYM_FS=[['vide',46],['billets',20],['montre',13],['bague',10],['lingot',6],['diamant',3],['coffre',1.6]];
const PAY={billets:{7:0.5,9:2,11:8,13:30},montre:{5:0.5,7:2,9:10,11:40},bague:{5:1,6:2,8:10,10:50},lingot:{4:1,5:3,7:20,9:100},diamant:{3:1.5,4:5,5:20,7:150}};
const FS_BY={3:8,4:10,5:12};
function pickW(t,R){const tot=t.reduce((a,b)=>a+b[1],0);let r=R()*tot;for(const[k,w]of t){if((r-=w)<0)return k}return t[0][0]}
function payFor(k,n){const t=PAY[k];if(!t)return 0;let p=0;for(const c in t)if(n>=+c)p=t[c];return p}
function evalGrid(g){const c={};g.forEach(k=>c[k]=(c[k]||0)+1);const wins=[];for(const k in PAY){const p=payFor(k,c[k]||0);if(p)wins.push({sym:k,n:c[k],pay:p})}return{counts:c,wins,total:wins.reduce((a,w)=>a+w.pay,0)}}
// Un tour complet (base + bonus éventuel), sans état : renvoie une suite d'événements comme un "book".
function playRound(R,forceBonus){const ev=[];let total=0;
 let g=Array.from({length:CELLS},()=>pickW(SYM,R));
 if(forceBonus){const idx=[...Array(CELLS).keys()].sort(()=>R()-.5).slice(0,3);idx.forEach(i=>g[i]='coffre')}
 const e=evalGrid(g);total+=e.total;ev.push({type:'reveal',grid:g,wins:e.wins,win:e.total});
 const sc=e.counts.coffre||0;
 if(sc>=3){let spins=FS_BY[Math.min(sc,5)],mult=1;ev.push({type:'bonusStart',spins});
  for(let i=0;i<spins;i++){const fg=Array.from({length:CELLS},()=>pickW(SYM_FS,R));const fe=evalGrid(fg);
   mult+=fe.counts.coffre||0;const w=fe.total*mult;total+=w;ev.push({type:'reveal',grid:fg,wins:fe.wins,win:w,mult,left:spins-i-1});
   if(total>=MAXWIN)break}
  ev.push({type:'bonusEnd'})}
 const capped=total>=MAXWIN;if(capped)total=MAXWIN;
 return{events:ev,payout:total,capped}}
if(typeof module!=='undefined')module.exports={playRound,PAY,SYM,FS_BY,MAXWIN};

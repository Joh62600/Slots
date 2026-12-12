const {playRound}=require('./engine.js');const R=Math.random;
for(const fb of [false,true]){let N=fb?2e5:2e6,ret=0,hit=0,bon=0,max=0,big=0;
for(let i=0;i<N;i++){const r=playRound(R,fb);ret+=r.payout;if(r.payout>0)hit++;if(r.events.length>1)bon++;if(r.payout>max)max=r.payout;if(r.capped)big++}
console.log(fb?'BONUS':'BASE','avg',(ret/N).toFixed(4),'hit',(hit/N).toFixed(3),'bonus 1/',Math.round(N/bon),'max',max,'capped',big)}

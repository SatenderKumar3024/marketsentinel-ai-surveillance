const assert=require("node:assert/strict");
const a=require("../frontend/analytics.js");
const row=(seq,price,qty,status="OK",kind="TRADE")=>({status,event:{seq,price,qty,kind}});
assert.deepEqual(a.tradeBuckets([row(1,100,3),row(2,105,4),row(3,99,2),row(4,102,1),row(5,200,99,"INVALID_SIGNATURE"),row(11,90,5)]),[{bucket:0,open:100,high:105,low:99,close:102,volume:10},{bucket:1,open:90,high:90,low:90,close:90,volume:5}]);
assert.equal(a.signedImbalance({levels:{BUY:[[1,3]],SELL:[[2,1]]}}),.5);
assert.deepEqual(a.categoryCounts([{alert:true,status:"OK"},{alert:false,status:"OK"},{alert:true,status:"DUPLICATE"}]),[["SURVEILLANCE_INDICATOR",1],["DUPLICATE",1]]);
const store=new Map(),storage={getItem:k=>store.get(k),setItem:(k,v)=>store.set(k,v)},run={checkpoint:{body:'{"head":"x"}'},incidents:[{id:"INC-001"}]},review={id:"INC-001",disposition:"Escalated",note:"fixture",time:"now"};
assert.equal(a.saveReviewHistory(run,[review],storage),true);assert.deepEqual(a.loadReviewHistory(run,storage),[review]);
console.log("Replay analytics and persistent review tests passed");

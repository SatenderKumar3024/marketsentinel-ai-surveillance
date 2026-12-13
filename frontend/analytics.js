"use strict";
// Pure replay calculations; no fabricated data or chart values.
function tradeBuckets(rows, size=10){
 const bins=new Map();
 for(const r of rows){if(r.status!=="OK"&&r.status!=="MODEL_UNAVAILABLE")continue;if(r.event.kind!=="TRADE")continue;const bucket=Math.floor((r.event.seq-1)/size),price=r.event.price,qty=r.event.qty;
 if(!bins.has(bucket))bins.set(bucket,{bucket,open:price,high:price,low:price,close:price,volume:0});
 const b=bins.get(bucket);b.high=Math.max(b.high,price);b.low=Math.min(b.low,price);b.close=price;b.volume+=qty;
 }return [...bins.values()].sort((a,b)=>a.bucket-b.bucket)
}
function signedImbalance(row){const b=row.levels.BUY.reduce((s,v)=>s+v[1],0),a=row.levels.SELL.reduce((s,v)=>s+v[1],0);return b+a?(b-a)/(b+a):null}
function categoryCounts(rows){const m=new Map();for(const r of rows){if(!r.alert)continue;const k=r.status==="OK"?"SURVEILLANCE_INDICATOR":r.status;m.set(k,(m.get(k)||0)+1)}return [...m].sort((a,b)=>b[1]-a[1])}
function scenarioExpectations(s){return ({normal:[],unusual_activity:["SURVEILLANCE_INDICATOR"],account_link:["SURVEILLANCE_INDICATOR"],duplicate:["DUPLICATE"],integrity:["INVALID_SIGNATURE","UNAUTHORIZED_SOURCE","SEQUENCE_GAP","MALFORMED"],model_failure:["MODEL_UNAVAILABLE"],load:[],regime_shift:[]})[s]||[]}
function fixtureIdentity(run){return "marketsentinel:reviews:v2:"+JSON.parse(run.checkpoint.body).head}
function loadReviewHistory(run,storage){try{const rows=JSON.parse(storage.getItem(fixtureIdentity(run))||"[]");const valid=new Set(run.incidents.map(i=>i.id));return Array.isArray(rows)?rows.filter(r=>r&&valid.has(r.id)&&["Open","Under review","False positive","Escalated","Resolved"].includes(r.disposition)&&typeof r.note==="string"&&typeof r.time==="string"):[]}catch{return []}}
function saveReviewHistory(run,rows,storage){try{storage.setItem(fixtureIdentity(run),JSON.stringify(rows));return true}catch{return false}}
if(typeof module!=="undefined")module.exports={tradeBuckets,signedImbalance,categoryCounts,scenarioExpectations,fixtureIdentity,loadReviewHistory,saveReviewHistory};

import assert from 'node:assert/strict';
import {mkdir} from 'node:fs/promises';
import {spawn} from 'node:child_process';
import {get} from 'node:http';
import {chromium} from 'playwright';
const server=spawn('python',['-m','http.server','18765','--bind','127.0.0.1','--directory','site'],{stdio:'inherit'});
const base='http://127.0.0.1:18765/';
const status=()=>new Promise((resolve,reject)=>{const r=get(base,{agent:false},res=>{res.resume();res.on('end',()=>resolve(res.statusCode));res.on('error',reject)});r.on('error',reject);r.setTimeout(1500,()=>r.destroy())});
let browser;
try{
 for(let i=0;i<50;i++){try{if(await status()===200)break}catch{}if(i===49)throw Error('static server not ready');await new Promise(r=>setTimeout(r,200))}
 await mkdir('visual-evidence',{recursive:true});browser=await chromium.launch({headless:true});
 const page=await browser.newPage({viewport:{width:1440,height:900}}),errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 await page.goto(base);await page.waitForFunction(()=>document.querySelector('#scenario')?.options.length>0&&document.querySelector('#kpis')?.children.length>0);
 const before=await page.locator('#progress').innerText();
 await page.locator('#step').click();assert.notEqual(await page.locator('#progress').innerText(),before);
 assert.ok(await page.locator('#midchart').count());assert.ok(await page.locator('#comparison tr').count()>0);
 await page.locator('#reset').click();assert.equal(await page.locator('#progress').innerText(),before);
 await page.screenshot({path:'visual-evidence/desktop.png',fullPage:true});
 await page.setViewportSize({width:390,height:844});assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
 await page.screenshot({path:'visual-evidence/mobile.png',fullPage:true});
 assert.deepEqual(errors,[]);console.log('MarketSentinel visual verification: replay, reset, model table, responsive width, no page exceptions');
}finally{if(browser)await browser.close();server.kill();}

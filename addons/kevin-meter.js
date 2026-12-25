(()=>{
const box=document.createElement('div')
box.id='kevinMeter'
document.getElementById('foot').append(box)
const css=document.createElement('style')
css.textContent=`
#kevinMeter{box-sizing:border-box;width: min(224px,94vw);font:11px/1.3 "Microsoft YaHei UI",sans-serif;font-variant-numeric:tabular-nums;background:linear-gradient(115deg,#201e3af5,#363151f5);border:1px solid #988ac3;border-radius:14px;padding:5px 10px;color:#fcfaff;cursor:ns-resize;box-shadow:0 2px 5px #160f3424}
#kevinMeter div{display:flex;align-items:center;justify-content:space-between;gap:4px;height:16px;white-space:nowrap}
#kevinMeter header{display:flex;justify-content:space-between;color:#e0d4ff;font-size:10px;line-height:13px}
#kevinMeter i{height:4px;flex:1;background:#595375;border-radius:4px;overflow:hidden}
#kevinMeter b{display:block;height:100%;border-radius:4px}
#kevinMeter small{color:#e0daee;font-size:10px}
#kevinMeter strong{color:#95f3dc;font-weight:600}
#caption:not(:empty)~#kevinMeter{padding-block:1px}
`
document.head.append(css)
if(typeof hitElements!=='undefined'){hitElements.push(box);hitResize.observe(box);scheduleHitRects()}
let page=0,paused=false,until=Date.now()+9000
const num=n=>n==null?'—':n>=1e6?(n/1e6).toFixed(2)+'M':n>=1e3?(n/1e3).toFixed(1)+'K':String(n)
const bar=p=>'<i><b style="width:'+Math.min(100,Math.max(0,p))+'%;background:'+(p<15?'#ffaf96':'#86ead8')+'"></b></i>'
function paint(){
 const d=window.kevinStats,now=Date.now()/1000
 if(!d){box.textContent='等待本地 Codex 用量数据…';return}
 if(!paused&&Date.now()>until){page=(page+1)%3;until=Date.now()+9000}
 const row=(a,b,c='')=>'<div>'+a+'<strong>'+b+'</strong>'+c+'</div>'
 let title=['剩余额度 · 距重置','本会话 · Token','上下文 · 本会话'][page],body=''
 if(page===0){
 for(let j=0;j<2;j++){
 const [m,u,r]=d.quota[j]||[],left=Math.max(0,Math.round(100-u)),t=Math.ceil((r-now)/60)
 const label=m===10080?'每周':m?m/60+' h':'额度'
 let when=t>=1440?Math.floor(t/1440)+'天'+Math.floor(t%1440/60)+'时':Math.floor(t/60)+'时'+t%60+'分'
 body+=t>0?row(label,left+'%',bar(left)+'<small>'+when+'</small>'):row(label,r?'等待刷新':'暂无数据')
 }
 }else if(page===1){
 body=row('今日',num(d.today),'<small>累计 '+num(d.total)+'</small>')+row('输入',num(d.inp),'<small>输出 '+num(d.out)+'</small>')
 }else{
 const p=d.cap&&d.ctx!=null?Math.round(d.ctx/d.cap*100):null
 body=row('已用',p==null?'—':p+'%',bar(100-(p||0))+'<small>'+num(d.ctx)+' / '+num(d.cap)+'</small>')+row('压缩',d.comp+' 次','<small>Git '+(d.git===-1?'非仓库':d.git==null?'未知':d.git+' 项变更')+'</small>')
 }
 const stale=now-d.heartbeat>25?'离线 · ':now-d.at>900?'快照 · ':''
 const h='<header>'+stale+title+'<span>'+(paused?'Ⅱ ':'')+['● ○ ○','○ ● ○','○ ○ ●'][page]+'</span></header>'+body
 if(box.innerHTML!==h)box.innerHTML=h
 box.title='悬停暂停轮播，滚轮上下翻页。统计时间 '+new Date(d.at*1000).toLocaleString()+'，输入含缓存 '+num(d.cached)
}
let delta=0,last=0
function hover(on){
 if(paused===on)return
 paused=on;until=Date.now()+9000;delta=0;paint()
}
box.addEventListener('pointerenter',()=>hover(true))
box.addEventListener('pointerleave',()=>hover(false))
box.addEventListener('wheel',e=>{
 if(!e.deltaY)return
 e.preventDefault();e.stopPropagation()
 hover(true)
 const now=performance.now()
 if(now-last>250||delta*e.deltaY<0)delta=0
 last=now
 delta+=e.deltaY
 if(e.deltaMode===0&&Math.abs(delta)<36)return
 page=(page+(delta>0?1:2))%3
 delta=0;paint()
},{passive:false,capture:true})
function refresh(){let s=document.createElement('script');s.src='kevin-stats.js?v='+Date.now();s.onload=s.onerror=()=>{s.remove();paint()};document.head.append(s)}
refresh();setInterval(refresh,5000);setInterval(paint,1000)
})()

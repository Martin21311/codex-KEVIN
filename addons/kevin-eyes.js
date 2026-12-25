(()=>{
 const body=document.getElementById('body')
 const layer=document.createElement('canvas')
 layer.width=layer.height=512
 layer.style.cssText='position:absolute;bottom:0;left:-27.5%;width:155%;height:100%;object-fit:contain;object-position:50% 100%;pointer-events:none'
 layer.setAttribute('role','img');body.append(layer)
 const g=layer.getContext('2d')
 const shapes=[
 [/idle|listening|look/,[[218,165,27,29],[288,164,27,28]],['M208 169 Q227 162 246 171 Q248 195 229 193 Q213 192 208 169','M287 171 Q302 160 324 165 Q319 193 298 192 Q285 191 287 171']],
 [/reading|searching/,[[216,196,28,23],[285,188,28,26]],['M207 197 Q225 194 244 202 Q243 222 224 219 Q213 217 207 197','M284 198 Q302 186 322 188 Q318 213 301 214 Q286 214 284 198']],
 [/running|writing|drawing|delegating/,[[216,201,28,23],[284,195,28,26]],['M207 200 Q227 200 244 207 Q243 226 224 224 Q211 221 207 200','M284 204 Q303 193 322 193 Q317 220 299 221 Q285 221 284 204']],
 [/thinking|busy_|swamped|compact/,[[237,174,34,29],[312,151,26,33]],['M223 190 Q241 174 269 175 Q278 201 253 202 Q233 205 223 190','M308 164 Q320 150 340 153 Q345 179 327 184 Q313 185 308 164']]
 ]
 let x=0,y=0,next=3000,prev='',last=0
 function refresh(){
  const s=document.createElement('script')
  s.src='kevin-look.js?v='+Date.now()
  s.onload=s.onerror=()=>{s.remove();setTimeout(refresh,90)}
  document.head.append(s)
 }
 refresh()
 function render(t){
  requestAnimationFrame(render)
  if(t-last<30)return
  last=t
  const [dx,dy,close]=window.kevinLook||[0,0,0]
  x+=(dx/12-x)*.32;y+=(dy/12-y)*.32
  const file=(active.getAttribute('src')||'').split(/[?#]/)[0].split('/').pop().toLowerCase()
  const shape=shapes.find(v=>v[0].test(file))||(!file.endsWith('.png')&&shapes.find(v=>v[0].test(pose)))
  const ok=shape&&charId==='claude'&&active.naturalWidth===512&&active.complete&&active.classList.contains('on')&&!document.documentElement.matches('.moving,.sheet-on,.flipping')&&Date.now()-swappedAt>220
  if(t>next+170)next=t+2800+Math.random()*3500
  const blink=ok&&shape===shapes[0]?Math.max(0,1-Math.abs(t-next-82)/82):0
  const key=ok?[file,pose,x.toFixed(2),y.toFixed(2),close,blink].join('/'):''
  if(key===prev)return
  prev=key
  layer.setAttribute('aria-label','Kevin '+(ok?'视线 '+(dx>2?'右':dx< -2?'左':'中')+(dy>2?'下':dy< -2?'上':''):'姿态 '+pose+' '+charId+' '+active.naturalWidth))
  g.clearRect(0,0,512,512)
  body.style.rotate=ok?(x*2.4)+'deg':''
  body.style.translate=ok?(x*1.8)+'px '+(y*1.5-(close?3:0))+'px':''
  if(!ok)return
  for(let i=0;i<2;i++){
   const [a,b,w,h]=shape[1][i]
   g.save();g.clip(new Path2D(shape[2][i]))
   g.fillStyle='#fffaff';g.fillRect(a-18,b-8,w+36,h+16)
   g.drawImage(active,a,b,w,h,a+x*5,b+y*3,w,h)
   if(blink>0){
    const edge=b-5+(h+8)*blink
    g.fillStyle='#ffe7e3';g.fillRect(a-18,b-6,w+36,edge-b+6)
    g.strokeStyle='#4c2a3b';g.lineWidth=3;g.beginPath();g.moveTo(a-12,edge-5);g.quadraticCurveTo(a+w/2,edge+3,a+w+12,edge-6);g.stroke()
   }
   g.restore()
  }
 }
 body.style.transition='rotate .14s ease, translate .14s ease'
 requestAnimationFrame(render)
})()


<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><title>Le maître de la qualité : les dix commandements d’une règle Opquast</title>
<style>
@font-face{font-family:"Marianne";src:url("fonts/Marianne-Bold.woff2") format("woff2");font-weight:700}
@font-face{font-family:"Marianne";src:url("fonts/Marianne-Medium.woff2") format("woff2");font-weight:500}
*{box-sizing:border-box}html,body{margin:0;background:#0aa;overflow:hidden}
#root{position:relative;width:1920px;height:1080px;overflow:hidden;background:#12a5a8;font-family:"Marianne",sans-serif;font-weight:700}
#cam{position:absolute;inset:0}
.shot{position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover;opacity:0}
.txt{position:absolute;opacity:0}
.plate{left:80px;top:60px;width:max-content;max-width:1500px;padding:26px 46px;border-radius:26px;background:#fff;color:#1b1b4b;font-size:62px;line-height:1.35;box-shadow:0 12px 0 #1b1b4b33}
.plate.good{background:#0b5c3b;color:#fff}.plate.bad{background:#b3122d;color:#fff}
.numeral{left:1130px;width:220px;top:105px;font-size:150px;line-height:1.35;text-align:center;color:#c22f5c}
.stone{left:740px;width:1000px;top:330px;font-size:84px;line-height:1.3;text-align:center;color:#1b1b4b}
.stone,.engraved,.label{text-wrap:balance}.stone span{white-space:nowrap}
.plate.right{left:auto;right:80px}
.count{left:0;right:0;top:170px;text-align:center;font-size:520px;line-height:1.35;color:#fff;-webkit-text-stroke:14px #10103a;paint-order:stroke fill}
.title{left:50%;margin-left:-800px;width:1600px;top:70px;padding:30px 40px;border-radius:30px;background:#10103a;color:#fff;font-size:100px;line-height:1.3;text-align:center}
.title.small{width:760px;margin-left:-380px;top:36px;font-size:58px;padding:16px 30px}
.label{padding:10px 12px;border-radius:16px;background:#10103a;color:#fff;line-height:1.35;text-align:center}
.letter{font-size:210px;line-height:1.25;text-align:center;color:#b3124a}
.engraved{line-height:1.35;text-align:center;color:#1b1b4b}
.step{left:80px;top:50px;padding:12px 40px 12px 12px;border-radius:26px;background:#10103a;color:#fff;font-size:56px;line-height:1.35;display:flex;align-items:center;gap:30px}
.step b{display:block;width:120px;text-align:center;border-radius:18px;background:#ffe14d;color:#10103a;font-size:88px;line-height:1.35}.step small{font-size:38px;font-weight:500}
.rule{left:80px;top:232px;width:max-content;max-width:1500px;padding:22px 40px;border-radius:24px;background:#fff;color:#1b1b4b;font-size:54px;line-height:1.35}
.rule.good{background:#0b5c3b;color:#fff}.rule.bad{background:#b3122d;color:#fff}
.stamp{left:640px;width:640px;top:560px;padding:12px 20px;border-radius:18px;background:#0b5c3b;color:#fff;font-size:50px;line-height:1.35;text-align:center}
.credits{left:160px;width:1600px;top:300px;padding:44px 60px;border-radius:30px;background:#10103a;color:#fff;font-size:38px;line-height:1.6;text-align:center;font-weight:500}
#caption{position:absolute;left:50%;bottom:44px;transform:translateX(-50%);padding:14px 32px;border-radius:14px;background:#10103af2;font-size:42px;line-height:1.35;text-align:center;color:#fff;white-space:nowrap}
#caption.A{color:#ffe14d}
</style></head><body>
<div id="root" data-composition-id="scene" data-width="1920" data-height="1080" data-start="0" data-duration="__DURATION__">
<div id="cam">
__IMAGES__
</div><div id="texts"></div><div id="caption"></div>
__AUDIO__
</div>
<script>
const SHOTS=__SHOTS__,TEXTS=__TEXTS__,CUES=__CUES__,DURATION=__DURATION__;
(function(){
const $=id=>document.getElementById(id),clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),mix=(a,b,p)=>a+(b-a)*p;
const out=p=>1-Math.pow(1-clamp(p,0,1),4);
const back=p=>{p=clamp(p,0,1)-1;return 1+2.4*p*p*p+1.4*p*p};
const nodes=TEXTS.map(([kind,,,html,words,style])=>{const el=document.createElement("div");el.className="txt "+kind;el.style.cssText=style||"";
  el.innerHTML=words?html.split(" ").map(w=>"<span>"+w+"</span>").join(" "):html;$("texts").appendChild(el);return el});
let now=0;
function render(t){
  now=clamp(Number(t)||0,0,DURATION);
  const s=SHOTS.find(s=>now>=s[1]&&now<s[2])||SHOTS[SHOTS.length-1];
  document.querySelectorAll(".shot").forEach(i=>{i.style.opacity=i.id===s[0]?1:0});
  const e=out((now-s[1])/.7)*.35+clamp((now-s[1])/(s[2]-s[1]),0,1)*.65,a=s[3],b=s[4];
  $(s[0]).style.transform="translate("+mix(a[1],b[1],e)+"%,"+mix(a[2],b[2],e)+"%) scale("+mix(a[0],b[0],e)+")";
  $("cam").style.transform="scale(1.015) translateY("+5*Math.sin(now*1.7)+"px)";
  TEXTS.forEach(([kind,t0,t1,,words],i)=>{const el=nodes[i],on=now>=t0&&now<t1;
    el.style.visibility=on?"visible":"hidden";if(!on){el.style.opacity=0;return}
    el.style.opacity=Math.min(out((now-t0)/.2),clamp((t1-now)/.12,0,1));
    el.style.transform=words?"none":"scale("+(.6+.4*back((now-t0)/.45))+")";
    if(words)[...el.querySelectorAll("span")].forEach((w,k)=>{w.style.opacity=out((now-t0-words[k])/.18)});
  });
  const c=CUES.find(c=>now>=c.start&&now<c.end);
  $("caption").innerHTML=c?c.lines.join("<br>"):"";$("caption").className=c?c.who:"";$("caption").style.visibility=c?"visible":"hidden";
}
const tl={duration:()=>DURATION,seek:t=>(render(t),tl),totalTime:t=>t===undefined?now:(render(t),tl),time:t=>t===undefined?now:(render(t),tl),
progress:p=>p===undefined?now/DURATION:(render(p*DURATION),tl),pause:()=>tl,play:()=>tl,timeScale:()=>1};
window.__timelines=window.__timelines||{};window.__timelines["scene"]=tl;render(0);
})();
</script></body></html>

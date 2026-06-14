#!/usr/bin/env python3
"""Assemble the asset-based Pigeon Poop playable HTML."""
import json

ENGINE = open("/tmp/engine_core.js").read()
URIS = json.load(open("/tmp/asset_uris.json"))

# Build a JS object literal of the asset URIs
asset_js = "const ASSETS = " + json.dumps(URIS) + ";"

HTML = r"""<!DOCTYPE html>
<html lang="da">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
<title>Pigeon Poop</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Lilita+One&family=Nunito:wght@700;800;900&display=swap');

:root{
  --wood:#7a4a24; --wood-d:#4a2c14; --wood-l:#a06632;
  --panel:#2a1c10; --panel-l:#43301c;
  --gold:#ffc83d; --gold-d:#e8941c;
  --green:#5ec85e; --green-d:#3da33d;
  --cream:#f7e8c8;
  --txt:#fff5e6;
  --cell:rgba(36,22,54,.62); --cell-edge:rgba(255,255,255,.10);
  --shadow:rgba(0,0,0,.5);
}
*{margin:0;padding:0;box-sizing:border-box;-webkit-tap-highlight-color:transparent;}
html,body{height:100%;}
body{
  font-family:'Nunito',sans-serif;color:var(--txt);
  background:#0d0a14;display:flex;align-items:center;justify-content:center;overflow:hidden;user-select:none;
}
img{display:block;-webkit-user-drag:none;user-drag:none;}

#stage{
  position:relative;width:100%;height:100%;max-width:1280px;max-height:960px;
  aspect-ratio:1448/1086;overflow:hidden;
  background:#1a2535 center/cover no-repeat;
}
#bgimg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:0;}
#vignette{position:absolute;inset:0;z-index:1;pointer-events:none;
  background:radial-gradient(ellipse at 50% 48%, transparent 40%, rgba(0,0,0,.28) 100%);}

#cabinet{position:absolute;inset:0;z-index:2;display:flex;flex-direction:column;align-items:center;}

/* logo sits in the board's top banner */
#logo{position:absolute;top:11%;left:50%;transform:translateX(-50%);
  width:28%;max-width:380px;z-index:7;filter:drop-shadow(0 5px 8px rgba(0,0,0,.4));}

/* roosting pigeons around the top (positions from Figma) */
.roost{position:absolute;z-index:6;filter:drop-shadow(0 6px 7px rgba(0,0,0,.45));}
#rp2{left:17%;top:5%;width:11%;}
#rp3{left:29%;top:0.5%;width:12.5%;}
#rp1{left:45%;top:0.5%;width:12.4%;}
#rp4{left:63%;top:0%;width:11.4%;transform:rotate(12deg);}
#rp5{left:84%;top:21%;width:13%;transform:rotate(-171deg);}

/* play field - the board IMAGE is the frame; cells sit over its felt */
#field{position:absolute;left:50%;top:11.5%;transform:translateX(-50%);
  height:73%;width:auto;max-width:95%;z-index:4;
  display:flex;align-items:flex-start;justify-content:center;}

/* board wrapper keeps the image's native 587:400 ratio */
#boardwrap{position:relative;height:100%;aspect-ratio:587/400;}
#boardimg{position:absolute;inset:0;width:100%;height:100%;
  filter:drop-shadow(0 14px 26px rgba(0,0,0,.55));}

/* the 6x5 cell layer is positioned at runtime to exactly match the felt
   area of the rendered board image (see positionGrid() in JS). The board
   art has slight perspective so edge rows/cols are narrower - we use the
   measured proportions rather than equal cells. */
#grid{position:absolute;display:grid;
  grid-template-columns:minmax(0,14.45fr) minmax(0,18.28fr) minmax(0,18.06fr) minmax(0,18.06fr) minmax(0,18.28fr) minmax(0,12.87fr);
  grid-template-rows:minmax(0,13.85fr) minmax(0,23.46fr) minmax(0,23.85fr) minmax(0,23.46fr) minmax(0,15.38fr);
  z-index:2;}
.cell{
  position:relative;display:flex;align-items:center;justify-content:center;overflow:visible;
}
.cell .symimg{width:90%;height:90%;object-fit:contain;
  filter:drop-shadow(0 4px 5px rgba(0,0,0,.45));
  will-change:transform;}
.cell.win{box-shadow:inset 0 0 0 3px var(--gold),0 0 16px var(--gold);border-radius:8px;}
.cell.win .symimg{animation:pop .5s ease infinite alternate;}
@keyframes pop{from{transform:scale(1);}to{transform:scale(1.14);}}

/* drop-in animation: symbol falls from above the cell and settles with a bounce */
@keyframes dropIn{
  0%{transform:translateY(-180%) scaleY(1.12);opacity:0;}
  55%{opacity:1;}
  72%{transform:translateY(6%) scaleY(.9);}
  85%{transform:translateY(-3%) scaleY(1.04);}
  100%{transform:translateY(0) scaleY(1);}
}
.cell .symimg.dropping,
.cell .wildwrap.dropping,
.cell .bonusimg.dropping{animation:dropIn .42s cubic-bezier(.25,.9,.35,1.2) both;}

/* poop-splat WILD (real art) */
.wildwrap{position:absolute;inset:2%;display:flex;align-items:center;justify-content:center;
  animation:splatIn .42s cubic-bezier(.2,1.4,.4,1);}
.wildimg{width:100%;height:100%;object-fit:contain;
  filter:drop-shadow(0 3px 5px rgba(0,0,0,.4));}
@keyframes splatIn{0%{transform:scale(0) rotate(-30deg);}70%{transform:scale(1.12) rotate(4deg);}100%{transform:scale(1) rotate(0);}}
/* multiplier value overlaid on the wild splat */
.wmult{position:absolute;font-family:'Lilita One';font-size:min(4vw,34px);
  color:#ffce3a;-webkit-text-stroke:2.5px #6b3a08;letter-spacing:-1px;line-height:1;
  text-shadow:0 3px 0 rgba(120,70,10,.5),0 0 12px rgba(255,200,60,.6);
  top:50%;left:50%;transform:translate(-50%,-58%);}
.wildwrap.sticky .wildimg{filter:drop-shadow(0 0 0 3px var(--gold)) drop-shadow(0 0 10px rgba(255,200,60,.7)) drop-shadow(0 3px 5px rgba(0,0,0,.4));}
.wildwrap.upgrade{animation:upg .55s ease;}
@keyframes upg{0%,100%{transform:scale(1);}42%{transform:scale(1.32);}}

/* BONUS scatter (real art) */
.bonusimg{filter:drop-shadow(0 0 14px rgba(255,200,60,.7)) drop-shadow(0 3px 5px rgba(0,0,0,.4));
  animation:bonusPulse 1.1s ease-in-out infinite;}
@keyframes bonusPulse{0%,100%{transform:scale(1);}50%{transform:scale(1.06);}}

/* side meters (absolute, left edge like figma) */
#side{position:absolute;left:-1%;top:10.5%;width:15%;max-width:200px;z-index:5;
  display:flex;flex-direction:column;align-items:center;gap:2%;}
.metric{position:relative;width:100%;}
.metric img{width:100%;filter:drop-shadow(0 6px 8px rgba(0,0,0,.45));}
.metric .ov{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;}
.levelnum{font-family:'Lilita One';font-size:min(3.2vw,30px);color:#fff;
  -webkit-text-stroke:1px #2b6ea0;text-shadow:0 2px 4px rgba(0,0,0,.4);
  position:absolute;top:50%;left:50%;transform:translate(-50%,-30%);}
.hitcount{position:absolute;top:50%;left:50%;transform:translate(-50%,10%);
  font-family:'Lilita One';font-size:min(2.4vw,22px);color:var(--cream);text-shadow:0 2px 3px rgba(0,0,0,.5);}
.hitbar{position:absolute;left:50%;bottom:14%;transform:translateX(-50%);
  width:62%;height:9%;min-height:8px;background:rgba(0,0,0,.55);border-radius:6px;overflow:hidden;
  border:1.5px solid rgba(0,0,0,.6);}
.hitbar i{display:block;height:100%;width:0;background:linear-gradient(90deg,#9bff3a,#3da33d);
  transition:width .4s cubic-bezier(.2,.9,.3,1);box-shadow:0 0 8px #9bff3a;}

/* flying pigeon overlay */
#flock{position:absolute;inset:0;pointer-events:none;z-index:20;overflow:visible;}
.bird{position:absolute;width:14%;will-change:transform;filter:drop-shadow(0 6px 6px rgba(0,0,0,.45));}

/* level up toast */
#levelup{position:absolute;left:50%;top:32%;transform:translateX(-50%) scale(0);z-index:30;
  font-family:'Lilita One';font-size:min(4vw,38px);color:#fff;text-align:center;
  background:linear-gradient(var(--green),var(--green-d));padding:.4em .8em;border-radius:14px;
  border:4px solid #2a7a2a;box-shadow:0 8px 0 rgba(0,0,0,.3);}
#levelup small{display:block;font-size:.4em;color:#dfffd0;}

/* big win overlay - covers the whole stage, uses the real win-screen art */
#bigwin{position:absolute;inset:0;display:none;align-items:center;justify-content:center;
  z-index:80;background:radial-gradient(ellipse at 50% 45%, rgba(30,18,55,.5), rgba(8,4,14,.86) 75%);
  backdrop-filter:blur(3px);overflow:hidden;}
#bigwin.show{display:flex;}
/* the win banner image (NICE / BIG / SENSATIONAL) */
#bigwin .banner{position:relative;width:62%;max-width:760px;
  transform:scale(0);will-change:transform;}
#bigwin.show .banner{animation:bannerIn .6s cubic-bezier(.2,1.7,.4,1) forwards;}
@keyframes bannerIn{0%{transform:scale(0) rotate(-10deg);}70%{transform:scale(1.08) rotate(3deg);}100%{transform:scale(1) rotate(0);}}
#bigwin .banner img{width:100%;display:block;filter:drop-shadow(0 12px 30px rgba(0,0,0,.5));}
/* the win amount, drawn in the banner's blue panel (~60% down) */
#bigwin .amt{position:absolute;left:50%;top:60%;transform:translate(-50%,-50%) scale(.6);
  font-family:'Lilita One';font-size:min(5vw,52px);color:#fff;
  -webkit-text-stroke:2.5px #1a4a7a;text-shadow:0 3px 6px rgba(0,0,0,.5),0 0 18px rgba(120,200,255,.5);
  opacity:0;white-space:nowrap;}
#bigwin.show .amt{animation:bwAmtIn .4s ease .4s forwards;}
@keyframes bwAmtIn{to{transform:translate(-50%,-50%) scale(1);opacity:1;}}
#bigwin .tap{position:absolute;bottom:7%;font-family:'Nunito';font-weight:900;font-size:min(2vw,15px);
  color:rgba(255,255,255,.7);letter-spacing:1px;text-transform:uppercase;opacity:0;animation:tapPulse 1.4s ease-in-out 1.4s infinite;}
@keyframes tapPulse{0%,100%{opacity:.3;}50%{opacity:.85;}}
/* extra coin burst on top of the banner art */
.coin{position:absolute;width:3.2%;aspect-ratio:1;border-radius:50%;
  background:radial-gradient(circle at 38% 32%,#fff4c2,var(--gold) 55%,var(--gold-d));
  box-shadow:0 0 8px rgba(255,200,60,.6),inset 0 -3px 4px rgba(150,90,10,.5);
  top:50%;left:50%;will-change:transform,opacity;}
.coin::after{content:"";position:absolute;inset:24% 38%;border-radius:50%;
  background:linear-gradient(rgba(255,255,255,.5),transparent);}

/* toast */
#msg{position:absolute;bottom:12.5%;left:50%;transform:translateX(-50%);z-index:50;
  background:rgba(0,0,0,.72);color:#fff;padding:.5em 1.2em;border-radius:20px;font-weight:900;
  font-size:min(1.8vw,15px);opacity:0;transition:.3s;pointer-events:none;white-space:nowrap;}
#msg.show{opacity:1;}

/* bottom bar */
#bar{position:absolute;left:0;right:0;bottom:0;z-index:30;height:10.5%;min-height:62px;
  display:flex;align-items:center;gap:1%;padding:0 1.2%;
  background:linear-gradient(180deg, rgba(26,18,12,.92),rgba(12,8,5,.96));
  border-top:2px solid rgba(74,44,20,.8);}
.ctrl{background:linear-gradient(var(--panel-l),var(--panel));border:2px solid var(--wood-d);
  border-radius:11px;padding:.4em .9em;display:flex;flex-direction:column;align-items:center;min-width:88px;}
.ctrl .lbl{font-size:min(1.1vw,10px);color:#c9a877;text-transform:uppercase;letter-spacing:1px;font-weight:800;}
.ctrl .val{font-family:'Lilita One';font-size:min(2.2vw,20px);color:var(--gold);line-height:1.1;}
.winbox .val{color:#fff;}
.betctrl{flex-direction:row;gap:.5em;}
.betmid{display:flex;flex-direction:column;align-items:center;}
.stepbtn{width:1.7em;height:1.7em;border-radius:50%;border:none;cursor:pointer;flex:none;
  font-family:'Lilita One';font-size:min(2.2vw,19px);color:#fff;background:linear-gradient(var(--green),var(--green-d));
  box-shadow:0 3px 0 #2a7a2a;}
.stepbtn:active{transform:translateY(2px);box-shadow:0 1px 0 #2a7a2a;}
.stepbtn.minus{background:linear-gradient(#c0563d,#9a3a22);box-shadow:0 3px 0 #6a2414;}
.spacer{flex:1;}
#buys{display:flex;gap:.5%;}
.buy{cursor:pointer;border:2px solid var(--wood-d);border-radius:10px;padding:.35em .7em;text-align:center;min-width:68px;
  background:linear-gradient(#7a4ba0,#542d78);box-shadow:0 4px 0 rgba(0,0,0,.4);transition:transform .08s;}
.buy:active{transform:translateY(2px);}
.buy .bt{font-family:'Lilita One';font-size:min(1.2vw,11px);color:#fff;line-height:1.05;}
.buy .bc{font-size:min(1.1vw,10px);color:var(--gold);font-weight:900;}
.buy.super{background:linear-gradient(#b06a2a,#8a4a14);}
.buy.storm{background:linear-gradient(#2a8fb0,#155f7a);}
.buy:disabled,#spin:disabled{filter:grayscale(.5) brightness(.8);cursor:default;}
#spin{cursor:pointer;border:none;border-radius:13px;padding:0 1.2em;height:84%;min-height:52px;
  background:linear-gradient(var(--green),var(--green-d));
  font-family:'Lilita One';font-size:min(2.6vw,25px);color:#fff;-webkit-text-stroke:1px #2a7a2a;
  box-shadow:0 5px 0 #2a7a2a;display:flex;flex-direction:column;align-items:center;justify-content:center;}
#spin small{font-size:.36em;-webkit-text-stroke:0;letter-spacing:1px;opacity:.85;}
#spin:active{transform:translateY(3px);box-shadow:0 2px 0 #2a7a2a;}

@media (max-width:760px){
  .ctrl{min-width:60px;padding:.3em .5em;}
  .buy{min-width:52px;}
  #side{width:18%;}
}
</style>
</head>
<body>
<div id="stage">
  <img id="bgimg" alt="" />
  <div id="vignette"></div>

  <div id="cabinet">
    <img id="logo" alt="Pigeon Poop" />
    <img class="roost" id="rp2" alt="" />
    <img class="roost" id="rp3" alt="" />
    <img class="roost" id="rp1" alt="" />
    <img class="roost" id="rp4" alt="" />
    <img class="roost" id="rp5" alt="" />

    <div id="side">
      <div class="metric" id="mLevel">
        <img id="imgLevel" alt="Level" />
        <div class="levelnum" id="levelNum">1</div>
      </div>
      <div class="metric" id="mHits">
        <img id="imgHits" alt="Poop Hits" />
        <div class="hitcount"><span id="hitNow">0</span>/<span id="hitNeed">7</span></div>
        <div class="hitbar"><i id="hitBar"></i></div>
      </div>
      <div class="metric" id="mHint">
        <img id="imgHint" alt="More hits more multipliers" />
      </div>
    </div>

    <div id="field">
      <div id="boardwrap">
        <img id="boardimg" alt="" />
        <div id="grid"></div>
        <div id="flock"></div>
        <div id="levelup"></div>
      </div>
    </div>
  </div>

  <div id="msg"></div>

  <div id="bigwin">
    <div class="banner"><img id="bwImg" alt="" /><div class="amt" id="bwAmt">€0</div></div>
    <div class="tap">Tryk for at fortsætte</div>
  </div>

  <div id="bar">
    <div class="ctrl"><span class="lbl">Balance</span><span class="val" id="balance">€1.000,00</span></div>
    <div class="ctrl betctrl">
      <button class="stepbtn minus" id="betDown">−</button>
      <div class="betmid"><span class="lbl">Bet</span><span class="val" id="bet">€1,00</span></div>
      <button class="stepbtn" id="betUp">+</button>
    </div>
    <div class="ctrl winbox"><span class="lbl">Win</span><span class="val" id="win">€0,00</span></div>
    <div class="ctrl" id="fsBox" style="display:none;"><span class="lbl">Free Spins</span><span class="val" id="fsCount">0 / 0</span></div>
    <div class="spacer"></div>
    <div id="buys">
      <div class="buy" id="buyBonus"><div class="bt">BONUS</div><div class="bc">100x</div></div>
      <div class="buy super" id="buySuper"><div class="bt">SUPER<br>BONUS</div><div class="bc">250x</div></div>
      <div class="buy storm" id="buyStorm"><div class="bt">STICKY<br>STORM</div><div class="bc">500x</div></div>
    </div>
    <button id="spin">SPIN<small>HOLD FOR AUTO</small></button>
  </div>
</div>

<script>
"use strict";
__ASSETS__
__ENGINE__

/* ============================ PRESENTATION ============================ */
const $=s=>document.querySelector(s);

// wire asset images
$("#bgimg").src=ASSETS.bg;
$("#boardimg").src=ASSETS.board;
$("#logo").src=ASSETS.logo;

// Position the 6x5 grid exactly over the felt area of the rendered board
// image. Felt bounds measured from the board art:
//   left 11.24%, top 26.0%, width 75.47%, height 65.0%
const FELT={left:0.1124, top:0.26, w:0.7547, h:0.65};
function positionGrid(){
  const img=$("#boardimg"), wrap=$("#boardwrap"), grid=$("#grid");
  const wr=wrap.getBoundingClientRect();
  if(!wr.width) return;
  // the image uses width/height:100% of wrap, so its box == wrap box
  grid.style.left  = (FELT.left*wr.width)+"px";
  grid.style.top   = (FELT.top*wr.height)+"px";
  grid.style.width = (FELT.w*wr.width)+"px";
  grid.style.height= (FELT.h*wr.height)+"px";
}
window.addEventListener("resize", positionGrid);
$("#boardimg").addEventListener("load", positionGrid);
$("#roostL").src=ASSETS.bird4;
$("#roostR").src=ASSETS.bird5;
$("#imgLevel").src=ASSETS.level;
$("#imgHits").src=ASSETS.poophits;
$("#imgHint").src=ASSETS.multhint;

const SYM_IMG={H1:ASSETS.H1,H2:ASSETS.H2,H3:ASSETS.H3,H4:ASSETS.H4,H5:ASSETS.H5,
  L1:ASSETS.L1,L2:ASSETS.L2,L3:ASSETS.L3,L4:ASSETS.L4};
const BIRDS=[ASSETS.bird1,ASSETS.bird2];

const grid=$("#grid"), flock=$("#flock");
let cells=[];
for(let row=0;row<5;row++)for(let r=0;r<6;r++){
  const d=document.createElement("div"); d.className="cell"; grid.appendChild(d); cells.push(d);
}
const cellAt=(r,row)=>cells[row*6+r];

let balance=1000_00, betLevels=[20,40,60,80,100,200,400,600,1000], betIdx=4, busy=false;
const engine=new Engine();
const eur=c=>"€"+(c/100).toLocaleString("da-DK",{minimumFractionDigits:2,maximumFractionDigits:2});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));

function refreshMoney(){ $("#balance").textContent=eur(balance); $("#bet").textContent=eur(betLevels[betIdx]); }
function setWinDisplay(c){ $("#win").textContent=eur(c); }
function setFlock(l){ $("#levelNum").textContent=l; }
function setHits(now,need){ $("#hitNow").textContent=now; $("#hitNeed").textContent=need;
  $("#hitBar").style.width=Math.min(100,(now/need)*100)+"%"; }
function toast(t){const m=$("#msg");m.textContent=t;m.classList.add("show");clearTimeout(m._t);m._t=setTimeout(()=>m.classList.remove("show"),1600);}

function renderCell(d,cell){
  d.className="cell"; d.innerHTML="";
  const n=cell.name;
  if(n==="W"||n==="WM"){
    const sp=document.createElement("div"); sp.className="wildwrap"+(cell.sticky?" sticky":"");
    const im=document.createElement("img"); im.className="wildimg"; im.src=ASSETS.wild; im.alt="WILD";
    sp.appendChild(im);
    if(n==="WM"){
      const a=document.createElement("div");a.className="wmult";a.textContent="x"+cell.mult;
      sp.appendChild(a);
    }
    d.appendChild(sp);
  } else if(n==="S"){
    const im=document.createElement("img");im.className="symimg bonusimg";im.src=ASSETS.bonus;im.alt="BONUS";
    d.appendChild(im);
  } else {
    const im=document.createElement("img");im.className="symimg";im.src=SYM_IMG[n];im.alt=n;d.appendChild(im);
  }
}
function renderBoard(detail){ for(let r=0;r<6;r++)for(let row=0;row<5;row++) renderCell(cellAt(r,row),detail[r][row]); }

async function spinReveal(detail){
  // Reel-drop: each column's 5 symbols fall in from above, staggered
  // top-to-bottom, with a small per-reel delay so reels land left-to-right.
  const reelDelay=70;   // ms between reels starting
  const rowDelay=55;    // ms between rows within a reel
  for(let r=0;r<6;r++){
    for(let row=0;row<5;row++){
      const d=cellAt(r,row);
      renderCell(d,detail[r][row]);
      const img=d.querySelector(".symimg, .wildwrap, .bonusimg");
      if(img){
        img.classList.add("dropping");
        img.style.animationDelay=(r*reelDelay + row*rowDelay)+"ms";
      }
    }
  }
  // wait for the last reel's last row to finish
  await sleep(5*reelDelay + 4*rowDelay + 460);
  // clean up animation classes
  for(let r=0;r<6;r++)for(let row=0;row<5;row++){
    const img=cellAt(r,row).querySelector(".dropping");
    if(img){img.classList.remove("dropping");img.style.animationDelay="";}
  }
}

async function animateSwarm(hits){
  const rect=grid.getBoundingClientRect();
  const n=Math.min(hits.length+2,6); const birds=[];
  for(let i=0;i<n;i++){
    const b=document.createElement("img");b.className="bird";b.src=BIRDS[Math.floor(Math.random()*BIRDS.length)];
    b.style.left="-16%";b.style.top=(8+Math.random()*72)+"%";flock.appendChild(b);birds.push(b);
  }
  const dur=640;
  birds.forEach((b,i)=>{
    b.animate([{transform:"translateX(0) translateY(0) rotate(6deg)"},
      {transform:`translateX(${rect.width+rect.width*0.2}px) translateY(${Math.random()*40-20}px) rotate(-5deg)`}],
      {duration:dur,delay:i*45,easing:"ease-in",fill:"forwards"});
  });
  await sleep(dur*0.42);
  for(const h of hits){
    const d=cellAt(h.reel,h.row);const mult=h.mult||1;
    renderCell(d,{name:mult>1?"WM":"W",mult,sticky:h.sticky});
    if(h.upgraded){const s=d.querySelector(".wildwrap");if(s)s.classList.add("upgrade");}
    await sleep(72);
  }
  await sleep(240); birds.forEach(b=>b.remove());
}

async function showWin(wins){
  for(const w of wins) for(const [r,row] of w.positions) cellAt(r,row).classList.add("win");
  await sleep(720);
  for(const w of wins) for(const [r,row] of w.positions) cellAt(r,row).classList.remove("win");
}

function spawnCoins(n){
  const bw=$("#bigwin");
  for(let i=0;i<n;i++){
    const c=document.createElement("div");c.className="coin";
    bw.appendChild(c);
    const ang=Math.random()*Math.PI*2;
    const dist=20+Math.random()*45;           // % of viewport
    const dx=Math.cos(ang)*dist, dy=Math.sin(ang)*dist - 10;
    const fall=40+Math.random()*40;
    c.animate([
      {transform:"translate(-50%,-50%) scale(.3)",opacity:1},
      {transform:`translate(${dx*4}px,${dy*4}px) scale(1)`,opacity:1,offset:.5},
      {transform:`translate(${dx*5}px,${(dy+fall)*5}px) scale(.7)`,opacity:0}
    ],{duration:1400+Math.random()*700,easing:"cubic-bezier(.2,.6,.4,1)",fill:"forwards"});
    setTimeout(()=>c.remove(),2300);
  }
}

async function bigWin(amountCents){
  const mult=amountCents/betLevels[betIdx];
  // three banner tiers: NICE (>=5x), BIG (>=15x), SENSATIONAL (>=50x)
  let img=null;
  if(mult>=50) img=ASSETS.winSensational;
  else if(mult>=15) img=ASSETS.winBig;
  else if(mult>=5) img=ASSETS.winNice;
  if(!img)return;
  const bw=$("#bigwin");
  $("#bwImg").src=img;
  $("#bwAmt").textContent=eur(0);
  $("#bwAmt").textContent=eur(0);
  bw.classList.add("show");
  // coin bursts scale with tier
  const bursts=mult>=50?5:mult>=15?4:3;
  for(let i=0;i<bursts;i++) setTimeout(()=>spawnCoins(14),300+i*280);

  // count-up: duration scales a bit with size, with easing.
  // Use a timer fallback so it works even if rAF is throttled.
  let skipped=false;
  const skip=()=>{skipped=true;};
  bw.addEventListener("pointerdown",skip);
  const dur=Math.min(2600, 1100+mult*8), t0=performance.now();
  await new Promise(res=>{
    const iv=setInterval(()=>{
      let k=Math.min(1,(performance.now()-t0)/dur);
      if(skipped)k=1;
      const e=1-Math.pow(1-k,2.4);
      $("#bwAmt").textContent=eur(Math.floor(amountCents*e));
      if(k>=1){clearInterval(iv);res();}
    }, 1000/60);
  });

  // hold for a guaranteed minimum, then allow tap-to-dismiss
  const holdMs=mult>=50?2600:1800;
  await new Promise(res=>{
    let done=false;const fin=()=>{if(done)return;done=true;cleanup();res();};
    const onTap=()=>fin();
    function cleanup(){bw.removeEventListener("pointerdown",onTap);clearTimeout(t);}
    bw.addEventListener("pointerdown",onTap);
    const t=setTimeout(fin, holdMs);
  });
  bw.classList.remove("show");
  bw.removeEventListener("pointerdown",skip);
}

function showLevelUp(level){
  const el=$("#levelup");el.innerHTML=`LEVEL ${level}!<small>Flock upgraded</small>`;
  el.animate([{transform:"translateX(-50%) scale(0)",opacity:0},
    {transform:"translateX(-50%) scale(1.1)",opacity:1,offset:.6},
    {transform:"translateX(-50%) scale(1)",opacity:1,offset:.82},
    {transform:"translateX(-50%) scale(1)",opacity:0}],
    {duration:1300,easing:"cubic-bezier(.2,1.4,.4,1)"});
}

async function playRound(mode){
  if(busy)return;busy=true;$("#spin").disabled=true;
  const betC=betLevels[betIdx];const m=CONFIG.betModes[mode];const cost=Math.round(betC*m.cost);
  if(cost>balance){toast("Ikke nok balance");busy=false;$("#spin").disabled=false;return;}
  balance-=cost;refreshMoney();setWinDisplay(0);
  const book=engine.run(mode);let roundWin=0;const inB=!!m.feature;
  $("#fsBox").style.display=inB?"flex":"none";
  for(const e of book.events){
    if(e.type==="reveal"){setFlock(e.gameType==="freegame"?engine.flock:1);await spinReveal(e.boardDetail);}
    else if(e.type==="featureBuy"){toast(mode==="sticky_storm"?"STICKY STORM!":mode==="super_bonus"?"SUPER BONUS!":"BONUS!");await sleep(400);}
    else if(e.type==="freeSpinsStart"){setFlock(e.startLevel);setHits((e.startLevel-1)*CONFIG.hitsPerLevel,e.startLevel*CONFIG.hitsPerLevel);$("#fsCount").textContent="0 / "+e.totalSpins;await sleep(300);}
    else if(e.type==="freeSpinCount"){$("#fsCount").textContent=e.current+" / "+e.total;}
    else if(e.type==="poopSwarm"){await animateSwarm(e.hits);setFlock(e.flockLevel);setHits(e.poopHits,Math.min(e.flockLevel,CONFIG.maxLevel)*CONFIG.hitsPerLevel);}
    else if(e.type==="flockLevelUp"){showLevelUp(e.flockLevel);setFlock(e.flockLevel);setHits(e.poopHits,Math.min(e.flockLevel,CONFIG.maxLevel)*CONFIG.hitsPerLevel);await sleep(1100);}
    else if(e.type==="boardUpdate"){renderBoard(e.boardDetail);await sleep(120);}
    else if(e.type==="winInfo"){roundWin+=Math.round(e.totalWin*betC);setWinDisplay(roundWin);await showWin(e.wins);}
    else if(e.type==="scatterTrigger"){toast(e.count+" BONUS! "+e.freeSpins+" FREE SPINS");$("#fsBox").style.display="flex";await sleep(900);}
    else if(e.type==="freeSpinsEnd"){await sleep(300);}
    else if(e.type==="finalWin"){roundWin=Math.round(e.amount*betC);}
  }
  setWinDisplay(roundWin);
  if(roundWin>0){await bigWin(roundWin);balance+=roundWin;refreshMoney();}
  $("#fsBox").style.display="none";setFlock(1);setHits(0,CONFIG.hitsPerLevel);
  busy=false;$("#spin").disabled=false;
}

$("#spin").addEventListener("click",()=>playRound("base"));
$("#buyBonus").addEventListener("click",()=>playRound("bonus"));
$("#buySuper").addEventListener("click",()=>playRound("super_bonus"));
$("#buyStorm").addEventListener("click",()=>playRound("sticky_storm"));
$("#betUp").addEventListener("click",()=>{if(betIdx<betLevels.length-1){betIdx++;refreshMoney();}});
$("#betDown").addEventListener("click",()=>{if(betIdx>0){betIdx--;refreshMoney();}});

renderBoard(engine.drawBoard());setFlock(1);setHits(0,CONFIG.hitsPerLevel);refreshMoney();
positionGrid(); setTimeout(positionGrid,200); setTimeout(positionGrid,600);
toast("Tryk SPIN — eller køb en bonus!");
</script>
</body>
</html>
"""

HTML = HTML.replace("__ASSETS__", asset_js).replace("__ENGINE__", ENGINE)
open("/home/claude/pigeon_poop/pigeon_poop_playable.html", "w").write(HTML)
print("Wrote playable HTML:", len(HTML), "chars")

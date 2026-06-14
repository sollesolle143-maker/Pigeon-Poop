const CONFIG = {
  numReels:6, numRows:5,
  paytable:{
    H1:{3:0.50,4:2.00,5:8.00,6:30.00},
    H2:{3:0.40,4:1.50,5:6.00,6:22.00},
    H3:{3:0.30,4:1.20,5:4.50,6:16.00},
    H4:{3:0.25,4:1.00,5:3.50,6:12.00},
    H5:{3:0.20,4:0.80,5:2.50,6:9.00},
    L1:{3:0.15,4:0.50,5:1.50,6:5.00},
    L2:{3:0.12,4:0.40,5:1.20,6:4.00},
    L3:{3:0.10,4:0.30,5:1.00,6:3.00},
    L4:{3:0.08,4:0.25,5:0.80,6:2.50},
  },
  scatterToFs:{3:8,4:12,5:15,6:20},
  minScatter:3,
  flockLevels:{
    1:{hits:[1,3], mw:{1:80,2:14,3:6}},
    2:{hits:[2,4], mw:{1:60,2:24,3:12,5:4}},
    3:{hits:[2,4], mw:{1:42,2:28,3:18,5:9,10:3}},
    4:{hits:[2,5], mw:{1:28,2:30,3:22,5:13,10:6,15:1}},
    5:{hits:[3,5], mw:{2:26,3:30,5:24,10:14,15:5,20:1}},
  },
  maxLevel:5, hitsPerLevel:7, symbolsPerLevel:12, tumbleSwarmChance:0.08,
  baseSwarmChance:0.10, bonusSwarmChance:0.30,
  stickyLadder:[1,2,3,5,8,12], maxStickyWilds:4,
  maxLineMult:25, maxWinCap:5000,
  winLevels:{1:0,2:5,3:15,4:50,5:150},
  betModes:{
    base:{cost:1,feature:null,freespins:0,startLevel:1,sticky:false},
    bonus:{cost:100,feature:"freespins",freespins:12,startLevel:1,sticky:false},
    super_bonus:{cost:250,feature:"freespins",freespins:12,startLevel:3,sticky:false},
    sticky_storm:{cost:500,feature:"freespins",freespins:12,startLevel:3,sticky:true},
  },
};

// Base symbol counts (same as python). Each reel gets its own SHUFFLED strip
// so symbols appear scattered, not stacked. Seeded RNG -> reproducible.
const STRIP = [].concat(
  Array(18).fill("L4"),Array(16).fill("L3"),Array(14).fill("L2"),Array(13).fill("L1"),
  Array(10).fill("H5"),Array(8).fill("H4"),Array(6).fill("H3"),Array(5).fill("H2"),Array(3).fill("H1"),
  Array(1).fill("S")
);

// small seeded PRNG (mulberry32) so the shuffled strips are stable across loads
function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
const _seed = mulberry32(20240607);
function shuffleStrip(src){
  const x=src.slice();
  for(let i=x.length-1;i>0;i--){const j=Math.floor(_seed()*(i+1));[x[i],x[j]]=[x[j],x[i]];}
  return x;
}
const REEL_STRIPS = [];
for(let r=0;r<6;r++) REEL_STRIPS.push(shuffleStrip(STRIP));

const rnd = (n)=>Math.floor(Math.random()*n);
function weighted(mw){
  const tot=Object.values(mw).reduce((a,b)=>a+b,0);
  let r=Math.random()*tot;
  for(const k in mw){ r-=mw[k]; if(r<=0) return parseInt(k); }
  return parseInt(Object.keys(mw)[0]);
}

class Engine{
  constructor(){ this.reset(); }
  reset(){
    this.events=[]; this.idx=0; this.totalWin=0;
    this.board=[]; this.flock=1; this.poop=0; this.progress=0; this.sticky={}; this.gametype="basegame";
    this._sticky=false;
  }
  ev(e){ e.index=this.idx++; this.events.push(e); }

  drawBoard(){
    const b=[];
    for(let r=0;r<CONFIG.numReels;r++){
      const strip=REEL_STRIPS[r];
      const stop=rnd(strip.length); const col=[];
      for(let row=0;row<CONFIG.numRows;row++) col.push({name:strip[(stop+row)%strip.length]});
      b.push(col);
    }
    return b;
  }
  names(){ return this.board.map(c=>c.map(x=>x.name)); }

  reapplySticky(){
    for(const key in this.sticky){
      const [r,row]=key.split(",").map(Number); const m=this.sticky[key];
      this.board[r][row]={name:m>1?"WM":"W",mult:m,sticky:true};
    }
  }

  flySwarm(){
    const lvl=CONFIG.flockLevels[this.flock];
    const [lo,hi]=lvl.hits; const num=lo+rnd(hi-lo+1);
    const cells=[];
    for(let r=0;r<CONFIG.numReels;r++)for(let row=0;row<CONFIG.numRows;row++)cells.push([r,row]);
    for(let i=cells.length-1;i>0;i--){const j=rnd(i+1);[cells[i],cells[j]]=[cells[j],cells[i]];}
    const chosen=cells.slice(0,num);
    const hits=[];
    const sticky=this.gametype!=="basegame"&&this._sticky;
    for(const [r,row] of chosen){
      let mult=weighted(lvl.mw);
      if(sticky){
        const key=r+","+row; let upgraded=false;
        if(this.sticky[key]!==undefined){
          const cur=this.sticky[key]; const lad=CONFIG.stickyLadder;
          let i2=lad.indexOf(cur); if(i2<0)i2=0;
          mult=lad[Math.min(i2+1,lad.length-1)]; this.sticky[key]=mult; upgraded=true;
          this.board[r][row]={name:mult>1?"WM":"W",mult,sticky:true};
          hits.push({reel:r,row,mult,sticky:true,upgraded});
        }else if(Object.keys(this.sticky).length<CONFIG.maxStickyWilds){
          mult=Math.max(mult,1); this.sticky[key]=mult;
          this.board[r][row]={name:mult>1?"WM":"W",mult,sticky:true};
          hits.push({reel:r,row,mult,sticky:true,upgraded});
        }else{
          // sticky board is full -> drop a normal (non-sticky) wild instead
          this.board[r][row]=mult>1?{name:"WM",mult}:{name:"W"};
          hits.push({reel:r,row,mult});
        }
      }else{
        this.board[r][row]=mult>1?{name:"WM",mult}:{name:"W"};
        hits.push({reel:r,row,mult});
      }
      this.poop++;
    }
    return hits;
  }

  // Raise flock level when accumulated winning-symbol progress crosses the
  // per-level threshold. Each level-up also fires a guaranteed swarm so new
  // wilds appear as the flock grows.
  maybeLevelByProgress(){
    let up=false;
    while(this.flock<CONFIG.maxLevel && this.progress>=CONFIG.symbolsPerLevel){
      this.progress-=CONFIG.symbolsPerLevel;
      this.flock++;
      up=true;
      // guaranteed swarm on level-up
      const hits=this.flySwarm();
      this.ev({type:"poopSwarm",hits,flockLevel:this.flock,poopHits:this.poop,gameType:this.gametype,onLevelUp:true});
      this.ev({type:"boardUpdate",board:this.names(),boardDetail:JSON.parse(JSON.stringify(this.board))});
    }
    return up;
  }

  maybeLevel(){
    let up=false;
    while(this.flock<CONFIG.maxLevel && this.poop>=this.flock*CONFIG.hitsPerLevel){ this.flock++; up=true; }
    return up;
  }

  matches(sym,target){ return sym==="W"||sym==="WM"||sym===target; }

  // Collect every cell that is part of ANY win (for tumble removal).
  winningPositions(wins){
    const set=new Set();
    for(const w of wins) for(const [r,row] of w.positions) set.add(r+","+row);
    return set;
  }

  // Remove ALL winning cells (incl. wilds that took part in the win), drop
  // survivors, refill from the top. Removing winning wilds prevents runaway
  // cascades; sticky wilds are re-stamped each free-spin via reapplySticky().
  tumble(removeSet){
    const added=[];
    for(let r=0;r<CONFIG.numReels;r++){
      const survivors=[];
      for(let row=0;row<CONFIG.numRows;row++){
        const key=r+","+row;
        if(removeSet.has(key)) continue; // cleared (wilds included)
        survivors.push(this.board[r][row]);
      }
      const need=CONFIG.numRows-survivors.length;
      const strip=REEL_STRIPS[r];
      const fresh=[];
      for(let i=0;i<need;i++) fresh.push({name:strip[rnd(strip.length)]});
      const newCol=fresh.concat(survivors);
      for(let row=0;row<need;row++) added.push({reel:r,row,name:newCol[row].name});
      this.board[r]=newCol;
    }
    return added;
  }

  evaluate(){
    const wins=[]; let total=0;
    for(const sym in CONFIG.paytable){
      const pays=CONFIG.paytable[sym];
      let consec=0; const pos=[]; const mults=[];
      for(let r=0;r<CONFIG.numReels;r++){
        let hit=false;
        for(let row=0;row<CONFIG.numRows;row++){
          const c=this.board[r][row];
          if(this.matches(c.name,sym)){ hit=true; pos.push([r,row]); if(c.name==="WM") mults.push(c.mult||1); }
        }
        if(hit) consec++; else break;
      }
      if(consec>=3 && pays[consec]!==undefined){
        const base=pays[consec];
        const mult=mults.length?Math.min(mults.reduce((a,b)=>a+b,0),CONFIG.maxLineMult):1;
        const w=base*mult; total+=w;
        wins.push({symbol:sym,kind:consec,win:+w.toFixed(2),mult,positions:pos});
      }
    }
    return [+total.toFixed(2),wins];
  }

  countScatter(){
    const pos=[];
    for(let r=0;r<CONFIG.numReels;r++)for(let row=0;row<CONFIG.numRows;row++)
      if(this.board[r][row].name==="S")pos.push([r,row]);
    return [pos.length,pos];
  }

  spinOnce(chance,allowLevel){
    this.board=this.drawBoard();
    if(this._sticky&&this.gametype!=="basegame") this.reapplySticky();
    this.ev({type:"reveal",board:this.names(),boardDetail:JSON.parse(JSON.stringify(this.board)),gameType:this.gametype});
    // initial swarm roll on the fresh board
    if(Math.random()<chance){
      const hits=this.flySwarm();
      this.ev({type:"poopSwarm",hits,flockLevel:this.flock,poopHits:this.poop,gameType:this.gametype});
      this.ev({type:"boardUpdate",board:this.names(),boardDetail:JSON.parse(JSON.stringify(this.board))});
    }

    // ----- Tumble / cascade loop -----------------------------------------
    // Wins tumble away; new symbols fall in; the swarm (pigeons) may activate
    // BETWEEN tumbles and stamp wilds on the fresh board. Winning symbols also
    // fill the level progress; crossing a threshold raises the flock level.
    let spinWin=0, cascade=0;
    while(true){
      const [win,wins]=this.evaluate();
      if(win<=0) break;
      cascade++;
      spinWin+=win;
      this.ev({type:"winInfo",totalWin:win,wins,cascade});
      let lvl=1; for(const k in CONFIG.winLevels) if(win>=CONFIG.winLevels[k]) lvl=+k;
      this.ev({type:"setWin",amount:win,winLevel:lvl});

      // progress from the number of winning symbols -> may raise flock level
      if(allowLevel){
        const symCount=this.winningPositions(wins).size;
        this.progress=(this.progress||0)+symCount;
        this.ev({type:"hitProgress",add:symCount,progress:this.progress,
                 need:CONFIG.symbolsPerLevel,flockLevel:this.flock});
        if(this.maybeLevelByProgress()){
          this.ev({type:"flockLevelUp",flockLevel:this.flock,progress:this.progress});
        }
      }

      // remove winning symbols and refill (tumble)
      const removeSet=this.winningPositions(wins);
      this.ev({type:"tumbleRemove",positions:[...removeSet].map(s=>s.split(",").map(Number))});
      const added=this.tumble(removeSet);
      this.ev({type:"tumbleAdd",added,board:this.names(),boardDetail:JSON.parse(JSON.stringify(this.board))});

      // the swarm may activate BETWEEN tumbles (bonus only), stamping wilds on
      // the fresh board so the flock can build mid-cascade.
      if(allowLevel && Math.random()<CONFIG.tumbleSwarmChance){
        const hits=this.flySwarm();
        this.ev({type:"poopSwarm",hits,flockLevel:this.flock,poopHits:this.poop,gameType:this.gametype,betweenTumble:true});
        this.ev({type:"boardUpdate",board:this.names(),boardDetail:JSON.parse(JSON.stringify(this.board))});
      }

      if(cascade>20) break; // safety
    }
    if(spinWin>0) this.ev({type:"spinWinTotal",amount:+spinWin.toFixed(2),cascades:cascade});

    this.totalWin+=spinWin;
    if(this.totalWin>CONFIG.maxWinCap) this.totalWin=CONFIG.maxWinCap;
    return spinWin;
  }

  runFreespin(startLevel,num,sticky){
    this.gametype="freegame"; this.flock=startLevel; this._sticky=sticky;
    this.poop=(startLevel-1)*CONFIG.hitsPerLevel; this.sticky={};
    this.ev({type:"freeSpinsStart",totalSpins:num,startLevel,sticky});
    for(let i=0;i<num;i++){
      this.ev({type:"freeSpinCount",current:i+1,total:num});
      this.spinOnce(CONFIG.bonusSwarmChance,true);
    }
    this.ev({type:"freeSpinsEnd",totalWin:+this.totalWin.toFixed(2)});
  }

  run(mode){
    this.reset(); const m=CONFIG.betModes[mode]; this._sticky=m.sticky;
    if(!m.feature){
      this.gametype="basegame"; this.flock=1;
      this.spinOnce(CONFIG.baseSwarmChance,false);
      const [ns,sp]=this.countScatter();
      if(ns>=CONFIG.minScatter){
        const fs=CONFIG.scatterToFs[Math.min(ns,6)]||8;
        this.ev({type:"scatterTrigger",count:ns,positions:sp,freeSpins:fs});
        this.runFreespin(1,fs,false);
      }
    }else{
      this.gametype="basegame"; this.board=this.drawBoard();
      this.ev({type:"reveal",board:this.names(),boardDetail:JSON.parse(JSON.stringify(this.board)),gameType:"basegame"});
      this.ev({type:"featureBuy",mode,cost:m.cost});
      this.runFreespin(m.startLevel,m.freespins,m.sticky);
    }
    this.ev({type:"setTotalWin",amount:+this.totalWin.toFixed(2)});
    this.ev({type:"finalWin",amount:+this.totalWin.toFixed(2)});
    return {id:1,events:this.events,payoutMultiplier:Math.round(this.totalWin*100)};
  }
}


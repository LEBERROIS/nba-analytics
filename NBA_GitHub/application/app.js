"use strict";
(function(){
const D=window.NBA; if(!D){document.getElementById("view").textContent="Données absentes : lancez ACTUALISER.bat.";return;}
const $=s=>document.querySelector(s);
const esc=s=>String(s==null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const fp=x=>x==null?"–":Math.round(x*100)+"%";
const f2=x=>x==null?"–":x.toFixed(2).replace(".",",");
const SL={PTS:"points",REB:"rebonds",AST:"passes","3PM":"tirs à 3 pts",PR:"pts + reb",PA:"pts + passes",RA:"reb + passes",PRA:"pts + reb + passes"};
const tl=(t,s)=>"+"+(t-0.5).toFixed(1).replace(".",",")+" "+(SL[s]||s);
const f1=x=>x==null?"–":x.toFixed(1).replace(".",",");
const ord=n=>n===1?"1er":n+"e";

/* ---------- réglages (sauvegarde locale facultative) ---------- */
const DEF=D.cfg; let S={marge:DEF.marge,cotemin:DEF.cotemin,minN:DEF.minN,role:DEF.role.slice(),mpg:20};
try{const j=localStorage.getItem("nba_reglages"); if(j) S=Object.assign(S,JSON.parse(j));}catch(e){}
const saveS=()=>{try{localStorage.setItem("nba_reglages",JSON.stringify(S));}catch(e){}};

/* ---------- index des données ---------- */
const TEAMS=D.teams, AB=TEAMS.map(t=>t.a), PLY=D.players, PID={}; PLY.forEach(p=>PID[p.id]=p);
const BYTEAM=AB.map(()=>[]); PLY.forEach(p=>BYTEAM[p.t].push(p)); BYTEAM.forEach(l=>l.sort((a,b)=>b.av[0]-a.av[0]));
const STATS=D.stats, THR=D.thr;
/* seuils PARIABLES : grille proposée par les bookmakers (points et combinés de points par paliers de 5, autres : tous les x,5) */
const gridOK=(s,t)=>(!(["PTS","PR","PA","PRA"].includes(s))||t%5===0)&&t>=({REB:2,AST:2,"3PM":2,RA:3}[s]||1);
const THP=Object.fromEntries(STATS.map(s=>[s,THR[s].filter(t=>gridOK(s,t))]));
const LABD={PTS:"points concédés",REB:"rebonds concédés",AST:"passes concédées","3PM":"tirs à 3 pts concédés",PR:"points + rebonds concédés",PA:"points + passes concédés",RA:"rebonds + passes concédés",PRA:"points + rebonds + passes concédés"};
const sv=(r,s)=>s==="PTS"?r[5]:s==="REB"?r[6]:s==="AST"?r[7]:s==="3PM"?r[8]:s==="PR"?r[5]+r[6]:s==="PA"?r[5]+r[7]:s==="RA"?r[6]+r[7]:r[5]+r[6]+r[7];
const seasonRows=p=>p.g.filter(r=>r[3]===0);
/* absence d'un coéquipier un jour d : aucun match enregistré ce jour-là, alors qu'il a déjà joué (et rejoue) pour la saison concernée */
const dayIdx={}; const dset=id=>dayIdx[id]||(dayIdx[id]=(()=>{const q=PID[id]; const m=new Map(); if(q) q.g.forEach(r=>m.set(r[0],r[3])); return m;})());
function absentOn(id,d,sf){const q=PID[id]; if(!q) return null; const m=dset(id); if(m.has(d)) return false;
  if(sf===0) return true;                                      // saison en cours : le coéquipier est dans l'équipe actuellement, un jour sans match = absent
  let lo=1e9,hi=-1; for(const r of q.g){ if(r[3]===sf){ if(r[0]<lo)lo=r[0]; if(r[0]>hi)hi=r[0]; } }
  return (d>lo&&d<hi)?true:null;}                              // saison précédente : seulement entre son premier et son dernier match (null = impossible à établir)
function absGroup(r,ids){ // "ABS" : tous absents ; "PRES" : tous présents ; sinon ""
  if(!ids.length) return ""; let na=0,np=0;
  for(const id of ids){const a=absentOn(id,r[0],r[3]); if(a===true)na++; else if(a===false)np++; else return "";}
  return na===ids.length?"ABS":np===ids.length?"PRES":"";
}
function rowsFor(p,scope,where,opp,abs,grp){
  let r=scope==="2s"?p.g.slice():seasonRows(p);
  if(abs&&abs.length) r=r.filter(x=>absGroup(x,abs)===(grp||"ABS"));
  if(where==="dom") r=r.filter(x=>x[2]===1); else if(where==="ext") r=r.filter(x=>x[2]===0); else if(where==="adv") r=r.filter(x=>x[1]===opp);
  if(scope==="10") r=r.slice(-10);
  return r;
}
function freq(rows,s,t){let k=0;for(const r of rows) if(sv(r,s)>=t)k++; return {k,n:rows.length,f:rows.length?k/rows.length:null};}
const CAL=[-0.0442,0.8876,0.3938]; // calibration sur ~760 cotes Winamax réelles (3 matchs, 12/12/2026)
const calP=(f,n)=>{n=n||22; const fs=(f*n+1)/(n+2), q=Math.min(.98,Math.max(.02,fs)), x=Math.log(q/(1-q)); return 1/(1+Math.exp(-(CAL[0]*x*x+CAL[1]*x+CAL[2])));};
const calInv=p=>{const y=Math.log(p/(1-p)), d=CAL[1]*CAL[1]-4*CAL[0]*(CAL[2]-y), x=(-CAL[1]+Math.sqrt(Math.max(0,d)))/(2*CAL[0]); return 1/(1+Math.exp(-x));};
const fair=f=>f>0?1/f:null, est=(f,n)=>f>0?Math.max(1.01,1/(calP(f,n)*(1+S.marge))):null;

/* ---------- absences ---------- */
const ABS=D.abs||[];
function roleOf(id){
  const p=PID[id]; if(!p) return "";
  const a=p.av, r=[]; // [min,pts,reb,ast,fga]
  if(a[1]>=S.role[0]) r.push("gros marqueur"); if(a[2]>=S.role[1]) r.push("gros rebondeur"); if(a[3]>=S.role[2]) r.push("gros passeur"); if(a[4]>=S.role[3]) r.push("prend beaucoup de tirs");
  return r.join(", ");
}
const absOfGame=g=>ABS.filter(a=>a.m===AB[g.a]+"@"+AB[g.h]);
const isOut=(g,id)=>absOfGame(g).some(a=>a.id===id&&a.s==="Out");
const stTag=s=>s==="Out"?"out":(s==="Doubtful"||s==="Questionable"||s==="Probable")?"q":"";
const offStatus=id=>{const L=ABS.filter(a=>a.id===id).map(a=>a.s); return L.includes("Out")?"Out":L.includes("Doubtful")?"Doubtful":L.includes("Questionable")?"Questionable":L.includes("Probable")?"Probable":"";};
const STL={Out:"Out",Doubtful:"Très incertain",Questionable:"Incertain",Probable:"Probable"}, STC={Out:"#F4B6B6",Doubtful:"#F8CBAD",Questionable:"#FFE699",Probable:"#C6E0B4"};
const FR={Out:"Absent (Out)",Doubtful:"Peu probable",Questionable:"Incertain",Probable:"Probable",Available:"Disponible"};

/* ---------- équipes : attente de score ---------- */
function expect(g){
  const H=TEAMS[g.h].s, A=TEAMS[g.a].s, L=D.lg;
  if(!H.PTS||!A.PTS) return null;
  const pace=H.PACE[0]+A.PACE[0]-L.PACE[0];
  const eh=H.PTS[0]+A.PTSC[0]-L.PTS[0], ea=A.PTS[0]+H.PTSC[0]-L.PTS[0];
  const sd=Math.sqrt((TEAMS[g.h].sd||10)**2+(TEAMS[g.a].sd||10)**2);
  return {pace,eh,ea,tot:eh+ea,lo:eh+ea-sd,hi:eh+ea+sd};
}
const rankCol=r=>r==null?"transparent":`hsl(${Math.round(120*(1-(r-1)/29))} 62% 58%)`;

/* ---------- meilleur pari d'un joueur ---------- */
function bestBet(p,opp,g){
  const rows=seasonRows(p); const n=rows.length; if(n<S.minN) return null;
  const last=rows.slice(-10); let best=null;
  for(const s of STATS){
    for(const t of THP[s]){
      const a=freq(rows,s,t); if(!a.k||a.f<0.04) break;
      const o=est(a.f); if(o>=S.cotemin){
        const b=freq(last,s,t); const c={p,s,t,k:a.k,n,f:a.f,f10:b.f,o,fo:fair(a.f)};
        if(!best||c.f>best.f+1e-9||(Math.abs(c.f-best.f)<1e-9&&(c.f10>best.f10+1e-9||(Math.abs(c.f10-best.f10)<1e-9&&n>best.n)))) best=c;
        break;
      }
    }
  }
  return best;
}
function notes(c,g,side){
  const out=[]; const opp=side==="h"?g.a:g.h;
  const dc=TEAMS[opp].dc&&TEAMS[opp].dc[c.s];
  if(dc){const r=dc[1]; out.push(`<b>Déf. adverse</b> (${esc(AB[opp])}) : ${ord(r)}/30${r<=8?" (solide)":r>=23?" (perméable)":""} aux ${LABD[c.s]}`);}
  const mine=absOfGame(g).filter(a=>a.id===c.p.id)[0];
  if(mine&&mine.s!=="Out") out.push(`<b>Statut incertain</b> : ${FR[mine.s]||mine.s}`);
  const big=absOfGame(g).filter(a=>a.id!==c.p.id&&a.s!=="Probable"&&a.s!=="Available").map(a=>({a,r:roleOf(a.id)})).filter(x=>x.r);
  if(big.length) out.push("<b>Absent majeur</b> : "+big.map(x=>`${esc(x.a.p)} (${FR[x.a.s]||x.a.s}, ${x.r})`).join(" ; "));
  if(c.n<12) out.push(`<b>Échantillon court</b> : ${c.n} matchs`);
  return out;
}
function betsFor(games,minOdds){
  const L=[];
  for(const g of games) for(const side of["h","a"]){
    const t=side==="h"?g.h:g.a, opp=side==="h"?g.a:g.h;
    for(const p of BYTEAM[t]){ if(isOut(g,p.id)||p.av[0]<S.mpg) continue; const b=bestBet(p,opp,g); if(b){b.g=g;b.side=side;L.push(b);} }
  }
  L.sort((x,y)=>y.f-x.f||y.f10-x.f10||y.n-x.n||y.p.av[0]-x.p.av[0]);
  return L;
}

/* ---------- combinés « safe » autour d'une cote cherchée ---------- */
function wilson(k,n){if(!n)return 0;const z=1.64,p=k/n,d=1+z*z/n;return (p+z*z/(2*n)-z*Math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/d;}
function comboSearch(games,K,T,W0){
  if(K===99){ /* « au mieux » : on essaie 1 à 10 paris, autant de joueurs qu'il faut, et on garde les combinés les plus sûrs */
    let all=[]; for(let k=1;k<=(T>12?14:10);k++) all=all.concat(comboSearch(games,k,T,120));
    all.sort((a,b)=>b.lb-a.lb||b.n-a.n); return all;
  }
  const fl=calInv(Math.pow(1/(T*(1+S.marge)),1/K)), legs=[];
  for(const g of games) for(const side of["h","a"]){
    const t=side==="h"?g.h:g.a;
    for(const p of BYTEAM[t]){
      if(isOut(g,p.id)||p.av[0]<S.mpg) continue;
      const rows=seasonRows(p); if(rows.length<S.minN) continue;
      const mine=[];
      for(const s of STATS){
        let ok=[];
        for(const th of THR[s]){const a=freq(rows,s,th); if(!a.k) break; if(a.f>=Math.max(fl-(K>3?0.24:0.14),0.4)) ok.push({p,g,side,s,t:th,f:a.f,k:a.k,n:rows.length,o:est(a.f)});}
        ok.slice(-2).forEach(x=>{if(x.o>=1.05) mine.push(x);});
      }
      mine.sort((a,b)=>b.f-a.f); mine.slice(0,3).forEach(x=>legs.push(x));
    }
  }
  legs.sort((a,b)=>Math.abs(a.f-fl-0.03)-Math.abs(b.f-fl-0.03)); const pool=legs.slice(0,K>3?140:K===3?45:110);
  pool.forEach(l=>{const m=new Map(); seasonRows(l.p).forEach(r=>m.set(r[0],sv(r,l.s)>=l.t)); l.m=m;});
  const out=[], idx=[];
  const stat=sel=>{
    // joueurs d'une même équipe : fréquence observée ensemble ; équipes différentes : produit (indépendance)
    const grp={}; sel.forEach(x=>(grp[x.p.t]=grp[x.p.t]||[]).push(x));
    let fj=1,lb=1,nmin=1e9,corr=false;
    for(const t in grp){
      const q=grp[t]; let n=0,k=0;
      for(const d of q[0].m.keys()){ if(q.every(x=>x.m.has(d))){n++; if(q.every(x=>x.m.get(d)))k++;} }
      if(n<S.minN||!k) return null;
      fj*=k/n; lb*=wilson(k,n); nmin=Math.min(nmin,n); if(q.length>1) corr=true;
    }
    return {legs:sel,n:nmin,fj,lb,corr,multi:Object.keys(grp).length>1,prod:sel.reduce((a,x)=>a*x.o,1)};
  };
  const test=sel=>{
    if(new Set(sel.map(x=>x.p.id+"|"+x.s)).size<sel.length) return;
    const r=stat(sel); if(!r) return;
    const o=est(r.fj); if(o<T||o>T*1.35) return;
    r.o=o; out.push(r);
  };
  if(K>3){
    /* recherche en faisceau (beam search) : on agrandit les meilleurs combinés un pari à la fois */
    let beam=pool.map((l,i)=>({sel:[l],i,lb:1})), W=W0||200;
    for(let step=2;step<=K;step++){
      const nx=[];
      for(const b of beam){
        const used=new Set(b.sel.map(x=>x.p.id+"|"+x.s));
        for(let j=b.i+1;j<pool.length;j++){
          const l=pool[j]; if(used.has(l.p.id+"|"+l.s)) continue;
          const sel=b.sel.concat([l]); const r=stat(sel); if(!r) continue;
          if(est(r.fj)>T*1.35) continue;      // trop de paris : cote déjà dépassée
          nx.push({sel,i:j,lb:r.lb,fj:r.fj});
        }
      }
      /* on garde les combinés dont la cote avance au bon rythme vers la cote visée, puis les plus solides */
      const tg=Math.log(T*1.12)*step/K; nx.forEach(b=>{b.d=Math.round(Math.abs(Math.log(est(b.fj))-tg)/0.06);});
      nx.sort((a,b)=>a.d-b.d||b.lb-a.lb); beam=nx.slice(0,W); if(!beam.length) break;
    }
    beam.filter(b=>b.sel.length===K).forEach(b=>test(b.sel));
    out.sort((a,b)=>b.lb-a.lb||b.n-a.n); return out;
  }
  if(K===1){ pool.forEach(l=>test([l])); out.sort((a,b)=>b.lb-a.lb||b.n-a.n); return out; }
  for(let i=0;i<pool.length;i++) for(let j=i+1;j<pool.length;j++){
    if(K===2) test([pool[i],pool[j]]); else for(let l=j+1;l<pool.length;l++) test([pool[i],pool[j],pool[l]]);
  }
  out.sort((a,b)=>b.lb-a.lb||b.n-a.n); return out;
}
function comboCard(c,rank){
  const warn=[]; if(c.n<12) warn.push(`<b>Échantillon court</b> : ${c.n} matchs en commun`);
  const teams=c.legs.map(x=>x.p.t); if(new Set(teams).size<teams.length) warn.push("Joueurs de la <b>même équipe</b> : fréquence observée sur les matchs où ils ont tous joué");
  if(c.multi) warn.push("Équipes différentes : fréquence = produit des fréquences de chaque équipe (indépendance supposée)");
  return `<div class="card bet"><div class="rk num">${rank}</div><div>
   ${c.legs.map(x=>`<div><b>${esc(x.p.n)}</b> <span class="muted">${esc(AB[x.p.t])}</span> · <b class="num">${tl(x.t,x.s)}</b> <span class="muted num">(${fp(x.f)} · cote ${f2(x.o)})</span></div>`).join("")}
   <div class="small num" style="margin-top:3px">Ensemble : <b>${fp(c.fj)}</b> · fourchette basse ${fp(c.lb)} · ${c.n} matchs min.</div></div>
   <div class="od num">${f2(c.o)}<small>cote estimée</small><button class="add" data-addc="${c.legs.map(x=>x.p.id+"|"+x.s+"|"+x.t).join(";")}">+ Panier</button></div>
   <div class="nt">${warn.join("<br>")}</div></div>`;
}
function betCard(b,rank){
  const g=b.g, tm=AB[b.side==="h"?g.h:g.a], mt=AB[g.a]+" – "+AB[g.h];
  return `<div class="card bet"><div class="rk num">${rank}</div><div><div class="nm">${esc(b.p.n)} <span class="muted">${esc(tm)}</span></div>
  <div><b class="num">${tl(b.t,b.s)}</b> · <span class="muted">${esc(mt)}</span></div>
  <div class="small num" style="margin-top:3px"><b>${fp(b.f)}</b> saison (${b.k}/${b.n}) · <b>${fp(b.f10)}</b> sur 10</div></div>
  <div class="od num">${f2(b.o)}<small>cote estimée</small><button class="add" data-add="${b.p.id}|${b.s}|${b.t}">+ Panier</button></div>
  <div class="nt">${notes(b,g,b.side).join("<br>")}</div></div>`;
}

/* ---------- vues ---------- */
let CART=[]; try{CART=JSON.parse(localStorage.getItem("nba_panier")||"[]").filter(x=>PID[x.pid]);}catch(e){}
const saveC=()=>{try{localStorage.setItem("nba_panier",JSON.stringify(CART));}catch(e){} const b=$("#cartn"); if(b) b.textContent=CART.length?" ("+CART.length+")":"";};
const V={tab:"soiree",gid:D.games.length?D.games[0].id:null,period:0,calc:null};
const gById=id=>D.games.find(g=>g.id===id);
function dayLabel(when){const [d]=when.split(" ");const [y,m,j]=d.split("-").map(Number);const t=new Date(y,m-1,j).toLocaleDateString("fr-FR",{weekday:"long",day:"numeric",month:"long"});return t.charAt(0).toUpperCase()+t.slice(1);}
const hhmm=w=>w.split(" ")[1];
const disc=`<div class="warn">Les cotes affichées sont des <b>estimations</b> calées sur de vraies cotes Winamax (finale NBA Cup du 11/12), pas les cotes réelles de Winamax ou Betclic ; l'écart typique reste de l'ordre de 25 %. Une fréquence passée n'est pas une probabilité.</div>`;

function viewSoiree(){
  let h=`<h2>Matchs à venir</h2>`;
  if(!D.games.length) return h+`<div class="empty">Aucun match à venir dans les données. Relancez ACTUALISER.bat.</div>`;
  let cur="";
  for(const g of D.games){
    const dl=dayLabel(g.when); if(dl!==cur){cur=dl;h+=`<div class="day">${esc(dl)}</div>`;}
    const H=TEAMS[g.h], A=TEAMS[g.a], e=expect(g), ab=absOfGame(g).filter(a=>a.s==="Out"||a.s==="Doubtful"||a.s==="Questionable");
    h+=`<button class="card game" data-g="${esc(g.id)}"><div class="teams"><span>${esc(AB[g.a])}</span><span class="at">à</span><span>${esc(AB[g.h])}</span><span class="when num">${hhmm(g.when)}</span></div>
    <div class="rec num">${esc(A.n)} ${A.w!=null?`(${A.w}–${A.l})`:""} · ${esc(H.n)} ${H.w!=null?`(${H.w}–${H.l})`:""}</div>
    ${e?`<div class="line num">Rythme ${f1(e.pace)} poss. · total ≈ <b>${Math.round(e.tot)}</b> (${Math.round(e.lo)} à ${Math.round(e.hi)}) · ${e.eh>=e.ea?esc(AB[g.h])+" +"+f1(e.eh-e.ea):esc(AB[g.a])+" +"+f1(e.ea-e.eh)}</div>`:""}
    <div class="line">${ab.length?ab.map(a=>`<span class="pill ${stTag(a.s)}" style="background:${STC[a.s]||""};color:#222">${esc(a.p)} · ${FR[a.s]||a.s}</span>`).join(" "):`<span class="muted small">Aucun absent déclaré dans le rapport</span>`}</div></button>`;
  }
  return h+`<p class="muted small">Estimations tirées des moyennes d'équipe (saison). Total = fourchette ± un écart-type. Touchez un match pour l'analyse.</p>`;
}

function viewTop(){
  const K=V.topK||99;
  let h=`<h2>Mon top « safe »</h2>
  <div class="ctl"><label>Cote recherchée${K>1?" (totale)":" (minimum)"}<input type="number" id="cm" step="0.05" min="1.01" value="${S.cotemin}"></label>
  <label>Type de pari<select id="kind"><option value="99" ${K===99?"selected":""}>Au mieux (le plus sûr : 1 à 10 paris, autant de joueurs que nécessaire)</option>${[1,2,3,4,5,6,7,8,9,10].map(k=>`<option value="${k}" ${K===k?"selected":""}>${k===1?"Simple (1 joueur)":"Combiné de "+k+" paris"}</option>`).join("")}</select></label>
  <label>Matchs minimum<input type="number" id="mn" step="1" min="3" value="${S.minN}"></label>
  <label>Périmètre<select id="scope"><option value="all">Toute la soirée</option>${D.games.map(g=>`<option value="${esc(g.id)}" ${V.topScope===g.id?"selected":""}>${esc(AB[g.a])} – ${esc(AB[g.h])} (${hhmm(g.when)})</option>`).join("")}</select></label></div>`;
  const gs=(V.topScope&&V.topScope!=="all")?D.games.filter(g=>g.id===V.topScope):D.games;
  const N=(V.topScope&&V.topScope!=="all")?10:15;
  h+=disc;
  if(K===1){
    const L=betsFor(gs).slice(0,N);
    h+=L.length?L.map((b,i)=>betCard(b,i+1)).join(""):`<div class="empty">Aucun pari ne respecte ces critères. Baissez la cote cherchée ou le nombre de matchs.</div>`;
    return h+`<p class="muted small">Un seul pari par joueur : le seuil le plus régulier dont la cote estimée atteint ta cote. Les joueurs « Out » et ceux qui jouent moins de ${S.mpg} min en moyenne sont exclus (réglable).</p>`;
  }
  if(gs.length>1) h+=`<div class="warn">Combiné sur <b>plusieurs matchs</b> : on peut mélanger des paris de matchs différents, et plusieurs paris d'un même joueur (ex. points + rebonds). Les paris de matchs ou d'équipes différents sont supposés indépendants.</div>`;
  const C=comboSearch(gs,K,S.cotemin).slice(0,10);
  h+=C.length?C.map((c,i)=>comboCard(c,i+1)).join(""):`<div class="empty">Aucun combiné ${K===99?"":"de "+K+" paris "}n'atteint cette cote avec assez de matchs en commun (${S.minN} minimum). Essaie une cote plus basse, un périmètre plus large ou moins de matchs minimum.</div>`;
  return h+`<p class="muted small">Classement par fréquence basse (intervalle de confiance). Pour des joueurs de la même équipe, c'est la réussite simultanée observée sur les matchs de la saison où tous ont joué ; pour des équipes différentes, le produit des fréquences, pour ne pas favoriser les petits échantillons. Cote estimée = calibrée sur des cotes Winamax réelles à partir de la fréquence observée, comprise entre ta cote et ×1,35. Un combiné reste bien plus risqué que chaque pari seul.</p>`;
}

/* ---- outils d'analyse de match ---- */
const erf=x=>{const t=1/(1+0.3275911*Math.abs(x)),y=1-(((((1.061405429*t-1.453152027)*t)+1.421413741)*t-0.284496736)*t+0.254829592)*t*Math.exp(-x*x);return x>=0?y:-y;};
const Phi=z=>0.5*(1+erf(z/Math.SQRT2));
function cmp4(code,lab,g){
  const H=TEAMS[g.h].s[code], A=TEAMS[g.a].s[code]; if(!H||!A) return "";
  const fmt=x=>code==="NET"?(x>0?"+":"")+f1(x):f1(x);
  const cell=(v,r)=>`<td class="v num">${fmt(v)}<br><span class="rk-chip num" style="background:${rankCol(r)}">${ord(r)}</span></td>`;
  return `<tr>${cell(A[2],A[3])}${cell(A[0],A[1])}<td class="l">${esc(lab)}</td>${cell(H[0],H[1])}${cell(H[2],H[3])}</tr>`;
}
function blowout(g,e){
  const sd=Math.max(8,Math.sqrt(((TEAMS[g.h].sd||12)**2+(TEAMS[g.a].sd||12)**2)/2)), mu=e.eh-e.ea;
  const ph=k=>1-Phi((k-0.5-mu)/sd), pa=k=>Phi((-k+0.5-mu)/sd);
  return {sd,mu,h15:ph(15),a15:pa(15),h20:ph(20),a20:pa(20)};
}
const bo=p=>{const c=p>=.7?'background:#C00000;color:#fff':p>=.6?'background:#F4B183;color:#7F2704':p>=.4?'background:#FFF2CC;color:#222':''; return `<b style="padding:1px 7px;border-radius:7px;${c}">${p>=.6?'⚠ ':''}${fp(p)}</b>`;};
function lecture(g,e){
  const H=TEAMS[g.h],A=TEAMS[g.a], L=[];
  if(e){
    const d=e.eh-e.ea, big=Math.abs(d), fav=d>=0?AB[g.h]:AB[g.a];
    L.push(`<b>Points attendus</b> : ${esc(AB[g.h])} ${Math.round(e.eh)} – ${Math.round(e.ea)} ${esc(AB[g.a])} · total ≈ ${Math.round(e.tot)} (de ${Math.round(e.lo)} à ${Math.round(e.hi)})`);
    L.push(`<b>Rapport de force</b> : ${big<3?"match équilibré":esc(fav)+(big<6?" léger avantage":big<10?" avantage":" net avantage")+" ("+f1(big)+" pts)"}${A.s.NET&&H.s.NET?` · net rating, rang : ${esc(AB[g.a])} ${ord(A.s.NET[1])} / ${esc(AB[g.h])} ${ord(H.s.NET[1])}`:""}`);
    L.push(`<b>Rythme</b> : ${f1(e.pace)} possessions probables (ligue ${f1(D.lg.PACE[0])}) → ${e.pace>D.lg.PACE[0]+2?"plutôt rapide":e.pace<D.lg.PACE[0]-2?"plutôt lent":"dans la moyenne"}`);
    const b=blowout(g,e);
    L.push(`<b>Risque de « blow out »</b> (écart final) : ≥ 15 pts → ${esc(AB[g.h])} ${bo(b.h15)} · ${esc(AB[g.a])} ${bo(b.a15)} ; ≥ 20 pts → ${esc(AB[g.h])} ${bo(b.h20)} · ${esc(AB[g.a])} ${bo(b.a20)}<div class="small muted">Estimation : loi normale sur l'écart de points attendu (écart-type ${f1(b.sd)}), sans avantage du terrain ni absences ; sous-estime souvent les très gros écarts. ⚠ orange = 60 % et plus, rouge = 70 % et plus.</div>`);
  }
  const ab=absOfGame(g).filter(a=>a.s!=="Available");
  L.push(`<b>Absences</b> : ${ab.length?ab.map(a=>`<span class="pill ${stTag(a.s)}" style="background:${STC[a.s]||""};color:#222">${esc(a.p)} (${esc(a.team)}) · ${FR[a.s]||a.s}</span>`).join(" "):"aucun joueur listé dans le rapport officiel (match non couvert ou pas encore déclaré)."}`);
  const fw=(T)=>{const f=[],w=[]; for(const r of D.rg){const v=T.s[r[0]]; if(!v) continue; if(v[1]<=5)f.push(r[1]+" ("+ord(v[1])+")"); else if(v[1]>=26)w.push(r[1]+" ("+ord(v[1])+")");} return {f,w};};
  const fa=fw(A), fh=fw(H);
  L.push(`<b>Points forts</b> (top 5) : ${esc(AB[g.a])} ${fa.f.length?esc(fa.f.join(", ")):"aucun"} | ${esc(AB[g.h])} ${fh.f.length?esc(fh.f.join(", ")):"aucun"}<br><b>Points faibles</b> (26e et +) : ${esc(AB[g.a])} ${fa.w.length?esc(fa.w.join(", ")):"aucun"} | ${esc(AB[g.h])} ${fh.w.length?esc(fh.w.join(", ")):"aucun"}`);
  return `<div class="card"><b>Lecture automatique du match</b>${L.map(x=>`<div class="lec">${x}</div>`).join("")}</div>`;
}
const mean=(R,s)=>R.length?R.reduce((t,r)=>t+sv(r,s),0)/R.length:null;
function top8(t,g,s,th){
  return BYTEAM[t].filter(p=>!isOut(g,p.id)).slice(0,8).map(p=>{const r=seasonRows(p), l=r.slice(-10); return {p,ms:mean(r,s),m10:mean(l,s),fs:freq(r,s,th),f10:freq(l,s,th)};});
}
function mirror(g){
  const s=V.ms||"PTS", T=THR[s]; let th=V.mt; if(th==null||!T.includes(th)) th=T[Math.min(T.length-1,Math.floor(T.length/3))];
  const A=top8(g.a,g,s,th), H=top8(g.h,g,s,th), n=Math.max(A.length,H.length);
  const cell=x=>x?`<td class="pl"><b>${esc(x.p.n)}</b><span class="small num"><br>Moy. ${f1(x.ms)} saison · ${f1(x.m10)} sur 10<br>${tl(th,s)} : <b>${fp(x.fs.f)}</b> saison · <b>${fp(x.f10.f)}</b> sur 10</span></td>`:`<td class="pl"></td>`;
  let rows=""; for(let i=0;i<n;i++) rows+=`<tr>${cell(A[i])}<td class="l num">${i+1}</td>${cell(H[i])}</tr>`;
  return `<div class="card"><b>Top 8 des deux équipes (par minutes jouées)</b> <span class="muted small">rang 1 face à rang 1, joueurs « Out » exclus</span>
  <div class="chips" style="margin-top:8px">${STATS.map(x=>`<button aria-pressed="${x===s}" data-ms="${x}">${x}</button>`).join("")}</div>
  <div class="ctl" style="margin-top:8px"><label>Seuil (≥)<select id="mt">${T.map(t=>`<option value="${t}" ${t===th?"selected":""}>${t}</option>`).join("")}</select></label></div>
  <table class="cmp"><thead><tr><td class="pl"><b>${esc(AB[g.a])}</b></td><td class="l"></td><td class="pl"><b>${esc(AB[g.h])}</b></td></tr></thead><tbody>${rows}</tbody></table></div>`;
}
const LEG=`<details class="card"><summary><b>Légende des abréviations</b></summary><div class="small" style="margin-top:8px;line-height:1.6">
<b>PTS</b> points · <b>REB</b> rebonds · <b>AST</b> passes décisives · <b>3PM</b> tirs à 3 points réussis · <b>PR</b> points + rebonds · <b>PA</b> points + passes · <b>RA</b> rebonds + passes · <b>PRA</b> points + rebonds + passes<br>
<b>DOM</b> à domicile · <b>EXT</b> à l'extérieur · <b>P1 / P2</b> période 1 / période 2 · <b>k/n</b> réussites / matchs · <b>10 d.</b> 10 derniers matchs · <b>moy.</b> moyenne<br>
<b>ORtg / DRtg / Net rating</b> efficacité offensive / défensive / différence (estimées, pour 100 possessions) · <b>rang</b> 1er = meilleur de la ligue (30e = pire)<br>
<b>Out</b> absent · <b>Très incertain</b> (Doubtful) · <b>Incertain</b> (Questionable) · <b>Probable</b><br>
<b>Blow out</b> écart final très large (15 ou 20 points et plus) · <b>Cote estimée</b> calée sur de vraies cotes Winamax, jamais la cote d'un bookmaker.</div></details>`;
function viewMatch(){
  if(!D.games.length) return `<h2>Match</h2><div class="empty">Aucun match à venir dans les données.</div>`;
  const g=gById(V.gid)||D.games[0]; V.gid=g.id;
  const H=TEAMS[g.h],A=TEAMS[g.a],e=expect(g);
  let h=`<h2>Analyse du match</h2><div class="ctl"><label>Match<select id="gsel">${D.games.map(x=>`<option value="${esc(x.id)}" ${x.id===g.id?"selected":""}>${esc(dayLabel(x.when))} · ${hhmm(x.when)} · ${esc(AB[x.a])} – ${esc(AB[x.h])}</option>`).join("")}</select></label></div>`;
  h+=`<div class="card"><div class="hdr2"><span>${esc(A.n)}</span><span class="muted small num">${A.w!=null?A.w+"–"+A.l:""}</span></div><div class="hdr2"><span>${esc(H.n)}</span><span class="muted small num">${H.w!=null?H.w+"–"+H.l:""}</span></div></div>`;
  h+=lecture(g,e);
  h+=`<div class="two"><div>${mirror(g)}`;
  h+=`<div class="card"><b>Confrontation des équipes</b> <span class="muted small">(valeur et rang : 10 derniers matchs puis saison)</span><table class="cmp" style="margin-top:6px"><thead><tr><td class="v small">10 d.</td><td class="v small">Saison</td><td class="l"><b>${esc(AB[g.a])} | ${esc(AB[g.h])}</b></td><td class="v small">Saison</td><td class="v small">10 d.</td></tr></thead><tbody>${D.rg.map(r=>cmp4(r[0],r[1],g)).join("")}</tbody></table>
  <div class="small muted">Rang 1 = meilleur de la ligue (pour les stats concédées ou les pertes : celle qui en concède le moins). Vert = proche du 1er, rouge = proche du 30e.</div></div></div>`;
  const L=betsFor([g]).slice(0,10);
  h+=`<div><h3>Top 10 des paris du match</h3>${disc}${L.length?L.map((b,i)=>betCard(b,i+1)).join(""):`<div class="empty">Aucun pari avec ces critères.</div>`}</div></div>`;
  return h+LEG;
}

/* ---------- onglet Tendances (nuit / paris) ---------- */
const PER=[[5,"5 derniers matchs"],[10,"10 derniers matchs"],[20,"20 derniers matchs"],[0,"Saison complète"]];
function nightGames(){ if(!D.games.length) return []; const d=D.games[0].when.split(" ")[0]; return D.games.filter(g=>g.when.split(" ")[0]===d); }
function tendCalc(){
  const T=V.td||(V.td={mode:"N",s:"PTS",th:null,p1:10,p2:0,minN:5,fmin:0.7,e1:-1,e2:-1,more:false});
  const th=(T.th!=null&&THP[T.s].includes(T.th))?T.th:THP[T.s][Math.min(THP[T.s].length-1,Math.floor(THP[T.s].length/3))];
  const night=nightGames(), nt=new Map(); night.forEach(g=>{nt.set(g.h,{g,home:true,o:g.a}); nt.set(g.a,{g,home:false,o:g.h});});
  const filt=[T.e1,T.e2].filter(x=>x>=0), out=[];
  for(const p of PLY){
    if(T.mode==="N"&&!nt.has(p.t)) continue; if(filt.length&&!filt.includes(p.t)) continue;
    const rows=seasonRows(p), n=rows.length; if(n<Math.max(3,T.minN)||p.av[0]<S.mpg) continue;
    const r1=T.p1?rows.slice(-T.p1):rows, r2=T.p2?rows.slice(-T.p2):rows, a=freq(r1,T.s,th), b=freq(r2,T.s,th);
    if(!(a.f>=T.fmin-1e-6&&b.f>=T.fmin-1e-6)) continue;
    const bl=(a.f+b.f)/2, nb=Math.round((a.n+b.n)/2), o={p,a,b,bl,nb,cote:est(bl,nb)};
    if(T.mode==="N"){const x=nt.get(p.t); o.home=x.home; o.opp=x.o; const w=freq(rowsFor(p,"s",x.home?"dom":"ext"),T.s,th); o.w=w;} 
    else {o.d=freq(rowsFor(p,"s","dom"),T.s,th); o.e=freq(rowsFor(p,"s","ext"),T.s,th);}
    out.push(o);
  }
  out.sort((x,y)=>y.bl-x.bl||y.a.k-x.a.k||y.p.av[0]-x.p.av[0]);
  return {T,th,out,night};
}
function viewTend(){
  const {T,th,out,night}=tendCalc();
  const teamsList=T.mode==="N"?[...new Set(night.flatMap(g=>[g.h,g.a]))].sort((x,y)=>TEAMS[x].n.localeCompare(TEAMS[y].n,"fr")):TEAMS.map((_,i)=>i).sort((x,y)=>TEAMS[x].n.localeCompare(TEAMS[y].n,"fr"));
  const optT=v=>`<option value="-1">Toutes</option>`+teamsList.map(i=>`<option value="${i}" ${i===v?"selected":""}>${esc(TEAMS[i].n)}</option>`).join("");
  const optP=v=>PER.map(x=>`<option value="${x[0]}" ${x[0]===v?"selected":""}>${x[1]}</option>`).join("");
  let h=`<h2>Tendances ${T.mode==="N"?"de la nuit":"paris"}</h2>
  <div class="seg" role="group" aria-label="Mode"><button aria-pressed="${T.mode==="N"}" data-tdm="N">Nuit</button><button aria-pressed="${T.mode==="P"}" data-tdm="P">Paris (30 équipes)</button></div>
  <div class="chips" style="margin-top:10px">${STATS.map(s=>`<button aria-pressed="${s===T.s}" data-tds="${s}">${s}</button>`).join("")}</div>
  <div class="ctl" style="margin-top:10px"><label>Seuil (≥)<select id="td_th">${THP[T.s].map(t=>`<option value="${t}" ${t===th?"selected":""}>${tl(t,T.s)}</option>`).join("")}</select></label>
  <label>Fréquence minimum (2 périodes)<select id="td_f">${[0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1].map(x=>`<option value="${x}" ${Math.abs(x-T.fmin)<1e-6?"selected":""}>${Math.round(x*100)} %</option>`).join("")}</select></label>
  <label>Période 1<select id="td_p1">${optP(T.p1)}</select></label><label>Période 2<select id="td_p2">${optP(T.p2)}</select></label>
  <label>Équipe 1<select id="td_e1">${optT(T.e1)}</select></label><label>Équipe 2<select id="td_e2">${optT(T.e2)}</select></label>
  <label>Matchs minimum<input type="number" id="td_n" min="3" step="1" value="${T.minN}"></label></div>
  <div class="warn">Un joueur n'apparaît que si sa fréquence atteint le minimum sur les <b>deux</b> périodes. Classement et cote sur la moyenne des deux périodes. ${T.mode==="N"?(night.length?`Équipes des ${night.length} match${night.length>1?"s":""} du ${esc(dayLabel(night[0].when).toLowerCase())}.`:"Aucun match à venir."):"Toutes les équipes."} Seuls les joueurs à ${S.mpg} min de moyenne ou plus sont listés (réglable), pour ne pas proposer de paris absents des sites. Fréquences historiques, pas des probabilités ; aucune absence prise en compte.</div>`;
  if(!out.length) return h+`<div class="empty">Aucun joueur ne remplit ces critères. Baisse la fréquence minimum ou change le seuil.</div>`+LEG;
  const nTop=T.more?100:40, L=out.slice(0,nTop);
  const trend=(a,b)=>a.f-b.f>=0.1?"↑ en hausse":a.f-b.f<=-0.1?"↓ en baisse":"→ stable";
  h+=`<div class="card" style="padding:6px"><table class="cmp tend"><thead><tr><td class="l">#</td><td class="pl l">Joueur</td><td class="v small">P1</td><td class="v small">P2</td><td class="v small">${T.mode==="N"?"Lieu du soir":"DOM | EXT"}</td><td class="v small">Cote</td></tr></thead><tbody>`+
   L.map((o,i)=>`<tr><td class="l num">${i+1}</td><td class="pl"><b>${esc(o.p.n)}</b> <span class="muted small">${esc(AB[o.p.t])}${T.mode==="N"?" · vs "+esc(AB[o.opp]):""}</span><br><span class="small muted">${trend(o.a,o.b)}</span></td>
   <td class="v num">${fp(o.a.f)}<br><span class="small muted">${o.a.k}/${o.a.n}</span></td><td class="v num">${fp(o.b.f)}<br><span class="small muted">${o.b.k}/${o.b.n}</span></td>
   <td class="v num small">${T.mode==="N"?`<b>${o.home?"DOM":"EXT"}</b><br>${o.w.n?fp(o.w.f)+" ("+o.w.k+"/"+o.w.n+")":"–"}`:`${o.d.n?fp(o.d.f):"–"} | ${o.e.n?fp(o.e.f):"–"}`}</td>
   <td class="v num"><b>${f2(o.cote)}</b></td></tr>`).join("")+`</tbody></table></div>`;
  if(out.length>40&&!T.more) h+=`<button class="gear more" data-tdmore="1">+ Afficher les ${Math.min(60,out.length-40)} suivants</button>`; else if(T.more&&out.length>40) h+=`<button class="gear more" data-tdmore="0">− Replier (top 40)</button>`;
  h+=`<p class="muted small">${out.length} joueur${out.length>1?"s":""} retenu${out.length>1?"s":""}. Cote estimée = calage sur de vraies cotes Winamax appliqué à la moyenne des deux fréquences (écart typique ≈ 25 %, bien plus sur les seuils rares ; ce n'est pas la cote d'un bookmaker).</p>`+LEG;
  return h;
}

function legInfo(l){
  const p=PID[l.pid], rows=seasonRows(p), a=freq(rows,l.s,l.t), nx=nextOpp(p), eo=est(a.f), real=l.o>1;
  return {l,p,a,o:real?l.o:eo,eo,real,fo:fair(a.f),g:nx?nx.g.id:null,m:nx?AB[nx.g.a]+" – "+AB[nx.g.h]:"pas de match prévu"};
}
let BK={}; try{BK=JSON.parse(localStorage.getItem("nba_bk")||"{}");}catch(e){}
let MISE=10; try{MISE=+localStorage.getItem("nba_mise")||10;}catch(e){}
const num=v=>{const x=parseFloat(String(v).replace(",",".")); return x>0?x:null;};
function legPlayers(x){
  const g=x.g?gById(x.g):null, teams=g?[g.h,g.a]:[x.p.t];
  return teams.map(t=>`<optgroup label="${esc(AB[t])}">${BYTEAM[t].map(q=>`<option value="${q.id}" ${q.id===x.p.id?"selected":""}>${esc(q.n)}${g&&isOut(g,q.id)?" (Out)":""}</option>`).join("")}</optgroup>`).join("");
}
function legCard(x,i){
  const T=THP[x.l.s].includes(x.l.t)?THP[x.l.s]:THP[x.l.s].concat([x.l.t]).sort((u,v)=>u-v);
  return `<div class="card bet"><div class="rk num">${i+1}</div><div>
   <label class="small muted" style="display:block">Joueur<select data-lp="${i}">${legPlayers(x)}</select></label>
   <div class="ctl" style="margin-top:6px"><label class="small muted">Statistique<select data-ls="${i}">${STATS.map(s=>`<option value="${s}" ${s===x.l.s?"selected":""}>${esc(SL[s]||s)}</option>`).join("")}</select></label>
   <label class="small muted">Seuil<select data-lt="${i}">${T.map(t=>`<option value="${t}" ${t===x.l.t?"selected":""}>${tl(t,x.l.s)}</option>`).join("")}</select></label></div>
   <div class="small muted" style="margin-top:4px">${esc(x.m)}</div>
   <div class="small num" style="margin-top:3px"><b>${fp(x.a.f)}</b> saison (${x.a.k}/${x.a.n}) · cote estimée ${f2(x.eo)}</div>
   <label class="small muted" style="display:block;margin-top:6px">Cote du bookmaker (optionnel)<input class="lo" data-lo="${i}" inputmode="decimal" placeholder="ex. ${f2(x.eo)}" value="${x.real?String(x.l.o).replace(".",","):""}"></label></div>
   <div class="od num">${f2(x.o)}<small>${x.real?"cote saisie":"cote estimée"}</small><button class="add" data-rm="${i}">Retirer</button></div></div>`;
}
function comboBlock(I,key,title){
  const maps=I.map(x=>{const m=new Map(); seasonRows(x.p).forEach(r=>m.set(r[0],sv(r,x.l.s)>=x.l.t)); return m;});
  let n=0,k=0; for(const d of maps[0].keys()){ if(maps.every(m=>m.has(d))){n++; if(maps.every(m=>m.get(d)))k++;} }
  const indep=I.reduce((a,x)=>a*x.a.f,1), prodO=I.reduce((a,x)=>a*x.o,1), anyReal=I.some(x=>x.real), allReal=I.every(x=>x.real);
  const fj=n?k/n:null, oj=fj?est(fj,n):null;
  const samePlayer=new Set(I.map(x=>x.p.id)).size<I.length, games=new Set(I.map(x=>x.g)), sameTeam=new Set(I.map(x=>x.p.t)).size<I.length;
  const bk=num(BK[key]), ref=bk||prodO, gain=ref*MISE;
  let verdict="";
  if(bk&&fj&&n>=S.minN){const fo=1/fj; verdict=`<div class="small" style="margin-top:6px">Cote du combiné saisie <b class="num">${f2(bk)}</b> contre cote équitable <b class="num">${f2(fo)}</b> d'après la fréquence observée (${k}/${n}) : ${bk>=fo*1.15?"la cote saisie est <b>supérieure</b> à ce que l'historique suggère":bk<=fo*0.85?"la cote saisie est <b>inférieure</b> à ce que l'historique suggère":"proche de ce que l'historique suggère"}. Fréquence historique, pas une probabilité.</div>`;}
  return `<div class="card"><b>${esc(title)}</b>
  <div class="big"><div><b class="num">${f2(prodO)}</b><span>${allReal?"produit des cotes saisies":anyReal?"produit (cotes saisies et estimées)":"produit des cotes estimées"}</span></div><div><b class="num">${oj?f2(oj):"–"}</b><span>estimée d'après les matchs observés (${k}/${n})</span></div><div><b class="num">${fp(indep)}</b><span>fréquence si indépendants</span></div><div><b class="num">${fj==null?"–":fp(fj)}</b><span>fréquence observée ensemble</span></div></div>
  <label class="small muted" style="display:block;margin-top:8px">Cote du combiné affichée par le bookmaker (« Mon match », optionnel)<input class="lo" data-bk="${esc(key)}" inputmode="decimal" placeholder="ex. ${f2(prodO)}" value="${bk?String(bk).replace(".",","):""}"></label>
  <div class="small" style="margin-top:8px">Gain potentiel pour <b class="num">${f2(MISE)}</b> € misés : <b class="num">${f2(gain)} €</b> (cote ${f2(ref)} ${bk?"saisie":"produit"}).</div>${verdict}
  ${n<S.minN?`<div class="warn"><b>Échantillon trop court</b> (${n} match${n>1?"s":""} en commun, minimum ${S.minN}) : la cote observée n'est pas fiable.</div>`:""}
  ${samePlayer?`<div class="warn">Plusieurs sélections portent sur le <b>même joueur</b> : elles sont très liées, le produit des cotes sous-estime la fréquence réelle. Fiez-vous à la cote observée.</div>`:""}
  ${sameTeam&&!samePlayer?`<div class="warn">Des joueurs de la <b>même équipe</b> sont liés (rythme, score du match) : un bookmaker calcule ces « Mon match » avec ses propres corrélations, le produit est approximatif.</div>`:""}
  ${games.size>1?`<div class="warn">Les sélections ne viennent pas toutes du <b>même match</b> : le produit des cotes est plus pertinent que la fréquence observée.</div>`:""}
  </div>`;
}
function viewCart(){
  let h=`<h2>Panier (pari combiné)</h2>`;
  const nL=CART.length, gsel=V.cartGame&&gById(V.cartGame)?V.cartGame:(D.games[0]&&D.games[0].id);
  h+=`<div class="card"><b>Combiné A — je compose mon combiné</b> <span class="muted small">jusqu'à 10 paris, au choix (même match ou non)</span>
   <div class="ctl" style="margin-top:6px"><label>Match pour la nouvelle ligne<select id="cgame">${D.games.map(g=>`<option value="${esc(g.id)}" ${g.id===gsel?"selected":""}>${esc(AB[g.a])} – ${esc(AB[g.h])} (${hhmm(g.when)})</option>`).join("")}</select></label>
   <button class="add" data-newleg="1" ${nL>=10?"disabled":""}>+ Ajouter une ligne (${nL}/10)</button></div>
   <div class="small muted">Chaque ligne se modifie : joueur (des deux équipes du match), statistique, seuil. Les cotes saisies sont effacées quand tu changes le pari.</div></div>`;
  if(!CART.length) return h+`<div class="empty">Aucune ligne. Touche « + Ajouter une ligne », ou « + Panier » sur un pari (onglets Top safe, Match ou Calculateur).</div>`;
  const I=CART.map(legInfo);
  const order=[]; I.forEach((x,i)=>{const g=x.g||"none"; let o=order.find(q=>q.g===g); if(!o){o={g,idx:[]};order.push(o);} o.idx.push(i);});
  h+=`<div class="ctl"><label>Mise (€)<input class="lo" id="mise" inputmode="decimal" value="${String(MISE).replace(".",",")}"></label></div>`;
  order.forEach(o=>{
    const gm=o.g==="none"?null:gById(o.g); const title=gm?"Mon match : "+AB[gm.a]+" – "+AB[gm.h]+" · "+dayLabel(gm.when)+" "+hhmm(gm.when):"Sélections sans match prévu";
    h+=`<h3 style="margin:14px 0 6px">${esc(title)}</h3>`+o.idx.map(i=>legCard(I[i],i)).join("")+comboBlock(o.idx.map(i=>I[i]),o.g,"Combiné de ce match ("+o.idx.length+" sélection"+(o.idx.length>1?"s":"")+")");
  });
  if(order.length>1){const tot=I.reduce((a,x)=>a*x.o,1); h+=`<div class="card"><b>Toutes sélections (matchs différents)</b><div class="big"><div><b class="num">${f2(tot)}</b><span>produit des cotes</span></div><div><b class="num">${f2(tot*MISE)} €</b><span>gain potentiel pour ${f2(MISE)} €</span></div></div></div>`;}
  h+=`<div class="ctl"><button class="gear" style="color:var(--ink);border-color:var(--line);min-height:44px" data-clear="1">Vider le panier</button></div>${disc}`;
  return h;
}
function calcState(){
  if(!V.calc){const g=D.games[0]; const t=g?g.h:0; const p=BYTEAM[t][0]||PLY[0]; V.calc={t:p.t,pid:p.id,s:"PTS",th:null,scope:"s",where:"tous",ab:[0,0,0]};}
  const c=V.calc; if(!PID[c.pid]||PID[c.pid].t!==c.t){c.pid=(BYTEAM[c.t][0]||PLY[0]).id;}
  c.ab=(c.ab||[0,0,0]).map(id=>(id&&id!==c.pid&&PID[id]&&PID[id].t===c.t)?id:0);
  if(c.th==null||!THR[c.s].includes(c.th)) c.th=THR[c.s][Math.min(THR[c.s].length-1,Math.floor(THR[c.s].length/3))];
  return c;
}
function nextOpp(p){for(const g of D.games){if(g.h===p.t) return {g,o:g.a,home:true}; if(g.a===p.t) return {g,o:g.h,home:false};} return null;}
const dd=d=>{const t=new Date(D.epoch+"T12:00:00Z"); t.setUTCDate(t.getUTCDate()+d); return String(t.getUTCDate()).padStart(2,"0")+"/"+String(t.getUTCMonth()+1).padStart(2,"0");};
function chartSvg(rows,st,th){
  const R=rows.slice(-20); if(!R.length) return "";
  const W=340,H=215,L=26,B=58,T0=18,n=R.length, bw=(W-L-6)/n, vals=R.map(r=>sv(r,st));
  const mx=Math.max(th,...vals,1)*1.12, y=v=>T0+(H-T0-B)*(1-v/mx), ticks=[0,.25,.5,.75,1].map(k=>Math.round(mx*k/1.12));
  let g=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Statistique match par match" style="width:100%;height:auto;display:block">`;
  [...new Set(ticks)].forEach(t=>{g+=`<line x1="${L}" x2="${W-4}" y1="${y(t)}" y2="${y(t)}" stroke="currentColor" opacity=".12"/><text x="${L-4}" y="${y(t)+3}" font-size="8" text-anchor="end" fill="currentColor" opacity=".6">${t}</text>`;});
  R.forEach((r,i)=>{const v=vals[i],ok=v>=th,x=L+i*bw+bw*.12,w=bw*.76,yy=y(v);
    g+=`<rect x="${x.toFixed(1)}" y="${yy.toFixed(1)}" width="${w.toFixed(1)}" height="${Math.max(0,y(0)-yy).toFixed(1)}" rx="1.5" fill="${ok?"#2E9E5B":"#D64545"}"/>`;
    if(v>0) g+=`<text x="${(x+w/2).toFixed(1)}" y="${(yy-2).toFixed(1)}" font-size="${n>14?7:8}" text-anchor="middle" fill="currentColor">${v}</text>`;
    g+=`<text transform="translate(${(x+w/2+2).toFixed(1)} ${H-B+8}) rotate(60)" font-size="7.5" fill="currentColor" opacity=".7">${dd(r[0])} ${esc(AB[r[1]]||"")}${r[2]?"":" @"}</text>`;});
  g+=`<line x1="${L}" x2="${W-4}" y1="${y(th)}" y2="${y(th)}" stroke="#1B3A6B" stroke-width="1.6" stroke-dasharray="5 3"/></svg>`;
  return `<div class="card"><b>Match par match</b> <span class="muted small">(${n} derniers matchs de l'échantillon, du plus ancien au plus récent)</span>${g}
  <div class="small"><span style="color:#2E9E5B">■</span> seuil atteint &nbsp; <span style="color:#D64545">■</span> non atteint &nbsp; <span style="color:#1B3A6B">┅</span> seuil (${tl(th,st)}) &nbsp; <span class="muted">@ = match à l'extérieur</span></div></div>`;
}
function viewCalc(){
  const c=calcState(), p=PID[c.pid], nx=nextOpp(p);
  const ids=c.ab.filter(Boolean), rows=rowsFor(p,c.scope,c.where,nx?nx.o:-1,ids), a=freq(rows,c.s,c.th);
  const s10=freq(rowsFor(p,"10",c.where,nx?nx.o:-1,ids),c.s,c.th);
  const T=THR[c.s], idx=T.indexOf(c.th), lo=Math.max(0,Math.min(idx-6,T.length-13)), hi=Math.min(T.length,lo+13);
  let h=`<h2>Calculateur de seuil</h2><div class="ctl"><label>Équipe<select id="ct">${TEAMS.map((t,i)=>`<option value="${i}" ${i===c.t?"selected":""}>${esc(t.n)}</option>`).join("")}</select></label>
  <label>Joueur<select id="cp">${BYTEAM[c.t].map(x=>`<option value="${x.id}" ${x.id===c.pid?"selected":""}>${esc(x.n)}</option>`).join("")}</select></label></div>`;
  h+=`  <div class="card"><b>Coéquipiers absents</b> <span class="muted small">(1 à 3 : stats et graphique ne gardent que les matchs où ils étaient absents)</span>
   ${[0,1,2].map(i=>{const id=c.ab[i], st=id?offStatus(id):"";return `<div class="ctl" style="margin-top:6px"><label>Absent ${i+1}<select data-ab="${i}"><option value="0">Aucun</option>${BYTEAM[c.t].filter(x=>x.id!==c.pid).map(x=>`<option value="${x.id}" ${x.id===id?"selected":""}>${esc(x.n)}</option>`).join("")}</select></label>${st?`<span class="pill" style="background:${STC[st]};color:#222;border-color:transparent;align-self:end">${STL[st]}</span>`:""}</div>`;}).join("")}
   <div class="small muted" style="margin-top:6px">Pastille = statut officiel (rapport NBA + ESPN) : <span class="pill" style="background:#F4B6B6;color:#222">Out</span> <span class="pill" style="background:#F8CBAD;color:#222">Très incertain</span> <span class="pill" style="background:#FFE699;color:#222">Incertain</span> <span class="pill" style="background:#C6E0B4;color:#222">Probable</span> · pas de pastille = pas dans le rapport.</div></div>
`;
  h+=`<div class="chips" role="group" aria-label="Statistique">${STATS.map(s=>`<button aria-pressed="${s===c.s}" data-s="${s}">${s}</button>`).join("")}</div>
  <div class="ctl" style="margin-top:12px"><div class="stepper"><button id="dn" aria-label="Seuil précédent">−</button><output class="num" id="th">${c.th}+</output><button id="up" aria-label="Seuil suivant">+</button></div>
  <div class="seg" role="group" aria-label="Échantillon"><button aria-pressed="${c.scope==="s"}" data-sc="s">Saison</button><button aria-pressed="${c.scope==="10"}" data-sc="10">10 derniers</button><button aria-pressed="${c.scope==="2s"}" data-sc="2s">2 saisons</button></div>
  <div class="seg" role="group" aria-label="Lieu"><button aria-pressed="${c.where==="tous"}" data-w="tous">Tous</button><button aria-pressed="${c.where==="dom"}" data-w="dom">Domicile</button><button aria-pressed="${c.where==="ext"}" data-w="ext">Extérieur</button>${nx?`<button aria-pressed="${c.where==="adv"}" data-w="adv">vs ${esc(AB[nx.o])}</button>`:""}</div></div>`;
  h+=`<div class="card"><div class="muted small">${esc(p.n)} · ${tl(c.th,c.s)} · ${esc(c.scope==="s"?"saison 2026-27":c.scope==="10"?"10 derniers matchs":"2026-27 et 2025-26")}</div>
  <div class="big"><div><b class="num">${a.n?fp(a.f):"–"}</b><span>${a.k}/${a.n} matchs</span></div><div><b class="num">${s10.n?fp(s10.f):"–"}</b><span>sur 10 derniers (${s10.k}/${s10.n})</span></div>
  <div><b class="num">${f2(fair(a.f))}</b><span>cote équitable (1 ÷ fréquence)</span></div><div><b class="num">${f2(est(a.f))}</b><span>cote estimée (calée Winamax)</span></div></div>
  <div class="ctl" style="margin:6px 0;align-items:end"><label class="small muted">Cote du bookmaker (optionnel)<input class="lo" id="co" inputmode="decimal" placeholder="ex. ${f2(est(a.f))}"></label><button class="add" data-add="${p.id}|${c.s}|${c.th}">+ Ajouter au panier</button>${CART.length?`<button class="add" data-gocart="1">Voir le panier (${CART.length})</button>`:""}</div>${a.n<S.minN?`<div class="warn">Échantillon court (${a.n} matchs, minimum ${S.minN}) : à prendre avec prudence.</div>`:""}
  <div class="ladder">${T.slice(lo,hi).map(t=>{const q=freq(rows,c.s,t),o=est(q.f);return `<button class="rung" data-th="${t}" ${t===c.th?'aria-current="true"':""}><span class="t num">+${(t-0.5).toFixed(1).replace(".",",")}</span><span class="bar"><i style="width:${q.n?Math.round(q.f*100):0}%"></i></span><span class="p num">${q.n?fp(q.f):"–"}</span><span class="o num">${o?f2(o):"–"}</span></button>`;}).join("")}</div></div>`;
  if(ids.length){
    const gA=rowsFor(p,c.scope,c.where,nx?nx.o:-1,ids,"ABS"), gP=rowsFor(p,c.scope,c.where,nx?nx.o:-1,ids,"PRES");
    const mean=(R)=>R.length?R.reduce((t,r)=>t+sv(r,c.s),0)/R.length:null, line=(lab,R)=>{const q=freq(R,c.s,c.th);return `<tr><td>${lab}</td><td class="num">${R.length}</td><td class="num">${R.length?fp(q.f):"–"}</td><td class="num">${f1(mean(R))}</td></tr>`;};
    h+=`<div class="card"><b>Avec / sans ${ids.length>1?"ces absents":"cet absent"}</b><table class="cmp" style="margin-top:6px"><tr><td></td><td class="l">Matchs</td><td class="l">% seuil</td><td class="l">Moyenne</td></tr>${line("Tous absents",gA)}${line("Tous présents",gP)}</table>
    ${gA.length<5?`<div class="warn"><b>Échantillon insuffisant</b> (${gA.length} match${gA.length>1?"s":""} avec ${ids.length>1?"ces joueurs absents":"ce joueur absent"}) : aucune conclusion fiable.</div>`:""}
    <div class="small muted">« Absent » = aucun match enregistré ce jour-là alors que le coéquipier fait partie de l'équipe (saison en cours : tout match de l'équipe sans lui ; saison précédente : entre son premier et son dernier match) (absence, inactivité ou DNP non distingués). Association historique, pas causalité. Mêmes filtres (échantillon, lieu) que ci-dessus.</div></div>`;
  }
  h+=chartSvg(rows,c.s,c.th);
  if(nx){const g=nx.g, dc=TEAMS[nx.o].dc&&TEAMS[nx.o].dc[c.s], ab=absOfGame(g);
    h+=`<div class="card"><b>Prochain match : ${esc(AB[g.a])} à ${esc(AB[g.h])}</b> <span class="muted small">${esc(dayLabel(g.when))} · ${hhmm(g.when)}</span>
    ${dc?`<div class="small" style="margin-top:6px"><b>Déf. adverse</b> (${esc(AB[nx.o])}) : ${ord(dc[1])}/30${dc[1]<=8?" (solide)":dc[1]>=23?" (perméable)":""} aux ${LABD[c.s]} · ${ord(dc[2])} sur 10 matchs</div>`:""}
    ${ab.length?`<div class="small" style="margin-top:6px">${ab.map(x=>`<span class="pill ${stTag(x.s)}" style="background:${STC[x.s]||""};color:#222">${esc(x.p)} · ${FR[x.s]||x.s}</span>`).join(" ")}</div>`:""}</div>`;}
  return h+disc;
}

/* ---------- rendu et événements ---------- */
function viewNow(){return V.tab==="soiree"?viewSoiree():V.tab==="top"?viewTop():V.tab==="match"?viewMatch():V.tab==="tend"?viewTend():V.tab==="cart"?viewCart():viewCalc();}
function render(){
  const v=$("#view");
  v.innerHTML=viewNow();
  document.querySelectorAll("#tabs button").forEach(b=>b.setAttribute("aria-selected",b.dataset.t===V.tab));
  window.scrollTo(0,0);
}
function rerender(){const y=window.scrollY; const v=$("#view"); v.innerHTML=viewNow(); window.scrollTo(0,y);}
$("#tabs").addEventListener("click",e=>{const b=e.target.closest("button[data-t]"); if(b){V.tab=b.dataset.t;render();}});
$("#view").addEventListener("click",e=>{
  const g=e.target.closest("[data-g]"); if(g){V.gid=g.dataset.g;V.tab="match";render();return;}
  const ac=e.target.closest("[data-addc]"); if(ac){ac.dataset.addc.split(";").forEach(q=>{const [pid,st,t]=q.split("|"); if(!CART.some(x=>x.pid==+pid&&x.s===st&&x.t==+t)) CART.push({pid:+pid,s:st,t:+t});}); saveC(); ac.textContent="Ajouté ✓"; ac.disabled=true; return;}
  const ad=e.target.closest("[data-add]"); if(ad){const [pid,st,t]=ad.dataset.add.split("|"); const co=$("#co"), ov=co?num(co.value):null; const ex=CART.find(x=>x.pid==+pid&&x.s===st&&x.t==+t); if(ex){if(ov>1)ex.o=ov;} else CART.push(ov>1?{pid:+pid,s:st,t:+t,o:ov}:{pid:+pid,s:st,t:+t}); saveC(); ad.textContent="Ajouté ✓"; ad.disabled=true; return;}
  if(e.target.closest("[data-gocart]")){V.tab="cart";render();return;}
  const nl=e.target.closest("[data-newleg]"); if(nl){
    const g=gById(V.cartGame&&gById(V.cartGame)?V.cartGame:D.games[0].id); if(!g||CART.length>=10) return;
    const pool=BYTEAM[g.h].concat(BYTEAM[g.a]).filter(q=>!isOut(g,q.id)&&q.av[0]>=S.mpg).sort((u,v)=>v.av[0]-u.av[0]);
    const q=pool.find(z=>!CART.some(c=>c.pid===z.id))||pool[0]||BYTEAM[g.h][0]; if(!q) return;
    const r=seasonRows(q), th=THP.PTS.find(t=>freq(r,"PTS",t).f<=0.8)||THP.PTS[0];
    CART.push({pid:q.id,s:"PTS",t:th}); saveC(); rerender(); return;}
  const rm=e.target.closest("[data-rm]"); if(rm){CART.splice(+rm.dataset.rm,1);saveC();rerender();return;}
  if(e.target.closest("[data-clear]")){CART=[];saveC();rerender();return;}
  const ms=e.target.closest("[data-ms]"); if(ms){V.ms=ms.dataset.ms;V.mt=null;rerender();return;}
  const tm=e.target.closest("[data-tdm]"); if(tm){tendCalc();V.td.mode=tm.dataset.tdm;V.td.e1=-1;V.td.e2=-1;V.td.more=false;rerender();return;}
  const ts=e.target.closest("[data-tds]"); if(ts){tendCalc();V.td.s=ts.dataset.tds;V.td.th=null;rerender();return;}
  const tmo=e.target.closest("[data-tdmore]"); if(tmo){V.td.more=tmo.dataset.tdmore==="1";rerender();return;}
  const c=V.calc;
  const s=e.target.closest("[data-s]"); if(s){c.s=s.dataset.s;c.th=null;rerender();return;}
  const sc=e.target.closest("[data-sc]"); if(sc){c.scope=sc.dataset.sc;rerender();return;}
  const w=e.target.closest("[data-w]"); if(w){c.where=w.dataset.w;rerender();return;}
  const r=e.target.closest("[data-th]"); if(r){c.th=+r.dataset.th;rerender();return;}
  if(e.target.id==="up"||e.target.id==="dn"){const T=THR[c.s],i=T.indexOf(c.th)+(e.target.id==="up"?1:-1); if(i>=0&&i<T.length){c.th=T[i];rerender();}}
});
$("#view").addEventListener("change",e=>{
  const id=e.target.id;
  if(id==="gsel"){V.gid=e.target.value;rerender();}
  else if(id==="mt"){V.mt=+e.target.value;rerender();}
  else if(id&&id.startsWith("td_")){tendCalc(); const T=V.td, v=e.target.value;
    if(id==="td_th")T.th=+v; else if(id==="td_f")T.fmin=+v; else if(id==="td_p1")T.p1=+v; else if(id==="td_p2")T.p2=+v; else if(id==="td_e1")T.e1=+v; else if(id==="td_e2")T.e2=+v; else if(id==="td_n")T.minN=Math.max(3,Math.round(+v)||5);
    T.more=false; rerender();}
  else if(id==="ct"){V.calc.t=+e.target.value;V.calc.pid=0;V.calc.ab=[0,0,0];rerender();}
  else if(id==="cp"){V.calc.pid=+e.target.value;V.calc.ab=[0,0,0];rerender();}
  else if(e.target.dataset.ab!==undefined){V.calc.ab[+e.target.dataset.ab]=+e.target.value;rerender();}
  else if(id==="cm"){S.cotemin=Math.max(1.01,+e.target.value||DEF.cotemin);saveS();rerender();}
  else if(id==="mn"){S.minN=Math.max(3,Math.round(+e.target.value)||DEF.minN);saveS();rerender();}
  else if(id==="scope"){V.topScope=e.target.value;rerender();}
  else if(id==="kind"){V.topK=+e.target.value;rerender();}
  else if(id==="cgame"){V.cartGame=e.target.value;rerender();}
  else if(e.target.dataset.lp!==undefined){const L=CART[+e.target.dataset.lp]; if(L){L.pid=+e.target.value; delete L.o; saveC(); rerender();}}
  else if(e.target.dataset.ls!==undefined){const L=CART[+e.target.dataset.ls]; if(L){L.s=e.target.value; const r=seasonRows(PID[L.pid]); L.t=THP[L.s].find(t=>freq(r,L.s,t).f<=0.8)||THP[L.s][0]; delete L.o; saveC(); rerender();}}
  else if(e.target.dataset.lt!==undefined){const L=CART[+e.target.dataset.lt]; if(L){L.t=+e.target.value; delete L.o; saveC(); rerender();}}
  else if(e.target.dataset.lo!==undefined){const i=+e.target.dataset.lo, v=num(e.target.value); if(CART[i]){if(v>1)CART[i].o=v; else delete CART[i].o; saveC(); rerender();}}
  else if(e.target.dataset.bk!==undefined){const v=num(e.target.value); if(v>1)BK[e.target.dataset.bk]=v; else delete BK[e.target.dataset.bk]; try{localStorage.setItem("nba_bk",JSON.stringify(BK));}catch(x){} rerender();}
  else if(id==="mise"){MISE=num(e.target.value)||10; try{localStorage.setItem("nba_mise",String(MISE));}catch(x){} rerender();}
});
/* réglages */
function openSheet(){
  $("#sheetin").innerHTML=`<h2>Réglages</h2><div class="ctl"><label>Marge supplémentaire sur les cotes estimées (%) – 0 = calage Winamax<input type="number" id="r_m" step="1" min="0" max="30" value="${Math.round(S.marge*100)}"></label>
  <label>Cote estimée minimale<input type="number" id="r_c" step="0.05" min="1.01" value="${S.cotemin}"></label><label>Matchs minimum<input type="number" id="r_n" min="3" value="${S.minN}"></label><label>Minutes moyennes minimum (tops)<input type="number" id="r_g" min="0" max="40" value="${S.mpg}"></label></div>
  <div class="ctl"><label>Gros marqueur (pts)<input type="number" id="r_0" value="${S.role[0]}"></label><label>Gros rebondeur (reb)<input type="number" id="r_1" value="${S.role[1]}"></label><label>Gros passeur (pas.)<input type="number" id="r_2" value="${S.role[2]}"></label><label>Beaucoup de tirs (tirs tentés)<input type="number" id="r_3" value="${S.role[3]}"></label></div>
  <div class="warn">Données : matchs jusqu'au ${esc(D.last)} · application générée le ${esc(D.gen)}${D.absrep?" · rapport d'absences du "+esc(D.absrep):" · aucun rapport d'absences lu"}.<br>Pour mettre à jour : lancez ACTUALISER.bat sur le PC.</div>
  <div class="ctl"><button class="gear" style="background:var(--ink);color:#fff;min-height:44px" id="r_ok">Enregistrer</button><button class="gear" style="color:var(--ink);border-color:var(--line);min-height:44px" id="r_x">Fermer</button></div>`;
  $("#sheet").setAttribute("open","");
}
$("#gear").onclick=openSheet;
$("#sheet").addEventListener("click",e=>{
  if(e.target.id==="sheet"||e.target.id==="r_x"){$("#sheet").removeAttribute("open");}
  if(e.target.id==="r_ok"){
    S.marge=Math.min(.3,Math.max(0,(+$("#r_m").value||0)/100)); S.cotemin=Math.max(1.01,+$("#r_c").value||DEF.cotemin); S.minN=Math.max(3,Math.round(+$("#r_n").value)||DEF.minN); S.mpg=Math.max(0,Math.min(40,+$("#r_g").value||0));
    S.role=[0,1,2,3].map(i=>+$("#r_"+i).value||DEF.role[i]); saveS(); $("#sheet").removeAttribute("open"); rerender();
  }
});
saveC();
$("#stamp").textContent="matchs jusqu'au "+D.last;
render();
if("serviceWorker" in navigator && location.protocol.startsWith("http")){try{navigator.serviceWorker.register("sw.js");}catch(e){}}
})();

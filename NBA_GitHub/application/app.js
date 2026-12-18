"use strict";
(function(){
const D=window.NBA; if(!D){document.getElementById("view").textContent="Données absentes : lancez ACTUALISER.bat.";return;}
const $=s=>document.querySelector(s);
const esc=s=>String(s==null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const fp=x=>x==null?"–":Math.round(x*100)+"%";
const fcl=f=>f==null?"":f>=0.75?"hi":f>=0.55?"md":"lo";   /* vert ≥ 75 %, orange 55–75 %, rouge < 55 % */
const fb=f=>`<b class="fq ${fcl(f)} num">${fp(f)}</b>`;
const f2=x=>x==null?"–":x.toFixed(2).replace(".",",");
const SL={PTS:"points",REB:"rebonds",AST:"passes","3PM":"tirs à 3 pts",PR:"pts + reb",PA:"pts + passes",RA:"reb + passes",PRA:"pts + reb + passes"};
const tl=(t,s)=>"+"+(t-0.5).toFixed(1).replace(".",",")+" "+(SL[s]||s);
const f1=x=>x==null?"–":x.toFixed(1).replace(".",",");
const ord=n=>n===1?"1er":n+"e";

/* ---------- réglages (sauvegarde locale facultative) ---------- */
const nN=(v,d)=>{const x=Math.round(+v); return String(v).trim()!==""&&isFinite(x)&&x>=0?x:d;}; /* nombre de matchs minimum : 0 accepté (= aucun minimum) */
if(D.games&&D.games.length){D.games.sort((x,y)=>x.when<y.when?-1:x.when>y.when?1:0); const d0=D.games[0].id.slice(0,8); D.games=D.games.filter(g=>g.id.slice(0,8)===d0);} /* uniquement la prochaine soirée */
const DEF=D.cfg; let S={marge:DEF.marge,cotemin:DEF.cotemin,minN:DEF.minN,role:DEF.role.slice(),mpg:20,onlyReal:true};
try{const j=localStorage.getItem("nba_reglages"); if(j) S=Object.assign(S,JSON.parse(j));}catch(e){}
/* source des cotes : Winamax et/ou mes estimations */
const syncOdds=()=>{ if(S.useReal===undefined){S.useReal=true; S.useEst=S.onlyReal===false;} if(!S.useReal&&!S.useEst) S.useReal=true; S.onlyReal=S.useReal&&!S.useEst; S.onlyEst=S.useEst&&!S.useReal; };
syncOdds();
const saveS=()=>{try{localStorage.setItem("nba_reglages",JSON.stringify(S));}catch(e){}};
/* types de paris autorisés dans les classements (oui/non par statistique) */
const onT=s=>!Array.isArray(S.types)||S.types.includes(s);
const TNAME={PTS:"Points",REB:"Rebonds",AST:"Passes","3PM":"3 points",PR:"Pts+reb",PA:"Pts+passes",RA:"Reb+passes",PRA:"Pts+reb+passes"};
function typeChips(){
  const all=STATS.every(onT), simple=["PTS","REB","AST","3PM"], only4=STATS.every(x=>onT(x)===simple.includes(x));
  return `<div class="card typebox"><b>Types de paris</b> <span class="muted small">touche pour activer ou désactiver</span>
  <div class="chips" style="margin-top:8px">${STATS.map(x=>`<button aria-pressed="${onT(x)}" data-ty="${x}">${onT(x)?"✓ ":""}${esc(TNAME[x]||x)}</button>`).join("")}</div>
  <div class="chips" style="margin-top:6px"><button aria-pressed="${!S.plyoff}" data-plyt="1">${!S.plyoff?"✓ ":""}Paris joueurs</button><span class="muted small" style="align-self:center">Paris d'équipe :</span>${EQK.map(([k,l])=>`<button aria-pressed="${onEQ(k)}" data-eqt="${k}">${onEQ(k)?"✓ ":""}${l}</button>`).join("")}</div>
  <div class="chips" style="margin-top:6px"><button class="mini" aria-pressed="${all}" data-typ="all">Tous</button><button class="mini" aria-pressed="${only4}" data-typ="simples">Sans les cumuls (points, rebonds, passes, 3 points)</button></div></div>`;
}

/* ---------- index des données ---------- */
const TEAMS=D.teams, AB=TEAMS.map(t=>t.a), PLY=D.players, PID={}; PLY.forEach(p=>PID[p.id]=p);
const BYTEAM=AB.map(()=>[]); PLY.forEach(p=>BYTEAM[p.t].push(p)); BYTEAM.forEach(l=>l.sort((a,b)=>b.av[0]-a.av[0]));
const STATS=D.stats, THR=D.thr;
/* cotes Winamax relevées (vidéos d'écran) : cote réelle quand elle existe, sinon estimation */
const CO={}; (function(){const C=window.NBA_COTES; if(!C||!C.games) return; for(const gid in C.games){for(const r of C.games[gid].p){const k=r[0]+"|"+r[1]; const e=CO[k]||(CO[k]={g:gid,m:{}}); e.m[r[2]]=r[3]; if(r[4]===1)(e.ou||(e.ou={}))[r[2]]=1;}}})();
const realOdd=(pid,s,t,g)=>{if(S.onlyEst) return null; const c=CO[pid+"|"+s]; return c&&g&&c.g===g.id&&c.m[t]!=null?c.m[t]:null;};
const isOU=(pid,s,t,g)=>{if(S.onlyEst) return false; const c=CO[pid+"|"+s]; return !!(c&&g&&c.g===g.id&&c.ou&&c.ou[t]);};
const realThr=(pid,s,g)=>{if(S.onlyEst) return null; const c=CO[pid+"|"+s]; return c&&g&&c.g===g.id?Object.keys(c.m).map(Number).sort((a,b)=>a-b):null;};
/* seuils PARIABLES : grille proposée par les bookmakers (points et combinés de points par paliers de 5, autres : tous les x,5) */
const gridOK=(s,t)=>(!(["PTS","PR","PA","PRA"].includes(s))||t%5===0)&&t>=({REB:2,AST:2,"3PM":2,RA:3}[s]||1);
const THP=Object.fromEntries(STATS.map(s=>[s,THR[s].filter(t=>gridOK(s,t))]));
const LABD={PTS:"points concédés",REB:"rebonds concédés",AST:"passes concédées","3PM":"tirs à 3 pts concédés",PR:"points + rebonds concédés",PA:"points + passes concédés",RA:"rebonds + passes concédés",PRA:"points + rebonds + passes concédés"};
const sv=(r,s)=>s==="PTS"?r[5]:s==="REB"?r[6]:s==="AST"?r[7]:s==="3PM"?r[8]:s==="PR"?r[5]+r[6]:s==="PA"?r[5]+r[7]:s==="RA"?r[6]+r[7]:r[5]+r[6]+r[7];
const seasonRows=p=>p.g.filter(r=>r[3]===0);
/* ajustement à l'adversaire : les matchs joués contre des défenses proches de celle de l'adversaire du soir (stat concédée comparable) pèsent plus lourd dans la fréquence ; poids plancher 0,2 pour garder un échantillon utile */
const _adjc={};
function adjRows(p,opp){
  const rows=seasonRows(p); if(S.noadj||opp==null||opp<0) return rows;
  const key=p.id+"|"+opp; if(_adjc[key]&&_adjc[key].n===rows.length) return _adjc[key].r;
  const to=TEAMS[opp].dc||{}; const r=rows.map(x=>{const z=TEAMS[x[1]]&&TEAMS[x[1]].dc; if(!z) return x; const y=x.slice(); y.W={}; for(const s in to){const a=z[s],b=to[s]; y.W[s]=(a&&b&&a[0]>0&&b[0]>0)?Math.max(0.2,Math.exp(-Math.pow(Math.log(a[0]/b[0]),2)/(2*0.05*0.05))):1;} return y;});
  _adjc[key]={n:rows.length,r}; return r;
}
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
function freq(rows,s,t){let k=0,w=0,wk=0;for(const r of rows){const x=r.W?(r.W[s]!=null?r.W[s]:1):1; w+=x; if(sv(r,s)>=t){k++;wk+=x;}} return {k,n:rows.length,f:rows.length?(w?wk/w:0):null};}
const CALI=(window.NBA_COTES&&window.NBA_COTES.cal)||null; const CAL=(CALI&&CALI.c)||[-0.0442,0.8876,0.3938]; // calage des cotes estimées sur toutes les cotes Winamax relevées (recalculé à chaque nouvel envoi, dans cotes.js)
const calP=(f,n)=>{n=n||22; const fs=(f*n+1)/(n+2), q=Math.min(.98,Math.max(.02,fs)), x=Math.log(q/(1-q)); return 1/(1+Math.exp(-(CAL[0]*x*x+CAL[1]*x+CAL[2])));};
const calInv=p=>{const y=Math.log(p/(1-p)), d=CAL[1]*CAL[1]-4*CAL[0]*(CAL[2]-y), x=(-CAL[1]+Math.sqrt(Math.max(0,d)))/(2*CAL[0]); return 1/(1+Math.exp(-x));};
const fair=f=>f>0?1/f:null, est=(f,n)=>f>0?Math.max(1.01,1/(calP(f,n)*(1+S.marge))):null;
/* modèle fin (si calé) : fréquence saison + 10 derniers matchs + type de pari ; sinon calage de base */
const CST=["PTS","REB","AST","3PM","PR","PA","RA","PRA"], lgt=q=>Math.log(q/(1-q)), xfq=(f,n)=>lgt(Math.min(.98,Math.max(.02,(f*n+1)/(n+2))));
const estX=(f,s,f10)=>{ const R=CALI&&CALI.r; if(!(f>0)) return null; if(!R||!s||f10==null||!CST.includes(s)) return est(f);
  const x=xfq(f,22), y=xfq(f10,10), v=[x*x*x,x*x,x,1,y,y*x].concat(CST.slice(1).map(k=>s===k?1:0)).concat(CST.slice(1).map(k=>s===k?x:0));
  let z=0; for(let i=0;i<v.length;i++) z+=R[i]*v[i]; return Math.max(1.01,(1+Math.exp(-z))/(1+S.marge)); };

/* ---------- absences ---------- */
const ABS=D.abs||[];
/* ESPN marque parfois « Out » un joueur que sa propre note décrit seulement incertain (« questionable », « doubtful ») : on garde le statut de la note */
ABS.forEach(x=>{ if(x.s!=="Out"||!/ESPN/.test(x.r||"")) return; const t=String(x.r).replace(/^\[[^\]]*\]\s*[^:]*:\s*/,"").toLowerCase();
  if(/\b(ruled out|will (not|miss)|won't play|out for|out indefinitely|is out)\b/.test(t)) return;
  if(/\bdoubtful\b/.test(t)) x.s="Doubtful"; else if(/\bquestionable\b|game-time decision/.test(t)) x.s="Questionable"; else if(/\bprobable\b/.test(t)) x.s="Probable"; });
function roleOf(id){
  const p=PID[id]; if(!p) return "";
  const a=p.av, r=[]; // [min,pts,reb,ast,fga]
  if(a[1]>=S.role[0]) r.push("gros marqueur"); if(a[2]>=S.role[1]) r.push("gros rebondeur"); if(a[3]>=S.role[2]) r.push("gros passeur"); if(a[4]>=S.role[3]) r.push("prend beaucoup de tirs");
  return r.join(", ");
}
/* absences ajoutées à la main (dernière minute, oubli du rapport) ou joueur annoncé absent qui joue finalement */
let MANU=[]; try{MANU=JSON.parse(localStorage.getItem("nba_absmanu")||"[]");}catch(e){}
const saveManu=()=>{try{localStorage.setItem("nba_absmanu",JSON.stringify(MANU));}catch(e){} for(const k in _absc) delete _absc[k]; try{for(const k in _pmc) delete _pmc[k];}catch(e){}};
const absOfGame=g=>{const m=AB[g.a]+"@"+AB[g.h], man=MANU.filter(x=>x.gid===g.id&&PID[x.id]), ids=new Set(man.map(x=>x.id));
  return ABS.filter(a=>a.m===m&&!ids.has(a.id)).concat(man.map(x=>({m,team:AB[PID[x.id].t],p:PID[x.id].n,id:x.id,s:x.s,r:"ajouté à la main",man:true})));};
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
let BBMIN=null; /* cote mini par pari imposée par la liste « Meilleurs paris » */
function bestBet(p,opp,g){
  const rows=adjRows(p,opp); const n=rows.length; if(n<S.minN) return null;
  const last=rows.slice(-10); let best=null;
  for(const s of STATS){ if(!onT(s)) continue;
    for(const t of (realThr(p.id,s,g)||(S.onlyReal?[]:THP[s]))){
      const a=freq(rows,s,t); if(!a.k||a.f<0.04) break;
      if(isEx(p.id,s,t)) continue;
      const ro=realOdd(p.id,s,t,g), o=ro!=null?ro:estX(a.f,s,freq(rows.slice(-10),s,t).f); if(o>=Math.max(BBMIN!=null?BBMIN:S.cotemin,S.lmin||0)){ if(S.lmax&&o>S.lmax) break;
        const b=freq(last,s,t), b5=freq(rows.slice(-5),s,t); if((S.fmin&&a.f<S.fmin-1e-9)||(S.f10min&&b.f<S.f10min-1e-9)||(S.f5min&&b5.f<S.f5min-1e-9)) continue; const c={p,s,t,k:a.k,n,f:a.f,f10:b.f,f5:b5.f,o,fo:fair(a.f),real:ro!=null};
        if(!best||c.f>best.f+1e-9||(Math.abs(c.f-best.f)<1e-9&&(c.f10>best.f10+1e-9||(Math.abs(c.f10-best.f10)<1e-9&&n>best.n)))) best=c;
        break;
      }
    }
  }
  return (best&&S.fmin&&best.f<S.fmin-1e-9)?null:best;
}
function eqChart(x){ /* même graphique que pour les joueurs, pour un pari d'équipe : barre verte = le pari serait passé ce soir-là */
  const c=x&&x.ch; if(!c||!c.v.length) return "";
  const one=(rows,cls,lab)=>{const v=rows.map(z=>z[0]), n=v.length, ok=rows.filter(z=>z[1]).length, W=120, H=58, lo=Math.min(0,c.line,...v), hi=Math.max(c.line+1,...v), pad=(hi-lo)*0.08, mn=lo<0?lo-pad:(c.unit==="pts"?Math.min(c.line,...v)*0.85:0), mx=hi+pad, bw=W/n, y=q=>H-(q-mn)/(mx-mn)*H, y0=y(Math.max(mn,0)), ly=y(c.line);
    return `<div class="${cls}"><svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}" preserveAspectRatio="none" role="img" aria-label="${lab} : ${ok} sur ${n}">${rows.map((z,i)=>{const a=y(z[0]),top=Math.min(a,y0),h=Math.max(1,Math.abs(y0-a));return `<rect x="${(i*bw+bw*0.12).toFixed(2)}" y="${top.toFixed(1)}" width="${(bw*0.76).toFixed(2)}" height="${h.toFixed(1)}" fill="${z[1]?"#1f9d55":"#d64545"}"/>`;}).join("")}<line x1="0" x2="${W}" y1="${ly.toFixed(1)}" y2="${ly.toFixed(1)}" stroke="currentColor" stroke-width="1.2" stroke-dasharray="3 2"/></svg><div class="mc-l num">${lab} · <b>${ok}/${n}</b></div></div>`;};
  const m=S.chM||(S.chS?"s":"10");
  return `<div class="mc eqmc" data-m="${m}">${one(c.v.slice(-5),"c5","5 derniers")}${one(c.v.slice(-10),"c10","10 derniers")}${one(c.v,"cs","Saison")}<div class="mcbs"><button class="mcb" data-mc="5">5</button><button class="mcb" data-mc="10">10</button><button class="mcb" data-mc="s">Saison</button></div></div>`;
}
function miniChart(p,s,t){ /* petit graphique match par match de la stat du pari, ligne = seuil */
  const all=seasonRows(p).slice().sort((x,y)=>x[0]-y[0]); if(!all.length) return "";
  const one=(rows,cls,lab)=>{const v=rows.map(r=>sv(r,s)), n=v.length, ok=v.filter(x=>x>=t).length, W=120, H=58, mx=Math.max(t+1,...v)*1.08, bw=W/n, y=q=>H-q/mx*H, ly=y(t-0.5);
    return `<div class="${cls}"><svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}" preserveAspectRatio="none" role="img" aria-label="${lab} : ${ok} sur ${n}">${v.map((q,i)=>`<rect x="${(i*bw+bw*0.12).toFixed(2)}" y="${y(q).toFixed(1)}" width="${(bw*0.76).toFixed(2)}" height="${(H-y(q)).toFixed(1)}" fill="${q>=t?"#1f9d55":"#d64545"}"/>`).join("")}<line x1="0" x2="${W}" y1="${ly.toFixed(1)}" y2="${ly.toFixed(1)}" stroke="currentColor" stroke-width="1.2" stroke-dasharray="3 2"/></svg><div class="mc-l num">${lab} · <b>${ok}/${n}</b></div></div>`;};
  const m=S.chM||(S.chS?"s":"10");
  return `<div class="mc" data-m="${m}">${one(all.slice(-5),"c5","5 derniers")}${one(all.slice(-10),"c10","10 derniers")}${one(all,"cs","Saison")}<div class="mcbs"><button class="mcb" data-mc="5">5</button><button class="mcb" data-mc="10">10</button><button class="mcb" data-mc="s">Saison</button></div></div>`;
}

/* ---------- minutes prévues : moyenne des 10 derniers matchs, corrigée des coéquipiers absents et du risque d'écart final important ---------- */
const PMK={k:8,st:0,bench:0,mid:0}; /* réglé sur la saison : l'effet des absents aide un peu (écart moyen 4,56 → 4,50 min) ; corriger pour le risque d'écart final dégradait la prévision, il est donc à 0 */
function projMinCore(rows,ids,pb){ const last=rows.slice(-10); if(last.length<3) return null; const m=(L)=>L.reduce((a,r)=>a+r[4],0)/L.length, base=m(last);
  let adj=0,n=0; if(ids&&ids.length){ let A=rows.filter(r=>absGroup(r,ids)==="ABS"), P=rows.filter(r=>absGroup(r,ids)==="PRES"); if(A.length<1&&ids.length>1){ids=[ids[0]]; A=rows.filter(r=>absGroup(r,ids)==="ABS"); P=rows.filter(r=>absGroup(r,ids)==="PRES");} if(A.length&&P.length>=3){ n=A.length; adj=n/(n+PMK.k)*(m(A)-m(P)); } }
  const bl=(pb||0)*(base>=28?PMK.st:base<20?PMK.bench:PMK.mid);
  return {base,proj:Math.max(0,Math.min(44,base+adj+bl)),adj,bl,n}; }
const _pmc={};
function projMin(p,g){ if(!g) return null; const k=p.id+"|"+g.id+"|"+MANU.length; if(_pmc[k]!==undefined) return _pmc[k];
  const e=expect(g); let pb=0; if(e){const b=blowout(g,e); pb=Math.min(1,b.h15+b.a15);}
  return _pmc[k]=projMinCore(seasonRows(p).slice().sort((a,b)=>a[0]-b[0]),absMates(p,g).map(q=>q.id),pb); }
function minNote(x){ if(x.eq||!x.g) return ""; const m=projMin(x.p,x.g); if(!m) return "";
  const d=m.proj-m.base, warn=d<=-3, up=d>=3;
  return `<b>Minutes prévues</b> ≈ ${Math.round(m.proj)} <span class="muted">(10 derniers : ${Math.round(m.base)}${Math.abs(m.adj)>=1?` · absents ${m.adj>0?"+":""}${Math.round(m.adj)}`:""}${Math.abs(m.bl)>=1?` · risque d'écart ${m.bl>0?"+":""}${Math.round(m.bl)}`:""})</span>${warn?' <b class="dn">⚠ en baisse</b>':up?' <b class="up">en hausse</b>':""}`; }
function legNote(x){ /* ligne sous chaque pari d'un combiné : défense adverse sur la stat + statut incertain du joueur */
  if(x.eq||!x.g) return ""; const o=notes(x,x.g,x.side).filter(s=>s.startsWith("<b>Déf.")||s.startsWith("<b>Statut")); const mn=minNote(x); if(mn) o.push(mn);
  return o.length?`<div class="small muted ln">${o.join(" · ")}</div>`:"";
}
function notes(c,g,side){
  const out=[]; const opp=side==="h"?g.a:g.h;
  const dc=TEAMS[opp].dc&&TEAMS[opp].dc[c.s];
  if(dc){const r=dc[1]; out.push(`<b>Déf. adverse</b> (${esc(AB[opp])}) : ${ord(r)}/30${r<=8?" (solide)":r>=23?" (perméable)":""} aux ${LABD[c.s]}`);}
  const mine=absOfGame(g).filter(a=>a.id===c.p.id)[0];
  if(mine&&mine.s!=="Out") out.push(`<b>Statut incertain</b> : ${FR[mine.s]||mine.s}`);
  if(c.p&&!c.eq){ const mn=minNote({p:c.p,g,eq:false}); if(mn) out.push(mn); }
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
const exK=(pid,st,t)=>pid+"|"+st+"|"+t; const isEx=(pid,st,t)=>(S.excl||[]).includes(exK(pid,st,t));
const COMB=["PTS","REB","AST","3PM","EQ"];
/* paris d'équipe (cotes Winamax relevées) : probabilité = la plus prudente entre le modèle (loi normale sur les points attendus) et la probabilité du marché sans marge */
const PhiE=z=>{const t=1/(1+0.2316419*Math.abs(z)),d=0.3989423*Math.exp(-z*z/2),p=d*t*(0.3193815+t*(-0.3565638+t*(1.781478+t*(-1.821256+t*1.330274))));return z>0?1-p:p;};
const EQK=[["win","Vainqueur"],["hcp","Handicap"],["tot","Total du match"],["tt","Total d'une équipe"]];
const onEQ=k=>!S.eqoff&&(!Array.isArray(S.eqt)||S.eqt.includes(k));
const EQL={};
function teamLegs(g){
  let T=((window.NBA_COTES&&window.NBA_COTES.games||{})[g.id]||{}).T; const e=expect(g); if(!e) return []; let est=false;
  if(S.onlyEst) T=null;
  if(!T){ if(S.onlyReal) return []; est=true; T=null; }
  const H=TEAMS[g.h],A=TEAMS[g.a], sdm=Math.sqrt((H.sd||10)**2+(A.sd||10)**2), mg=e.eh-e.ea, ng=Math.min(H.ng||0,A.ng||0), out=[]; let i=0;
  /* fréquence réelle de la saison : part des matchs de l'équipe (ou des deux équipes) où le pari aurait passé */
  /* ajustement à l'adversaire : chaque match passé est ramené à ce qu'il aurait été contre l'adversaire du soir (défense et attaque moyennes de l'adversaire de l'époque comparées à celles de l'adversaire du soir) */
  let hs=0,hn=0; TEAMS.forEach(t=>(t.tg||[]).forEach(r=>{if(r[1]){hs+=r[2]-r[3];hn++;}})); const hca=hn?hs/hn/2:0;   /* avantage du terrain : moitié de l'écart moyen à domicile */
  const adj=(rows,me,opp,homeTonight)=>rows.map(r=>{const z=TEAMS[r[4]]; if(!z||!z.s.PTSC||!opp.s.PTSC) return r;
    let pts=r[2]-(z.s.PTSC[0]-opp.s.PTSC[0]), al=r[3]-(z.s.PTS[0]-opp.s.PTS[0]);
    const pz=(me.s.PACE[0]+z.s.PACE[0])/2, pt=(me.s.PACE[0]+opp.s.PACE[0])/2, k=pz>0?pt/pz:1; pts*=k; al*=k;   /* rythme : même match joué à la vitesse du soir */
    const dv=(homeTonight?1:-1)-(r[1]?1:-1); pts+=dv*hca/2; al-=dv*hca/2;                                          /* lieu : domicile / extérieur */
    return [r[0],r[1],pts,al,r[4]];});
  const hh=adj(H.tg||[],H,A,true), aa=adj(A.tg||[],A,H,false);
  const hist=(fh,fa)=>{let k=0,n=0; const rs=[]; if(fh){hh.forEach(r=>{n++;const ok=!!fh(r);if(ok)k++;rs.push([r[0],ok,r,"h"]);});} if(fa){aa.forEach(r=>{n++;const ok=!!fa(r);if(ok)k++;rs.push([r[0],ok,r,"a"]);});} return n>=8?{k:Math.round(k),n,f:(k+1)/(n+2),rs}:null;};
  /* données du petit graphique d'un pari d'équipe : valeur match par match (écart, total ou points de l'équipe) et ligne du pari */
  const mkCh=(k,hs)=>{ if(!hs||!hs.rs||!hs.rs.length) return null; const L=parseFloat(k.slice(3)); const kind=k.slice(0,3);
    const vf=kind==="tot"?r=>r[2]+r[3]:(kind==="tth"||kind==="tta")?r=>r[2]:r=>r[2]-r[3];
    const line=kind==="win"?0:kind==="hcp"?(hs.rs[0][3]==="h"?-L:L):L;
    return {line,v:hs.rs.slice().sort((a,b)=>a[0]-b[0]).map(z=>[Math.round(vf(z[2])*10)/10,z[1]]),unit:kind==="win"||kind==="hcp"?"écart":"pts"}; };
  const add=(k,lab,pm,o,po,hs)=>{ if(!(o>1)||po==null||!onEQ(k.slice(0,3)==="tth"||k.slice(0,3)==="tta"?"tt":k.slice(0,3))) return; const f=Math.min(pm,po,hs?hs.f:1); out.push({eq:true,g,side:"h",p:{id:"EQ|"+g.id+"|"+k.replace(/[-\d.]+$/,""),n:lab,t:g.h},s:"EQ",t:i++,lab,f,fm:pm,fo:po,fh:hs?hs.f:null,hk:hs?hs.k:null,hn:hs?hs.n:null,k:hs?hs.k:0,n:hs?hs.n:ng,o,real:true,ch:mkCh(k,hs)}); };
  const two=(k,l1,l2,o1,o2,pm1,h1,h2)=>{const s=1/o1+1/o2; add(k,l1,pm1,o1,(1/o1)/s,h1); add(k,l2,1-pm1,o2,(1/o2)/s,h2);};
  if(est){ /* pas de cotes Winamax relevées pour ce match : lignes et cotes ESTIMÉES (probabilité centrale = moyenne modèle / fréquence, marge de 7 %) ; la proba retenue reste la plus basse des deux */
    const rd=x=>Math.round(x-0.5)+0.5, M=1.07;
    const pair=(k,l1,l2,pm1,h1,h2)=>{ const c1=h1?(pm1+h1.f)/2:pm1, c2=h2?((1-pm1)+h2.f)/2:1-pm1; const f1=Math.min(pm1,h1?h1.f:1), f2=Math.min(1-pm1,h2?h2.f:1);
      [[l1,c1,f1,h1,pm1],[l2,c2,f2,h2,1-pm1]].forEach(([lab,c,f,hs,pm])=>{ const o=1/(Math.min(.97,Math.max(.03,c))*M); if(o>1.02){ out.push({eq:true,est:true,g,side:"h",p:{id:"EQ|"+g.id+"|"+k.replace(/[-\d.]+$/,""),n:lab,t:g.h},s:"EQ",t:i++,lab:lab+" (estimé)",f,fm:pm,fo:null,fh:hs?hs.f:null,hk:hs?hs.k:null,hn:hs?hs.n:null,k:hs?hs.k:0,n:hs?hs.n:ng,o,real:false,ch:mkCh(k,hs)}); } }); };
    if(onEQ("win")) pair("win",AB[g.h]+" gagne",AB[g.a]+" gagne",PhiE(mg/sdm),hist(r=>r[2]>r[3]),hist(null,r=>r[2]>r[3]));
    if(onEQ("hcp")) [0,3,6,9].forEach(d=>{const l=rd(-mg)+d, L=String(l).replace(".",","); pair("hcp"+l,AB[g.h]+" "+(l>0?"+":"")+L,AB[g.a]+" "+(-l>0?"+":"")+String(-l).replace(".",","),PhiE((mg+l)/sdm),hist(x=>x[2]-x[3]+l>0),hist(null,x=>x[2]-x[3]-l>0));});
    if(onEQ("tot")) [-10,-5,0,5,10].forEach(d=>{const l=rd(e.tot)+d, L=String(l).replace(".",","); pair("tot"+l,"Match : plus de "+L,"Match : moins de "+L,1-PhiE((l-e.tot)/sdm),hist(x=>x[2]+x[3]>l,x=>x[2]+x[3]>l),hist(x=>x[2]+x[3]<l,x=>x[2]+x[3]<l));});
    if(onEQ("tt")) [-6,-3,0,3,6].forEach(d=>{const lh=rd(e.eh)+d, la=rd(e.ea)+d; pair("tth"+lh,AB[g.h]+" : plus de "+String(lh).replace(".",","),AB[g.h]+" : moins de "+String(lh).replace(".",","),1-PhiE((lh-e.eh)/(H.sd||10)),hist(x=>x[2]>lh),hist(x=>x[2]<lh)); pair("tta"+la,AB[g.a]+" : plus de "+String(la).replace(".",","),AB[g.a]+" : moins de "+String(la).replace(".",","),1-PhiE((la-e.ea)/(A.sd||10)),hist(null,x=>x[2]>la),hist(null,x=>x[2]<la));});
    out.forEach(x=>{EQL[exK(x.p.id,x.s,x.t)]=x.lab+" ("+AB[g.a]+"–"+AB[g.h]+")";}); return out;
  }
  if(T.res){const s=1/T.res.h+1/T.res.x+1/T.res.a; add("win",AB[g.h]+" gagne",PhiE(mg/sdm),T.res.h,(1/T.res.h)/s,hist(r=>r[2]>r[3])); add("win",AB[g.a]+" gagne",1-PhiE(mg/sdm),T.res.a,(1/T.res.a)/s,hist(null,r=>r[2]>r[3]));}
  else if(T.win) two("win",AB[g.h]+" gagne",AB[g.a]+" gagne",T.win.h,T.win.a,PhiE(mg/sdm),hist(r=>r[2]>r[3]),hist(null,r=>r[2]>r[3]));
  (T.hcp||[]).forEach(r=>two("hcp"+r.l,AB[g.h]+" "+(r.l>0?"+":"")+String(r.l).replace(".",","),AB[g.a]+" "+(-r.l>0?"+":"")+String(-r.l).replace(".",","),r.h,r.a,PhiE((mg+r.l)/sdm),hist(x=>x[2]-x[3]+r.l>0),hist(null,x=>x[2]-x[3]-r.l>0)));
  (T.tot||[]).forEach(r=>two("tot"+r.l,"Match : plus de "+String(r.l).replace(".",","),"Match : moins de "+String(r.l).replace(".",","),r.p,r.m,1-PhiE((r.l-e.tot)/sdm),hist(x=>x[2]+x[3]>r.l,x=>x[2]+x[3]>r.l),hist(x=>x[2]+x[3]<r.l,x=>x[2]+x[3]<r.l)));
  (T.tth||[]).forEach(r=>two("tth"+r.l,AB[g.h]+" : plus de "+String(r.l).replace(".",","),AB[g.h]+" : moins de "+String(r.l).replace(".",","),r.p,r.m,1-PhiE((r.l-e.eh)/(H.sd||10)),hist(x=>x[2]>r.l),hist(x=>x[2]<r.l)));
  (T.tta||[]).forEach(r=>two("tta"+r.l,AB[g.a]+" : plus de "+String(r.l).replace(".",","),AB[g.a]+" : moins de "+String(r.l).replace(".",","),r.p,r.m,1-PhiE((r.l-e.ea)/(A.sd||10)),hist(null,x=>x[2]>r.l),hist(null,x=>x[2]<r.l)));
  out.forEach(x=>{EQL[exK(x.p.id,x.s,x.t)]=x.lab+" ("+AB[g.a]+"–"+AB[g.h]+")";});
  return out;
}
let BASE=[]; /* paris « base » imposés dans tous les combinés */
const isBase=k=>(S.base||[]).includes(k);
function baseLegs(){
  const out=[];
  for(const k of (S.base||[])){
    const [pid,s,ts]=k.split("|"), t=+ts; let leg=null;
    for(const g of D.games){
      const tl2=teamLegs(g).find(x=>exK(x.p.id,x.s,x.t)===k); if(tl2){leg=tl2;break;}
      const p=PID[+pid]; if(!p||(g.h!==p.t&&g.a!==p.t)) continue;
      const side=g.h===p.t?"h":"a", rows=adjRows(p,side==="h"?g.a:g.h); if(!rows.length) break;
      const a=freq(rows,s,t), ro=realOdd(p.id,s,t,g);
      leg={p,g,side,s,t,f:a.f,f10:freq(rows.slice(-10),s,t).f,f5:freq(rows.slice(-5),s,t).f,k:a.k,n:rows.length,o:ro!=null?ro:estX(a.f,s,freq(rows.slice(-10),s,t).f),real:ro!=null,ou:ro!=null&&isOU(p.id,s,t,g)};
      const m=new Map(); rows.forEach(r=>m.set(r[0],sv(r,s)>=t)); leg.m=m; break;
    }
    if(leg){leg.base=true; out.push(leg);}
  }
  return out;
}
function comboSearch(games,K,T,W0){
  if(W0!=="int"&&W0!=="int100"){ /* point d'entrée : on fixe la base puis on cherche le reste */
    BASE=baseLegs(); const nb=BASE.length;
    try{
      if(!nb) return comboSearch(games,K,T,"int");
      const Bo=BASE.reduce((m,x)=>m*x.o,1);
      if((K!==99&&K<=nb)||Bo>=T) return comboSearch(games,0,T,"int");
      return comboSearch(games,K===99?99:K-nb,T,"int");
    } finally { BASE=[]; }
  }
  if(W0==="int100") W0=100; else W0=undefined;
  if(K===99){ /* « au mieux » : on essaie 1 à 10 paris, autant de joueurs qu'il faut, et on garde les combinés les plus sûrs */
    let all=[]; const Tb=T/BASE.reduce((m,x)=>m*x.o,1); const ks=Tb>30?[8,10,12,14,16,18,20]:Tb>12?[2,3,4,5,6,7,8,10,12,14]:[1,2,3,4,5,6,7,8,9,10];
    for(const k of ks){ if(S.nMatch&&k+BASE.length<S.nMatch) continue; if(S.nMatch&&S.maxPerG&&k+BASE.length>S.nMatch*S.maxPerG) continue; all=all.concat(comboSearch(games,k,T,"int100")); }
    all.sort((a,b)=>b.sm-a.sm||b.n-a.n); return all;
  }
  const Bo0=BASE.reduce((m,x)=>m*x.o,1), Tr=Math.max(1.01,T/Bo0), fl=calInv(Math.pow(1/(Tr*(1+S.marge)),1/Math.max(1,K))), legs=[]; const bk=new Set(BASE.map(x=>x.p.id+"|"+x.s));
  for(const g of games) for(const side of["h","a"]){
    const t=side==="h"?g.h:g.a;
    for(const p of (S.plyoff?[]:BYTEAM[t])){
      if(isOut(g,p.id)||p.av[0]<S.mpg) continue;
      const rows=adjRows(p,side==="h"?g.a:g.h); if(rows.length<S.minN) continue;
      const mine=[];
      for(const s of STATS){ if(!onT(s)) continue;
        let ok=[];
        for(const th of (realThr(p.id,s,g)||(S.onlyReal?[]:THR[s]))){const a=freq(rows,s,th); if(!a.k) break; const ro=realOdd(p.id,s,th,g); if(a.f>=Math.max(fl-(K>3?0.24:0.14),0.4)) ok.push({p,g,side,s,t:th,f:a.f,f10:freq(rows.slice(-10),s,th).f,f5:freq(rows.slice(-5),s,th).f,k:a.k,n:rows.length,o:ro!=null?ro:estX(a.f,s,freq(rows.slice(-10),s,th).f),real:ro!=null,ou:ro!=null&&isOU(p.id,s,th,g)});}
        ok.filter(x=>!isEx(x.p.id,x.s,x.t)&&x.o>=(S.lmin||1.02)&&(!S.lmax||x.o<=S.lmax)&&(!S.fmin||x.f>=S.fmin-1e-9)&&(!S.f10min||x.f10>=S.f10min-1e-9)&&(!S.f5min||x.f5>=S.f5min-1e-9)&&(!S.onlyReal||x.real)).slice(-2).forEach(x=>mine.push(x));
      }
      mine.sort((a,b)=>(Math.round(b.f*100)-(COMB.includes(b.s)&&!b.ou?0:3))-(Math.round(a.f*100)-(COMB.includes(a.s)&&!a.ou?0:3))); mine.slice(0,3).forEach(x=>legs.push(x));
    }
  }
  for(const g of games) teamLegs(g).filter(x=>!isEx(x.p.id,x.s,x.t)&&x.f>=Math.max(fl-(K>3?0.24:0.14),0.4)&&x.o>=(S.lmin||1.02)&&(!S.lmax||x.o<=S.lmax)&&(!S.fmin||x.f>=S.fmin-1e-9)).forEach(x=>legs.push(x));
  const pen=l=>COMB.includes(l.s)&&!l.ou?0:0.03; /* à égalité, les paris simples (combinables dans un même match) passent avant les performances */
  const lo=Math.log(Tr)/Math.max(1,K), sc=l=>Math.round(Math.abs(l.f-fl-0.03)*100)/100+pen(l)+0.001*Math.abs(Math.log(l.o)-lo);   /* f arrondie au point : les quasi-égalités se départagent par la cote visée */
  legs.sort((a,b)=>sc(a)-sc(b)); const NP=K>3?140:K===3?75:220, NE=K>3?30:K===3?12:25, pool=legs.filter(x=>!x.eq&&!bk.has(x.p.id+"|"+x.s)).slice(0,NP).concat(legs.filter(x=>x.eq&&!bk.has(x.p.id+"|"+x.s)).slice(0,NE));
  pool.forEach(l=>{if(l.eq) return; const m=new Map(); adjRows(l.p,l.side==="h"?l.g.a:l.g.h).forEach(r=>m.set(r[0],sv(r,l.s)>=l.t)); l.m=m;});
  const out=[], idx=[];
  const okPerf=sel=>sel.every(a=>(COMB.includes(a.s)&&!a.ou)||sel.every(b=>b===a||b.g.id!==a.g.id)); /* règle Winamax : une performance (pts+reb, pts+passes…) ne se combine pas avec un autre pari du même match */
  const stat=sel0=>{
    const sel=BASE.concat(sel0); if(!okPerf(sel)) return null;
    const gc={}; for(const x of sel){gc[x.g.id]=(gc[x.g.id]||0)+1; if(S.maxPerG&&gc[x.g.id]>S.maxPerG) return null;}
    const ng=Object.keys(gc).length; if(S.nMatch&&ng>S.nMatch) return null;
    // joueurs d'une même équipe : fréquence observée ensemble ; équipes différentes : produit (indépendance)
    const grp={}; sel.filter(x=>!x.eq).forEach(x=>(grp[x.p.t]=grp[x.p.t]||[]).push(x));
    let fj=1,lb=1,sm=1,nmin=1e9,corr=false,og=1; const eqs=sel.filter(x=>x.eq); eqs.forEach(x=>{fj*=x.f;lb*=x.f;sm*=x.f;nmin=Math.min(nmin,x.n||nmin);og*=x.o;});
    for(const t in grp){
      const q=grp[t]; let n=0,k=0;
      for(const d of q[0].m.keys()){ if(q.every(x=>x.m.has(d))){n++; if(q.every(x=>x.m.get(d)))k++;} }
      if(n<S.minN||!k) return null;
      fj*=k/n; lb*=wilson(k,n); sm*=(k+1)/(n+2); nmin=Math.min(nmin,n); if(q.length>1) corr=true; og*=(q.length===1?q[0].o:(S.onlyReal?q.reduce((m,x)=>m*x.o,1):est(k/n,n)));   /* cote = produit des cotes de chaque équipe */
    }
    return {legs:sel,n:nmin,fj,lb,sm,corr,og,eq:eqs.length>0,multi:Object.keys(grp).length>1,ng,prod:sel.reduce((a,x)=>a*x.o,1)};
  };
  const test=sel=>{
    if(new Set(BASE.concat(sel).map(x=>x.p.id+"|"+x.s)).size<sel.length+BASE.length) return;
    const r=stat(sel); if(!r) return; if(S.nMatch&&r.ng!==S.nMatch) return;
    const o=r.og; if(o<T||o>T*1.35) return;
    r.o=o; out.push(r);
  };
  if(K===0){ test([]); return out; }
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
          if(r.og>T*1.35) continue;      // trop de paris : cote déjà dépassée
          nx.push({sel,i:j,lb:r.lb,sm:r.sm,fj:r.fj,og:r.og});
        }
      }
      /* on garde les combinés dont la cote avance au bon rythme vers la cote visée, puis les plus solides */
      const tg=Math.log(Bo0)+Math.log(Tr*1.12)*step/K; nx.forEach(b=>{b.d=Math.round(Math.abs(Math.log(b.og)-tg)/0.06);});
      if(S.nMatch){const need=S.nMatch; nx.forEach(b=>{const n=new Set(BASE.concat(b.sel).map(x=>x.g.id)).size, left=K-step; b.d+=(n+left<need?99:0);});}
      nx.sort((a,b)=>a.d-b.d||b.sm-a.sm); beam=nx.slice(0,W); if(!beam.length) break;
    }
    beam.filter(b=>b.sel.length===K).forEach(b=>test(b.sel));
    out.sort((a,b)=>b.sm-a.sm||b.n-a.n); return out;
  }
  if(K===1){ pool.forEach(l=>test([l])); out.sort((a,b)=>b.sm-a.sm||b.n-a.n); return out; }
  for(let i=0;i<pool.length;i++) for(let j=i+1;j<pool.length;j++){
    if(K===2) test([pool[i],pool[j]]); else for(let l=j+1;l<pool.length;l++) test([pool[i],pool[j],pool[l]]);
  }
  out.sort((a,b)=>b.sm-a.sm||b.n-a.n); return out;
}
/* fréquence recalculée sur les matchs où les coéquipiers « Out » ce soir manquaient déjà (joueurs à plus de 15 min et 5 matchs cette saison) */
const _absc={};
function absMates(p,g){ if(!g) return [];
  const k=p.id+"|"+g.id; if(_absc[k]) return _absc[k];
  const L=absOfGame(g).filter(a=>a.s==="Out"&&a.id&&a.id!==p.id&&PID[a.id]&&PID[a.id].t===p.t).map(a=>PID[a.id]).filter(q=>q.av[0]>=15&&seasonRows(q).length>=5).sort((a,b)=>b.av[0]-a.av[0]);
  return _absc[k]=L;}
function absFreq(p,g,s,t){
  const L=absMates(p,g); if(!L.length) return null;
  const rows=seasonRows(p); let ids=L.map(q=>q.id), r=rows.filter(x=>absGroup(x,ids)==="ABS");
  if(r.length<3&&ids.length>1){ ids=[ids[0]]; r=rows.filter(x=>absGroup(x,ids)==="ABS"); }
  const k=r.filter(x=>sv(x,s)>=t).length;
  return {k,n:r.length,f:r.length?k/r.length:null,names:ids.map(id=>PID[id].n.split(" ").slice(-1)[0]).join(", ")};}
function absLine(x,cls){ if(x.eq) return ""; const a=absFreq(x.p,x.g,x.s,x.t); if(!a) return "";
  return ` <span class="absf${cls?" "+cls:""}">${a.n?fb(a.f):'<b class="muted">—</b>'} <span class="muted small">sans ${esc(a.names)} (${a.k}/${a.n})${a.n&&a.n<5?" · peu de matchs":""}</span></span>`;}
function absPanel(gs){ /* encadré : ajouter un absent de dernière minute ou annuler une absence */
  const gl=gs.filter(g=>g&&g.when); if(!gl.length) return "";
  const g0=gById(V.amg)&&gl.some(g=>g.id===V.amg)?gById(V.amg):gl[0];
  const pl=[g0.a,g0.h].flatMap(t=>BYTEAM[t].map(p=>({p,t})));
  const mine=MANU.map((x,i)=>({x,i})).filter(o=>gl.some(g=>g.id===o.x.gid)&&PID[o.x.id]);
  const off=absOfGame(g0).filter(a=>a.s==="Out"&&!a.man).map(a=>esc(a.p.split(" ").slice(-1)[0])).join(", ");
  return `<details class="card" ${mine.length||V.amo?"open":""}><summary><b>Absences de dernière minute</b> <span class="muted small">${mine.length?mine.length+" ajout"+(mine.length>1?"s":""):"ajoute un absent ou annule une absence"}</span></summary>
  <div class="ctl" style="margin-top:8px">${gl.length>1?`<label>Match<select id="am_g">${gl.map(g=>`<option value="${esc(g.id)}" ${g.id===g0.id?"selected":""}>${esc(AB[g.a])} – ${esc(AB[g.h])}</option>`).join("")}</select></label>`:""}
  <label>Joueur<select id="am_p">${pl.map(o=>`<option value="${o.p.id}">${esc(AB[o.t])} · ${esc(o.p.n)}${isOut(g0,o.p.id)?" (Out)":""}</option>`).join("")}</select></label>
  <label>Statut<select id="am_s"><option value="Out">Absent (Out)</option><option value="Questionable">Incertain</option><option value="Available">Joue finalement</option></select></label>
  <button class="mini" data-absadd="${esc(g0.id)}" style="align-self:end;min-height:40px">Ajouter</button></div>
  ${off?`<div class="small muted">Déjà « Out » d'après la mise à jour (${esc(AB[g0.a])} – ${esc(AB[g0.h])}) : ${off}</div>`:""}
  ${mine.length?`<div class="chips" style="margin-top:6px">${mine.map(o=>{const g=gById(o.x.gid); return `<button class="mini" data-absdel="${o.i}" title="Retirer">${esc(PID[o.x.id].n)} · ${o.x.s==="Out"?"absent":o.x.s==="Available"?"joue":"incertain"}${g?` <span class="muted">(${esc(AB[g.a])}–${esc(AB[g.h])})</span>`:""} ✕</button>`;}).join("")}</div>`:""}
  <div class="small muted" style="margin-top:6px">Pris en compte partout : un absent n'est plus proposé, et la fréquence « sans X » des coéquipiers est recalculée. Enregistré sur cet appareil uniquement.</div></details>`;}
function eqFreq(x){ /* paris d'équipe : les trois fréquences côte à côte, pour juger soi-même */
  const it=(v,lab)=>`<span class="eqf">${v==null?'<b class="muted">—</b>':fb(v)} <span class="muted small">${lab}</span></span>`;
  return `<span class="eqfs">${it(x.fh,"saison"+(x.hn?` (${x.hk}/${x.hn})`:""))}${it(x.fm,"modèle")}${it(x.fo,"Winamax")}</span><span class="muted small">Classé sur la plus basse : ${fp(x.f)}</span>`;
}
/* ---------- note de confiance A / B / C : un seul repère par pari, à partir de tous les signaux ---------- */
function gradeOf(x){ const W=[];
  if(x.eq){ if(x.fh!=null&&x.fh<.85) W.push("saison "+fp(x.fh)); if(x.fo!=null&&x.fo<.80) W.push("Winamax "+fp(x.fo)); if(x.fm!=null&&x.fm<.85) W.push("modèle "+fp(x.fm)); if(x.fh==null&&x.fo==null&&x.fm==null&&x.f<.85) W.push("fréquence "+fp(x.f)); }
  else{ if(x.f!=null&&x.f<.85) W.push("saison "+fp(x.f));
    /* 10 et 5 derniers : comptés sur les matchs réels, comme les petits graphiques */
    const R=x.p&&x.s?seasonRows(x.p).slice().sort((a,b)=>a[0]-b[0]):[]; const cnt=L=>L.filter(r=>sv(r,x.s)>=x.t).length;
    if(R.length>=10){ const k=cnt(R.slice(-10)); if(k<9) W.push(k+"/10 sur les 10 derniers"); } else if(x.f10!=null&&x.f10<.9) W.push(fp(x.f10)+" sur les 10 derniers");
    if(R.length>=5){ const k=cnt(R.slice(-5)); if(k<4) W.push(k+"/5 sur les 5 derniers"); } else if(x.f5!=null&&x.f5<.8) W.push(fp(x.f5)+" sur les 5 derniers");
    if(x.n!=null&&x.n<15) W.push("seulement "+x.n+" matchs");
    const g=x.g&&typeof x.g==="object"?x.g:(x.g?gById(x.g):null);
    if(g&&x.p){ const m=projMin(x.p,g); if(m&&m.proj-m.base<=-3) W.push("minutes en baisse"); const a=absOfGame(g).find(z=>z.id===x.p.id); if(a&&(a.s==="Questionable"||a.s==="Doubtful")) W.push("statut incertain"); } }
  return {g:W.length===0?"A":W.length===1?"B":"C",W}; }
const GRT={A:"Solide partout",B:"Un point faible",C:"Plusieurs points faibles"};
function gradeChip(x,full){ const r=gradeOf(x); return `<span class="grade g${r.g}" title="${GRT[r.g]}">${r.g}</span>${full&&r.W.length?` <span class="small muted gw">${r.g==="B"?"point faible":"points faibles"} : ${esc(r.W.join(" · "))}</span>`:""}`; }
function gradeSum(legs){ const c={A:0,B:0,C:0}; legs.forEach(x=>c[gradeOf(x).g]++); return ["A","B","C"].filter(k=>c[k]).map(k=>`<span class="grade g${k}">${k}</span>×${c[k]}`).join(" "); }
const GLEG=`<div class="vleg small muted"><b>Note de confiance</b> : <span class="grade gA">A</span> solide partout · <span class="grade gB">B</span> un point faible · <span class="grade gC">C</span> plusieurs. Points faibles comptés : saison sous 85 %, moins de 9/10 sur les 10 derniers, moins de 4/5 sur les 5 derniers, moins de 15 matchs, minutes prévues en baisse, statut incertain (paris d'équipe : saison ou modèle sous 85 %, Winamax sous 80 %). Le détail reste affiché sous chaque pari.</div>`;
/* ---------- combinés variés : pas 10 fois les mêmes paris ---------- */
function legKey(x){ return x.eq?("EQ|"+x.g.id+"|"+x.lab):(x.p.id+"|"+x.s+"|"+x.t); }
function diversify(C,N){ const out=[], use={}; const ks=C.map(c=>new Set(c.legs.map(legKey)));
  const shared=(a,b)=>{let n=0; a.forEach(k=>{if(b.has(k))n++;}); return n;};
  for(let pass=0;pass<2&&out.length<N;pass++) C.forEach((c,i)=>{ if(out.length>=N||out.includes(c)) return; const K=ks[i];
    if(pass===0){ if([...K].some(k=>(use[k]||0)>=3)) return; if(out.some(o=>{const KO=ks[C.indexOf(o)]; return shared(K,KO)>Math.floor((Math.min(K.size,KO.size)-1)/2);})) return; }
    else if(out.some(o=>{const KO=ks[C.indexOf(o)]; return shared(K,KO)>=Math.min(K.size,KO.size);})) return;
    out.push(c); K.forEach(k=>use[k]=(use[k]||0)+1); });
  return out; }
/* ---------- « Meilleurs paris du soir » : la liste courte des paris les plus fiables, on compose soi-même dans le panier ---------- */
function bestList(gs){ BBMIN=Math.max(S.lmin||0,S.blmin||1.10); let L; try{ L=betsFor(gs); } finally{ BBMIN=null; }
  const rk={A:0,B:1,C:2}; L.forEach(b=>{b._gr=gradeOf(b); b._lb=wilson(b.k,b.n);}); L.sort((x,y)=>rk[x._gr.g]-rk[y._gr.g]||Math.round(y._lb*50)-Math.round(x._lb*50)||y.o-x.o||y.f10-x.f10); L=L.slice(0,15);
  let h=`<div class="ctl"><label>Cote mini de chaque pari<select id="blmin">${[1.05,1.10,1.15,1.20,1.30,1.50].map(v=>`<option value="${v}" ${Math.abs((S.blmin||1.10)-v)<1e-9?"selected":""}>${f2(v)} et plus</option>`).join("")}</select></label></div>`;
  h+=cartSummary();
  if(L.some(b=>valInfo(b))) h+=VLEG; h+=GLEG;
  h+=L.length?L.map((b,i)=>betCard(b,i+1)).join(""):`<div class="empty">Aucun pari ne respecte ces critères. Baisse la cote mini ou les fréquences minimum.</div>`;
  return h+`<p class="muted small">Les 15 paris les plus fiables du soir, un par joueur (le seuil le plus régulier qui atteint la cote mini choisie), classés par note de confiance puis par fréquence basse. Touche « + Panier » pour composer ton combiné : le résumé en haut donne la cote et la fréquence d'ensemble en direct. Tous tes filtres (fréquences minimum, minutes, cotes Winamax / estimations) s'appliquent.</p>`; }
function cartSummary(){ return `<div id="csum">${cartSummaryIn()}</div>`; }
const refreshSum=()=>{const el=$("#csum"); if(el) el.innerHTML=cartSummaryIn();};
function cartSummaryIn(){ if(!CART.length) return `<div class="card small muted">Ton panier est vide : ajoute des paris avec « + Panier ».</div>`;
  const I=CART.map(legInfo); const grp={}; I.forEach(x=>{(grp[x.g||"none"]=grp[x.g||"none"]||[]).push(x);});
  let fj=1, nmin=99; for(const k in grp){ const J=grp[k]; const maps=J.map(x=>{const m=new Map(); seasonRows(x.p).forEach(r=>m.set(r[0],sv(r,x.l.s)>=x.l.t)); return m;});
    let n=0,kk=0; for(const d of maps[0].keys()){ if(maps.every(m=>m.has(d))){n++; if(maps.every(m=>m.get(d)))kk++;} } fj*=n?kk/n:0; nmin=Math.min(nmin,n); }
  const o=I.reduce((a,x)=>a*x.o,1), allR=I.every(x=>x.real);
  const legs=I.map(x=>({p:x.p,s:x.l.s,t:x.l.t,f:x.a.f,f10:freq(seasonRows(x.p).slice(-10),x.l.s,x.l.t).f,f5:freq(seasonRows(x.p).slice(-5),x.l.s,x.l.t).f,n:x.a.n,g:x.g}));
  return `<div class="card"><b>Ton panier</b> · ${I.length} pari${I.length>1?"s":""} · confiance ${gradeSum(legs)}
   <div class="big"><div class="oz"><b class="num">${f2(o)}</b><span>${allR?"cote (Winamax)":"cote (avec estimations)"}</span></div><div class="fz ${fcl(fj)}"><b class="num">${fp(fj)}</b><span>fréquence d'ensemble${nmin<12?` · ⚠ ${nmin} matchs en commun`:""}</span></div></div>
   <button class="add" data-gocart="1">Voir le panier →</button></div>`; }
function comboCard(c,rank){ const tracked=TRK.some(t=>t.sig===trkSig(c));
  const warn=[]; if(c.n<12) warn.push(`<b>Échantillon court</b> : ${c.n} matchs en commun`);
  const teams=c.legs.filter(x=>!x.eq).map(x=>x.p.t); if(new Set(teams).size<teams.length) warn.push("Joueurs de la <b>même équipe</b> : fréquence observée sur les matchs où ils ont tous joué");
  if(c.eq) warn.push((c.legs.some(x=>x.est)?"<b>Cote et ligne ESTIMÉES</b> pour au moins un pari d'équipe (pas de cote Winamax relevée pour ce match) : à vérifier sur Winamax. ":"")+"<b>Pari d'équipe</b> : probabilité = la plus prudente entre la fréquence réelle de la saison (scores des équipes, ajustés à l'adversaire, au rythme et au lieu), le modèle (points attendus) et la probabilité Winamax sans marge ; indépendance supposée avec les autres paris (approximation)");
  if(c.multi) warn.push("Équipes différentes : fréquence = produit des fréquences de chaque équipe (indépendance supposée)");
  return `<div class="card bet combo"><div class="rk num">${rank}</div><div>
   ${c.legs.map(x=>`<div class="leg${x.base?" isbase":""}${x.eq?" eqleg":""}"><div class="li">${gradeChip(x)} ${x.base?'<span class="btag">BASE</span> ':""}<label class="exc" title="Ne plus proposer ce pari"><input type="checkbox" data-sel="${exK(x.p.id,x.s,x.t)}" ${V.sel&&V.sel.includes(exK(x.p.id,x.s,x.t))?"checked":""}></label> ${x.eq?`<b>${esc(x.lab)}</b> <span class="muted">${esc(AB[x.g.a])} – ${esc(AB[x.g.h])}</span>`:`<b>${esc(x.p.n)}</b> <span class="muted">${esc(AB[x.p.t])}</span> · <b class="pari num">${tl(x.t,x.s)}</b>${x.ou?' <span class="muted small">(Plus/Moins)</span>':''}`} ${x.eq?eqFreq(x):fb(x.f)}${x.eq?'':` <span class="muted small">saison</span> ${fb(x.f10)} <span class="muted small">sur 10</span> ${fb(x.f5)} <span class="muted small">sur 5</span>${absLine(x)}`} <span class="muted small num">· cote <b>${f2(x.o)}</b>${x.real?" (Winamax)":""}</span>${valChip(x)}${(()=>{const r=gradeOf(x); return r.W.length?`<div class="small gw"><b>${r.g==="B"?"Point faible":"Points faibles"}</b> : ${esc(r.W.join(" · "))}</div>`:"";})()}${legNote(x)}<button class="bbtn${x.base?" on":""}" data-base="${esc(exK(x.p.id,x.s,x.t))}">${x.base?"✕ Retirer de la base":"📌 Mettre en base"}</button></div>${x.eq?eqChart(x):miniChart(x.p,x.s,x.t)}</div>`).join("")}
   <div class="small num" style="margin-top:3px">Confiance : ${gradeSum(c.legs)} · Ensemble : ${fb(c.fj)} · fourchette basse ${fb(c.lb)} · <span class="muted">${c.n} matchs min.</span> · <b>${c.ng||new Set(c.legs.map(x=>x.g.id)).size} rencontre${(c.ng||new Set(c.legs.map(x=>x.g.id)).size)>1?"s":""}</b> <span class="muted">(max ${Math.max(...Object.values(c.legs.reduce((m,x)=>(m[x.g.id]=(m[x.g.id]||0)+1,m),{})))} paris par match)</span></div></div>
   <div class="od num">${f2(c.o)}<small>${c.legs.every(x=>x.real)?(c.corr?"produit des cotes Winamax, à vérifier dans Mon match":"cote Winamax"):"cote estimée"}</small><button class="add" data-addc="${c.legs.filter(x=>!x.eq).map(x=>x.p.id+"|"+x.s+"|"+x.t).join(";")}">+ Panier</button><button class="add${tracked?" on":""}" ${tracked?"disabled":""} data-trk="${rank-1}" style="margin-top:6px">${tracked?"✓ Suivi":"✓ Valider pour le suivi"}</button></div>
   <div class="nt">${warn.join("<br>")}</div></div>`;
}
/* ---------- value : la cote Winamax comparée à la cote « juste » tirée des fréquences (indication, pas de tri) ---------- */
function valInfo(x){ if(!x||x.eq||!x.real||!(x.o>1)||x.n==null) return null; const n=x.n||0, fs=(x.f*n+1)/(n+2), f10=x.f10!=null?(x.f10*10+1)/12:fs, p=Math.min(fs,f10); return {p,j:1/p,v:p*x.o-1}; }
function valChip(x){ const z=valInfo(x); if(!z) return ""; const v=Math.round(z.v*100), c=v>=3?"up":v<=-3?"dn":"eq"; return `<div class="valc"><span class="vtag ${c}">Value ${v>0?"+":v<0?"−":""}${Math.abs(v)} %</span><div class="muted small num">Winamax ${f2(x.o)} · juste ${f2(z.j)}</div></div>`; }
const VLEG=`<div class="vleg small muted"><b>Value</b> = ce que Winamax paie en plus (vert) ou en moins (rouge) que la cote « juste » tirée de tes fréquences (la plus prudente entre saison et 10 derniers). Indication seulement, ne sert pas au tri. Sur les 3 premières soirées testées, les paris à forte value ont moins réussi qu'annoncé : à prendre avec recul.</div>`;
function betCard(b,rank){
  const g=b.g, tm=AB[b.side==="h"?g.h:g.a], mt=AB[g.a]+" – "+AB[g.h];
  return `<div class="card bet"><div class="rk num">${rank}</div><div><div class="nm"><label class="exc" title="Ne plus proposer ce pari"><input type="checkbox" data-sel="${exK(b.p.id,b.s,b.t)}" ${V.sel&&V.sel.includes(exK(b.p.id,b.s,b.t))?"checked":""}></label> ${gradeChip(b)} ${esc(b.p.n)} <span class="muted">${esc(tm)}</span></div>
  <div><b class="pari num">${tl(b.t,b.s)}</b> <span class="muted small">${esc(mt)}</span></div>
  <button class="bbtn${isBase(exK(b.p.id,b.s,b.t))?" on":""}" data-base="${esc(exK(b.p.id,b.s,b.t))}">${isBase(exK(b.p.id,b.s,b.t))?"✕ Retirer de la base":"📌 Mettre en base (combinés)"}</button>
  <div class="small num frow">${fb(b.f)} <span class="muted">saison (${b.k}/${b.n})</span> ${fb(b.f10)} <span class="muted">sur 10</span> ${fb(b.f5)} <span class="muted">sur 5</span>${absLine(b)}</div>${(()=>{const r=gradeOf(b); return r.W.length?`<div class="small gw"><b>${r.g==="B"?"Point faible":"Points faibles"}</b> : ${esc(r.W.join(" · "))}</div>`:"";})()}${valChip(b)}</div>
  <div class="od num">${f2(b.o)}<small>${b.real?"cote Winamax":"cote estimée"}</small><button class="add" data-add="${b.p.id}|${b.s}|${b.t}">+ Panier</button></div>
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

/* importance d'un joueur dans son équipe : place au classement des minutes / des points, part des points de l'équipe */
function impact(id){
  const p=PID[id]; if(!p) return null; const L=BYTEAM[p.t], av=p.av, T=TEAMS[p.t];
  const rk=k=>[...L].sort((x,y)=>y.av[k]-x.av[k]).findIndex(x=>x.id===id)+1;
  const rm=rk(0), niv=rm<=5?"titulaire":rm<=8?"rotation":"petit rôle";
  /* la stat où il pèse le plus dans son équipe : rang dans l'équipe, puis part du total de l'équipe */
  const S2=[[1,"marqueur","pts","PTS"],[2,"rebondeur","reb","REB"],[3,"passeur","passes","AST"]].map(([k,nom,u,c])=>{const tot=T.s&&T.s[c]?T.s[c][0]:null; return {nom,u,v:av[k],r:rk(k),part:tot?av[k]/tot:null};});
  S2.sort((x,y)=>x.r-y.r||(y.part||0)-(x.part||0));
  const best=S2.filter((x,n)=>n===0||x.r<=2).slice(0,2);
  return {t:p.t,rm,niv,av,best};
}
function absBlock(g,ab){
  if(!ab.length) return `<div class="line"><span class="muted small">Aucun absent déclaré dans le rapport</span></div>`;
  const by={}; ab.forEach(a=>{const im=impact(a.id); const t=im?im.t:-1; (by[t]=by[t]||[]).push({a,im});});
  return Object.keys(by).sort((x,y)=>(+x===g.a?-1:1)).map(t=>{
    const rows=by[t].sort((x,y)=>(y.im?y.im.av[0]:0)-(x.im?x.im.av[0]:0));
    return `<div class="line abt"><b>${+t>=0?esc(AB[+t]):"Équipe non identifiée"}</b> <span class="muted small">absents</span>${rows.map(({a,im})=>`<div class="abp"><span class="pill ${stTag(a.s)}" style="background:${STC[a.s]||""};color:#222">${esc(a.p)} · ${FR[a.s]||a.s}</span>${im?` <span class="small num imp"><b>${im.niv}</b> · ${f1(im.av[0])} min (${im.rm===1?"1<sup>er</sup>":im.rm+"<sup>e</sup>"}) · ${im.best.map(x=>`<b>${x.r===1?"1<sup>er</sup>":x.r+"<sup>e</sup>"} ${x.nom}</b> (${f1(x.v)} ${x.u}${x.part?", "+Math.round(x.part*100)+" % du total de l\'équipe":""})`).join(" · ")}</span>`:` <span class="muted small">peu de données (rôle limité)</span>`}</div>`).join("")}</div>`;
  }).join("");
}
/* effet des absences du soir : qui en profite d'habitude (moyennes sur les matchs où ces coéquipiers manquaient déjà, contre les matchs où ils étaient là) */
const IMPS=[["PTS",r=>r[5],3,"points"],["REB",r=>r[6],1.5,"rebonds"],["AST",r=>r[7],1.5,"passes"],["3PM",r=>r[8],0.7,"paniers à 3 pts"],["FGA",r=>r[9],2.5,"tirs tentés"],["MIN",r=>r[4],4,"minutes"]];
function impactTeam(g,t){
  const outs=absOfGame(g).filter(a=>a.s==="Out"&&a.id&&PID[a.id]&&PID[a.id].t===t).map(a=>PID[a.id]).filter(q=>q.av[0]>=15&&seasonRows(q).length>=5).sort((a,b)=>b.av[0]-a.av[0]);
  if(!outs.length) return null;
  const mean=(rows,f)=>rows.reduce((a,r)=>a+f(r),0)/rows.length, res=[];
  for(const q of BYTEAM[t]){ if(q.av[0]<15||isOut(g,q.id)||outs.includes(q)) continue;
    const rows=seasonRows(q); let ids=outs.map(o=>o.id), A=rows.filter(r=>absGroup(r,ids)==="ABS");
    if(A.length<3&&ids.length>1){ids=[ids[0]]; A=rows.filter(r=>absGroup(r,ids)==="ABS");}
    const P=rows.filter(r=>absGroup(r,ids)==="PRES"); if(A.length<3||P.length<3) continue;
    const up=[]; for(const [k,f,th,lab] of IMPS){const a=mean(A,f), b=mean(P,f); if(a-b>=th&&a>=b*1.15) up.push({k,lab,a,b,sc:(a-b)/th});}
    if(up.length) res.push({q,n:A.length,ids,up:up.sort((x,y)=>y.sc-x.sc).slice(0,3),sc:Math.max(...up.map(u=>u.sc))});
  }
  res.sort((x,y)=>y.sc-x.sc); return {outs,res:res.slice(0,4)};
}
function impactBlock(g){
  const out=[];
  for(const t of [g.a,g.h]){ const r=impactTeam(g,t); if(!r) continue;
    const nm=q=>esc(q.n.split(" ").slice(-1)[0]);
    if(!r.res.length){ out.push(`<div class="imp"><b>${esc(AB[t])}</b> sans ${r.outs.map(nm).join(", ")} : pas de joueur nettement au-dessus de ses moyennes habituelles dans ces cas-là.</div>`); continue; }
    out.push(`<div class="imp"><b>${esc(AB[t])}</b> sans ${r.outs.map(nm).join(", ")} : ${r.res.map(x=>`<b>${esc(x.q.n)}</b> ${x.up.map(u=>`${u.lab} ${f1(u.a)} au lieu de ${f1(u.b)}`).join(", ")} <span class="muted">(${x.n} match${x.n>1?"s":""}${x.ids.length<r.outs.length?" sans "+x.ids.map(id=>nm(PID[id])).join(", "):""})</span>`).join(" · ")}</div>`);
  }
  return out.length?`<div class="imps"><div class="small muted">Qui en profite d'habitude quand ils manquent :</div>${out.join("")}</div>`:"";
}

/* ---------- Bilan : estimations d'avant-match (calculées avec les seuls matchs joués avant) contre le résultat réel ---------- */
let _BL=null;
function bilanData(){ if(_BL) return _BL;
  const G=[], SUM={}, PG={};
  TEAMS.forEach((T,t)=>(T.tg||[]).forEach(r=>{ if(r[1]===1) G.push({d:r[0],h:t,a:r[4],ph:r[2],pa:r[3]}); }));
  PLY.forEach(p=>p.g.forEach(r=>{ if(r[3]!==0) return; const k=r[0]+"|"+r[1]; const z=SUM[k]||(SUM[k]={reb:0,ast:0,tpm:0}); z.reb+=r[6]; z.ast+=r[7]; z.tpm+=r[8]; (PG[k]=PG[k]||[]).push({p,r}); }));
  G.sort((x,y)=>y.d-x.d); return _BL={G,SUM,PG};
}
function bPrior(t,d){ const {SUM}=bilanData(); const rows=(TEAMS[t].tg||[]).filter(r=>r[0]<d); const n=rows.length; if(!n) return null;
  const m=f=>rows.reduce((a,r)=>a+f(r),0)/n, sf=(r,k)=>(SUM[r[0]+"|"+r[4]]||{})[k]||0, sa=(r,k)=>(SUM[r[0]+"|"+t]||{})[k]||0;
  return {n,pf:m(r=>r[2]),pa:m(r=>r[3]),rf:m(r=>sf(r,"reb")),ra:m(r=>sa(r,"reb")),af:m(r=>sf(r,"ast")),aa:m(r=>sa(r,"ast")),tf:m(r=>sf(r,"tpm")),ta:m(r=>sa(r,"tpm"))};}
const _bL={};
function bLeague(d){ if(_bL[d]) return _bL[d]; const {SUM}=bilanData(); let n=0,p=0,rb=0,as=0,tp=0;
  TEAMS.forEach((T,t)=>(T.tg||[]).forEach(r=>{ if(r[0]>=d) return; const z=SUM[r[0]+"|"+r[4]]||{}; n++; p+=r[2]; rb+=z.reb||0; as+=z.ast||0; tp+=z.tpm||0; }));
  return _bL[d]=n?{pts:p/n,reb:rb/n,ast:as/n,tpm:tp/n}:null;}

/* ---- absences d'un match passé et leur effet (uniquement avec les matchs joués avant) ---- */
const _bAb={};
function bPlayed(d,opp){ const {PG}=bilanData(); return new Set((PG[d+"|"+opp]||[]).map(o=>o.p.id)); }
function bTeamPrior(t,d){ return (TEAMS[t].tg||[]).filter(r=>r[0]<d).sort((a,b)=>a[0]-b[0]); }
function bAbsents(t,d,opp){ const k=t+"|"+d; if(_bAb[k]) return _bAb[k]; const {PG}=bilanData();
  const rows=bTeamPrior(t,d), app={}, mn={}, last=new Set();
  rows.forEach((r,i)=>(PG[r[0]+"|"+r[4]]||[]).forEach(({p,r:x})=>{ app[p.id]=(app[p.id]||0)+1; mn[p.id]=(mn[p.id]||0)+x[4]; if(i>=rows.length-5) last.add(p.id); }));
  const now=bPlayed(d,opp);
  const L=Object.keys(app).map(Number).filter(id=>app[id]>=5&&mn[id]/app[id]>=15&&last.has(id)&&!now.has(id)).sort((a,b)=>mn[b]/app[b]-mn[a]/app[a]);
  return _bAb[k]=L.map(id=>({id,min:mn[id]/app[id]}));}
function bSplit(rows,t,ids){ /* matchs de l'équipe t : avec tous ces joueurs absents / tous présents */
  const A=[],P=[]; for(const r of rows){ const pl=bPlayed(r[0],r[4]); const na=ids.filter(id=>!pl.has(id)).length; if(na===ids.length) A.push(r); else if(na===0) P.push(r); } return {A,P}; }
const bShr=n=>n/(n+20);   /* poids réglé sur la saison : au-delà, l'ajustement fait plus de bruit que de bien */
function bTeamEff(t,d,ids,f){ /* effet sur une stat d'équipe (f(row) -> valeur), rétréci selon le nombre de matchs */
  if(!ids.length) return 0; const rows=bTeamPrior(t,d); let sp=bSplit(rows,t,ids); if(sp.A.length<1&&ids.length>1) sp=bSplit(rows,t,[ids[0]]);
  if(!sp.A.length||sp.P.length<3) return 0; const m=L=>L.reduce((a,r)=>a+f(r),0)/L.length; return bShr(sp.A.length)*(m(sp.A)-m(sp.P)); }
function bEstimate(g){ const H=bPrior(g.h,g.d), A=bPrior(g.a,g.d), L=bLeague(g.d); if(!H||!A||!L||H.n<5||A.n<5) return null;
  const e={ph:H.pf+A.pa-L.pts, pa:A.pf+H.pa-L.pts, rh:H.rf+A.ra-L.reb, ra:A.rf+H.ra-L.reb, ah:H.af+A.aa-L.ast, aa:A.af+H.aa-L.ast, th:H.tf+A.ta-L.tpm, ta:A.tf+H.ta-L.tpm};
  if(S.bAbs===false) return e;
  const {SUM}=bilanData(), aH=bAbsents(g.h,g.d,g.a).map(x=>x.id), aA=bAbsents(g.a,g.d,g.h).map(x=>x.id);
  const of=(k)=>r=>k==="pts"?r[2]:((SUM[r[0]+"|"+r[4]]||{})[k]||0);           /* stat marquée par l'équipe */
  const df=(t,k)=>r=>k==="pts"?r[3]:((SUM[r[0]+"|"+t]||{})[k]||0);          /* stat concédée par l'équipe */
  const adj=(me,mine,opp,theirs,k)=>bTeamEff(me,g.d,mine,of(k))+bTeamEff(opp,g.d,theirs,df(opp,k));
  e.ph+=adj(g.h,aH,g.a,aA,"pts"); e.pa+=adj(g.a,aA,g.h,aH,"pts");
  e.rh+=adj(g.h,aH,g.a,aA,"reb"); e.ra+=adj(g.a,aA,g.h,aH,"reb");
  e.ah+=adj(g.h,aH,g.a,aA,"ast"); e.aa+=adj(g.a,aA,g.h,aH,"ast");
  e.th+=adj(g.h,aH,g.a,aA,"tpm"); e.ta+=adj(g.a,aA,g.h,aH,"tpm");
  e.absH=aH; e.absA=aA; return e;}
const dLab=d=>{const t=new Date(2026,0,1+d).toLocaleDateString("fr-FR",{weekday:"long",day:"numeric",month:"long"}); return t.charAt(0).toUpperCase()+t.slice(1);};
const BBASE={s:"saison",10:"10 derniers",5:"5 derniers"};
function bPlayerRows(g,opp,base,noAbs){ const {PG}=bilanData(); return (PG[g.d+"|"+opp]||[]).map(({p,r})=>{ const all=p.g.filter(x=>x[3]===0&&x[0]<g.d).sort((a,b)=>a[0]-b[0]); if(all.length<3) return null;
    const pr=base==="s"?all:all.slice(-(+base)); const m=(rows,i)=>rows.reduce((a,x)=>a+x[i],0)/rows.length; const e=[m(pr,5),m(pr,6),m(pr,7),m(pr,8)];
    if(S.bAbs!==false&&!noAbs){ const t=bTeamOf(g,opp), mates=bAbsents(t,g.d,opp).map(x=>x.id), them=bAbsents(opp,g.d,t).map(x=>x.id);
      /* coéquipiers absents : écart du joueur lui-même sur ses matchs sans eux */
      if(mates.length){ const tr=bTeamPrior(t,g.d).filter(r=>all.some(x=>x[0]===r[0])); let sp=bSplit(tr,t,mates); if(sp.A.length<1&&mates.length>1) sp=bSplit(tr,t,[mates[0]]);
        if(sp.A.length&&sp.P.length>=3){ const byD=new Map(all.map(x=>[x[0],x])), mm=(L,i)=>L.reduce((a,r)=>a+byD.get(r[0])[i],0)/L.length, w=bShr(sp.A.length); for(let i=0;i<4;i++) e[i]+=w*(mm(sp.A,5+i)-mm(sp.P,5+i)); } }
      /* adversaires absents : ce que l'adversaire concède en plus ou en moins sans eux, réparti selon la part du joueur dans son équipe */
      if(them.length){ const {SUM}=bilanData(), K=["pts","reb","ast","tpm"], T=bPrior(t,g.d);
        const tm=T?[T.pf,T.rf,T.af,T.tf]:null; if(tm) for(let i=0;i<4;i++){ const k=K[i], dlt=bTeamEff(opp,g.d,them,r=>k==="pts"?r[3]:((SUM[r[0]+"|"+opp]||{})[k]||0)); if(tm[i]>0) e[i]+=dlt*(m(all,5+i)/tm[i]); } } }
    return {p,r,n:pr.length,min:m(all,4),e:e.map(v=>Math.max(0,v))};}).filter(Boolean).sort((a,b)=>b.min-a.min).slice(0,6);}
function bTeamOf(g,opp){ return opp===g.h?g.a:g.h; }
function bPlayers(g,t,opp){ const L=bPlayerRows(g,opp,S.bBase||"s");
  if(!L.length) return "";
  const c=(real,est)=>{const d=real-est, cl=Math.abs(d)<Math.max(1,est*0.15)?"":d>0?"up":"dn"; return `<td class="num ${cl}"><b>${real}</b><span class="muted"> / ${f1(est)}</span></td>`;};
  return `<table class="btab"><thead><tr><td>${esc(AB[t])}</td><td>Pts</td><td>Reb</td><td>Pas</td><td>3 pts</td></tr></thead><tbody>${L.map(x=>`<tr><td class="pl">${esc(x.p.n)} <span class="muted small num">${x.r[4]} min</span></td>${c(x.r[5],x.e[0])}${c(x.r[6],x.e[1])}${c(x.r[7],x.e[2])}${c(x.r[8],x.e[3])}</tr>`).join("")}</tbody></table>`;}

/* ---------- suivi des combinés proposés (validés à la main) ---------- */
let TRK=[]; try{TRK=JSON.parse(localStorage.getItem("nba_suivi_prop")||"[]");}catch(e){}
const saveTrk=()=>{try{localStorage.setItem("nba_suivi_prop",JSON.stringify(TRK));}catch(e){}};
const trkSig=c=>c.legs.map(x=>x.eq?x.p.id+"|"+x.lab:x.p.id+"|"+x.s+"|"+x.t).sort().join(";");
function trkAdd(c){ const sig=trkSig(c); if(TRK.some(t=>t.sig===sig)) return;
  TRK.unshift({id:Date.now(),ts:new Date().toLocaleString("fr-FR"),sig,o:+c.o.toFixed(2),fj:+(c.fj||0).toFixed(3),
    src:c.legs.every(x=>x.real)?"w":c.legs.some(x=>x.real)?"m":"e",
    legs:c.legs.map(x=>x.eq?{eq:1,gid:x.g.id,h:x.g.h,a:x.g.a,lab:x.lab.replace(" (estimé)",""),o:+x.o.toFixed(2)}:{pid:x.p.id,n:x.p.n,s:x.s,t:x.t,gid:x.g.id,o:+x.o.toFixed(2),perf:COMB.includes(x.s)&&!x.ou?0:1})});
  saveTrk(); }
function eqResult(l){ const di=gidDay(l.gid), r=(TEAMS[l.h].tg||[]).find(x=>x[0]===di&&x[4]===l.a); if(!r) return {st:"P"};
  const ph=r[2], pa=r[3], A=AB[l.a], H=AB[l.h], lab=l.lab, n=v=>+String(v).replace(",","."); let m;
  if((m=lab.match(/^(\w+) gagne/))) return {st:(m[1]===H?ph>pa:pa>ph)?"W":"L"};
  if((m=lab.match(/^Match : (plus|moins) de ([\d,]+)/))) {const t=ph+pa, L=n(m[2]); return {st:(m[1]==="plus"?t>L:t<L)?"W":"L"};}
  if((m=lab.match(/^(\w+) : (plus|moins) de ([\d,]+)/))) {const t=m[1]===H?ph:pa, L=n(m[3]); return {st:(m[2]==="plus"?t>L:t<L)?"W":"L"};}
  if((m=lab.match(/^(\w+) ([+-]?[\d,]+)$/))) {const me=m[1]===H?ph:pa, ot=m[1]===H?pa:ph; return {st:me+n(m[2])>ot?"W":"L"};}
  return {st:"?"}; }
function trkResult(t){ const R=t.legs.map(l=>l.eq?eqResult(l):legResult(l)); const st=R.some(r=>r.st==="L")?"L":R.some(r=>r.st==="P"||r.st==="?")?"P":R.some(r=>r.st==="V")?"V":"W"; return {st,R}; }
function trkBlock(){
  if(!TRK.length) return `<div class="card"><b>Suivi des combinés proposés</b><div class="small muted" style="margin-top:4px">Dans Top safe, touche « ✓ Valider pour le suivi » sous les combinés dont les cotes te semblent justes. Leurs résultats s'afficheront ici, par tranche de cote, nombre de paris, type et source des cotes.</div></div>`;
  const D2=TRK.map(t=>({t,r:trkResult(t)})).filter(x=>x.r.st==="W"||x.r.st==="L");
  const row=(lab,L)=>{ if(!L.length) return ""; const w=L.filter(x=>x.r.st==="W").length, ann=L.reduce((a,x)=>a+(x.t.fj||0),0)/L.length, roi=L.reduce((a,x)=>a+(x.r.st==="W"?x.t.o-1:-1),0)/L.length;
    return `<tr><td>${lab}</td><td class="num">${L.length}</td><td class="num"><b>${fp(w/L.length)}</b></td><td class="num">${ann?fp(ann):"–"}</td><td class="num ${roi>=0?"up":"dn"}">${roi>=0?"+":""}${Math.round(roi*100)} %</td></tr>`;};
  const by=(f,groups)=>groups.map(([lab,test])=>row(lab,D2.filter(x=>test(f(x))))).join("");
  const typ=x=>x.t.legs.every(l=>l.eq)?"e":x.t.legs.some(l=>l.eq)?"m":"j";
  let h=`<div class="card"><b>Suivi des combinés proposés</b> <span class="muted small">(${TRK.length} validés, ${D2.length} terminés)</span>`;
  if(D2.length) h+=`<table class="btab"><thead><tr><td></td><td>Nb</td><td>Réussite</td><td>Annoncée</td><td>Rendement</td></tr></thead><tbody>
    ${row("<b>Tous</b>",D2)}
    <tr><td colspan="5" class="muted small">Par cote</td></tr>${by(x=>x.t.o,[["moins de 1,50",o=>o<1.5],["1,50 à 2",o=>o>=1.5&&o<2],["2 à 3",o=>o>=2&&o<3],["3 et plus",o=>o>=3]])}
    <tr><td colspan="5" class="muted small">Par nombre de paris</td></tr>${by(x=>x.t.legs.length,[["1 pari",n=>n===1],["2 paris",n=>n===2],["3 paris",n=>n===3],["4 paris et plus",n=>n>=4]])}
    <tr><td colspan="5" class="muted small">Par type</td></tr>${by(typ,[["joueurs",v=>v==="j"],["équipes",v=>v==="e"],["mixtes",v=>v==="m"]])}
    <tr><td colspan="5" class="muted small">Par source des cotes</td></tr>${by(x=>x.t.src,[["cotes Winamax",v=>v==="w"],["mixtes",v=>v==="m"],["estimées",v=>v==="e"]])}
  </tbody></table><div class="small muted">Annoncée = réussite que le site prévoyait (fréquence de l'ensemble). Rendement = gain moyen pour 1 € misé à la cote indiquée.</div>`;
  h+=`<details style="margin-top:6px"><summary class="small"><b>Liste des combinés suivis</b></summary>${TRK.map(t=>{const r=trkResult(t); return `<div class="svl ${r.st}" style="margin-top:6px"><b>${{W:"✅",L:"❌",P:"⏳",V:"↺"}[r.st]}</b> cote <b class="num">${f2(t.o)}</b> <span class="muted small">${esc(t.ts)}</span> <button class="mini" data-trkdel="${t.id}">Retirer</button><div class="small">${t.legs.map((l,i)=>`${{W:"✅",L:"❌",P:"⏳",V:"↺","?":"?"}[r.R[i].st]} ${l.eq?esc(l.lab):esc(l.n)+" "+tl(l.t,l.s)}`).join(" · ")}</div></div>`;}).join("")}</details></div>`;
  return h; }
function viewBilan(){
  const {G}=bilanData(); let h=`<h2>Bilan : estimations contre réalité</h2>`;
  if(!G.length) return h+`<div class="empty">Aucun match joué dans les données.</div>`;
  const days=[...new Set(G.map(g=>g.d))]; const d=days.includes(V.bday)?V.bday:days[0]; V.bday=d;
  const all=G.map(g=>({g,e:bEstimate(g)})).filter(x=>x.e), ok=x=>(x.e.ph>x.e.pa)===(x.g.ph>x.g.pa);
  const sm=L=>L.length?{n:L.length,w:L.filter(ok).length,mae:L.reduce((a,x)=>a+Math.abs((x.e.ph+x.e.pa)-(x.g.ph+x.g.pa)),0)/L.length,mp:L.reduce((a,x)=>a+Math.abs(x.e.ph-x.g.ph)+Math.abs(x.e.pa-x.g.pa),0)/(2*L.length)}:null;
  const day=all.filter(x=>x.g.d===d), S1=sm(day), S2=sm(all);
  const wasAbs=S.bAbs; S.bAbs=false; const all0=G.map(g=>({g,e:bEstimate(g)})).filter(x=>x.e), S0=sm(all0.filter(x=>x.g.d===d)), S0s=sm(all0); S.bAbs=wasAbs;
  h+=trkBlock();
  h+=`<div class="ctl"><label>Journée<select id="bday">${days.slice(0,40).map(x=>`<option value="${x}" ${x===d?"selected":""}>${esc(dLab(x))}</option>`).join("")}</select></label></div>`;
  const box=(lab,S)=>S?`<div class="card"><b>${lab}</b> <span class="muted small">(${S.n} match${S.n>1?"s":""})</span><div class="small num" style="margin-top:4px">Vainqueur annoncé juste : <b>${S.w}/${S.n}</b> (${fp(S.w/S.n)}) · Écart moyen sur le total du match : <b>${f1(S.mae)} pts</b> · sur les points d'une équipe : <b>${f1(S.mp)} pts</b></div></div>`:"";
  h+=`<div class="card"><label class="chk" style="display:flex;gap:8px;align-items:center"><input type="checkbox" id="babs" ${S.bAbs!==false?"checked":""}> <b>Tenir compte des absences du match</b></label><div class="small muted" style="margin-top:4px">Coéquipiers et adversaires qui jouent d'habitude (15 min et plus) mais n'ont pas joué ce soir-là. L'effet vient des matchs précédents où ils manquaient déjà, pondéré selon leur nombre.</div>${S.bAbs!==false&&S0&&S1?`<div class="small num" style="margin-top:4px">Avec / sans les absences — cette journée : vainqueur juste <b>${S1.w}</b> / ${S0.w}, écart sur les points d'une équipe <b>${f1(S1.mp)}</b> / ${f1(S0.mp)} · saison : vainqueur juste <b>${S2.w}</b> / ${S0s.w}, écart <b>${f1(S2.mp)}</b> / ${f1(S0s.mp)}.</div>`:""}</div>`;
  h+=`<div class="two">${box("Cette journée",S1)}${box("Depuis le début de la saison",S2)}</div>`;
  const bb=S.bBase||"s", err={};
  for(const k of ["s","10","5"]){ let n=0; const e=[0,0,0,0]; for(const g of G.filter(x=>x.d===d)) for(const opp of [g.h,g.a]) for(const x of bPlayerRows(g,opp,k)){ n++; for(let i=0;i<4;i++) e[i]+=Math.abs(x.r[5+i]-x.e[i]); } err[k]=n?e.map(v=>v/n):null; }
  const best=i=>["s","10","5"].filter(k=>err[k]).sort((a,b)=>err[a][i]-err[b][i])[0];
  h+=`<div class="card"><b>Joueurs : base de l'estimation</b><div class="seg" style="margin:6px 0">${["s","10","5"].map(k=>`<button data-bbase="${k}" class="${bb===k?"on":""}">${k==="s"?"Saison":k+" derniers"}</button>`).join("")}</div>
  ${err.s?`<table class="btab"><thead><tr><td><span class="muted small">écart moyen, cette journée</span></td><td>Pts</td><td>Reb</td><td>Pas</td><td>3 pts</td></tr></thead><tbody>${["s","10","5"].map(k=>`<tr><td>${k==="s"?"Saison":k+" derniers"}</td>${[0,1,2,3].map(i=>`<td class="num ${best(i)===k?"up":""}">${f1(err[k][i])}</td>`).join("")}</tr>`).join("")}</tbody></table><div class="small muted">Plus l'écart est petit, plus la base a été juste (en vert : la meilleure par stat).</div>`:""}</div>`;
  for(const g of G.filter(x=>x.d===d)){ const e=bEstimate(g), A=AB[g.a], H=AB[g.h];
    h+=`<div class="card bil"><div class="teams"><b>${esc(A)}</b> <span class="muted">à</span> <b>${esc(H)}</b> <span class="num" style="margin-left:auto"><b>${g.pa} – ${g.ph}</b></span></div>`;
    if(!e){ h+=`<div class="small muted">Pas assez de matchs joués avant (5 par équipe) pour une estimation.</div></div>`; continue; }
    const row=(lab,ea,ra,eh,rh)=>{const cc=(r,e)=>{const d=r-e; return `<td class="num ${Math.abs(d)<Math.max(1,e*0.05)?"":d>0?"up":"dn"}"><b>${r}</b><span class="muted"> / ${f1(e)}</span></td>`;}; return `<tr><td>${lab}</td>${cc(ra,ea)}${cc(rh,eh)}</tr>`;};
    const z=k=>{const {SUM}=bilanData(); return [(SUM[g.d+"|"+g.h]||{})[k]||0,(SUM[g.d+"|"+g.a]||{})[k]||0];}; const [rA,rH]=z("reb"),[aA,aH]=z("ast"),[tA,tH]=z("tpm");
    const fav=e.ph>=e.pa?H:A, win=g.ph>g.pa?H:A, good=fav===win;
    const nm=id=>esc(PID[id].n.replace(/\s+(Jr\.?|Sr\.?|II|III|IV)$/,"").split(" ").slice(-1)[0]);
    if(e.absA||e.absH) h+=`<div class="small muted">Absents : ${esc(A)} ${e.absA.length?e.absA.map(nm).join(", "):"aucun"} · ${esc(H)} ${e.absH.length?e.absH.map(nm).join(", "):"aucun"}</div>`;
    h+=`<table class="btab"><thead><tr><td><span class="muted small">réel / estimé</span></td><td>${esc(A)}</td><td>${esc(H)}</td></tr></thead><tbody>
      ${row("Points",e.pa,g.pa,e.ph,g.ph)}${row("Rebonds",e.ra,rA,e.rh,rH)}${row("Passes",e.aa,aA,e.ah,aH)}${row("Paniers à 3 pts",e.ta,tA,e.th,tH)}</tbody></table>
      <div class="small num" style="margin-top:4px">Total : <b>${g.ph+g.pa}</b> <span class="muted">/ ${f1(e.ph+e.pa)} estimé (${(g.ph+g.pa)-(e.ph+e.pa)>=0?"+":""}${f1((g.ph+g.pa)-(e.ph+e.pa))})</span> · Favori : <b>${esc(fav)}</b> de ${f1(Math.abs(e.ph-e.pa))} pts → ${good?'<b class="up">gagné</b>':'<b class="dn">perdu</b>'} (${esc(win)} de ${Math.abs(g.ph-g.pa)})</div>
      <details style="margin-top:6px" ${V.bopen?"open":""}><summary class="small"><b>Joueurs</b> : réel / moyenne ${esc(BBASE[S.bBase||"s"])} avant le match</summary>${bPlayers(g,g.a,g.h)}${bPlayers(g,g.h,g.a)}</details></div>`;
  }
  return h+`<p class="muted small">Estimations recalculées comme avant le match : uniquement avec les matchs joués avant ce jour-là (même méthode que la Soirée : attaque de l'équipe + défense adverse − moyenne de la ligue). Pour les joueurs, l'estimation est sa moyenne avant le match, sur la saison ou sur ses 10 ou 5 derniers matchs selon ton choix ; avec les absences, elle est corrigée par son propre écart sur ses matchs sans les coéquipiers absents, et par ce que l'adversaire concède sans ses absents (au prorata de la part du joueur dans les stats de son équipe). En vert : au-dessus de l'estimation, en rouge : en dessous.</p>`;
}

/* ---------- relevé des cotes : ce qui est déjà relevé et ce qui manque, par match ---------- */
const RSTAT=[["PTS","Points"],["REB","Rebonds"],["AST","Passes"],["3PM","3 pts"],["PR","Pts + reb"],["PA","Pts + passes"],["RA","Reb + passes"],["PRA","Pts + reb + passes"]];
function releveGame(g){
  const C=((window.NBA_COTES&&window.NBA_COTES.games)||{})[g.id];
  const exp=[g.a,g.h].flatMap(t=>BYTEAM[t].filter(p=>p.av[0]>=20&&!isOut(g,p.id)));
  if(!C) return {none:true,exp:exp.length};
  const pal={},ou={}; (C.p||[]).forEach(r=>{ if(r.length<5) (pal[r[1]]=pal[r[1]]||new Set()).add(r[0]); }); (C.u||[]).forEach(r=>(ou[r[1]]=ou[r[1]]||new Set()).add(r[0]));
  const st=RSTAT.map(([k,lab])=>{const P=pal[k]||new Set(), O=ou[k]||new Set(), have=exp.filter(p=>P.has(p.id)||O.has(p.id)), miss=exp.filter(p=>!P.has(p.id)&&!O.has(p.id)), ouOnly=exp.filter(p=>O.has(p.id)&&!P.has(p.id));
    return {k,lab,have:have.length,miss,ouOnly};});
  const T=C.T||{}; return {st,exp:exp.length,team:{win:!!(T.win||T.res),hcp:(T.hcp||[]).length,tot:(T.tot||[]).length,tt:(T.tth||[]).length+(T.tta||[]).length},maj:window.NBA_COTES.maj};
}
function releveBlock(){
  const G=D.games.filter(g=>g.when); if(!G.length) return "";
  const R=G.map(g=>({g,r:releveGame(g)})), full=R.filter(x=>!x.r.none&&x.r.st.every(s=>s.have>=x.r.exp*0.8)).length, any=R.filter(x=>!x.r.none).length;
  const nm=p=>esc(p.n.replace(/\s+(Jr\.?|Sr\.?|II|III|IV)$/,"").split(" ").slice(-1)[0]);
  let h=`<details class="card releve" ${V.relopen?"open":""}><summary><b>Relevé des cotes Winamax</b> <span class="muted small">${any}/${G.length} match${G.length>1?"s":""} relevé${any>1?"s":""}${any?` · ${full} complet${full>1?"s":""}`:""}</span></summary>`;
  for(const {g,r} of R){
    h+=`<div class="relg"><b>${esc(AB[g.a])} – ${esc(AB[g.h])}</b> <span class="muted small">${hhmm(g.when)}</span> `;
    if(r.none){ h+=`<span class="dn small"><b>aucune cote relevée</b></span> <span class="muted small">(${r.exp} joueurs à 20 min et plus)</span></div>`; continue; }
    const tm=r.team; h+=`<div class="small">Équipes : vainqueur ${tm.win?"✓":"✗"} · handicaps ${tm.hcp||"✗"} · totaux du match ${tm.tot||"✗"} · totaux d'équipe ${tm.tt||"✗"}</div>`;
    h+=`<table class="btab"><tbody>${r.st.map(x=>{const ok=x.have>=r.exp*0.8; return `<tr><td>${x.lab}</td><td class="num ${ok?"up":"dn"}"><b>${x.have}/${r.exp}</b></td><td class="small">${x.miss.length?`<span class="muted">manque :</span> ${x.miss.slice(0,6).map(nm).join(", ")}${x.miss.length>6?" +"+(x.miss.length-6):""}`:"complet"}${x.ouOnly.length?` <span class="muted">· Plus/Moins sans paliers : ${x.ouOnly.slice(0,4).map(nm).join(", ")}${x.ouOnly.length>4?"…":""}</span>`:""}</td></tr>`;}).join("")}</tbody></table></div>`;
  }
  h+=`<div class="small muted" style="margin-top:8px"><b>Méthode de capture conseillée</b> : dans chaque match, une rubrique après l'autre (Plus/Moins puis paliers), toujours en <b>vue grille</b> (icône des 4 carrés, pas le curseur), « Plus de sélections » <b>déplié</b>, et un défilement lent pour que chaque ligne apparaisse en entier. Commence par les rubriques en rouge ci-dessus. « Manque » liste les joueurs à 20 min et plus sans cote : Winamax ne les propose pas toujours, c'est à vérifier.</div></details>`;
  return h;
}

/* ---------- préréglages : remplissent les filtres d'un coup, tout reste modifiable ensuite ---------- */
const PRESETS={prudent:{lab:"Prudent",v:{cotemin:1.3,fmin:.85,f10min:.8,f5min:.8,mpg:25,lmin:null,lmax:null}},
  equilibre:{lab:"Équilibré",v:{cotemin:1.6,fmin:.75,f10min:.7,f5min:.6,mpg:22,lmin:null,lmax:null}},
  cote2:{lab:"Cote 2+",v:{cotemin:2.0,fmin:.7,f10min:.6,f5min:null,mpg:20,lmin:null,lmax:null}}};
const presetOn=k=>Object.entries(PRESETS[k].v).every(([f,v])=>(S[f]==null?null:S[f])===v);
function presetBar(){ return `<div class="seg" style="margin:4px 0 10px"><span class="muted small">Préréglages :</span>${Object.keys(PRESETS).map(k=>`<button data-preset="${k}" class="${presetOn(k)?"on":""}">${PRESETS[k].lab}</button>`).join("")}<button data-preset="raz">Réinitialiser les filtres</button></div><div class="small muted" style="margin:-6px 0 10px">Un préréglage remplit la cote recherchée, les fréquences minimum et les minutes ; tous les filtres restent modifiables ensuite.</div>`; }
/* ---------- accueil : les 3 meilleurs combinés du soir ---------- */
const _top3={};
function top3Block(){ const gs=D.games.filter(g=>g.when); if(!gs.length) return "";
  const key=JSON.stringify([S,MANU,(window.NBA_COTES||{}).maj,TRK.length]); let C=_top3[key]; if(!C){ for(const k in _top3) delete _top3[k]; C=_top3[key]=diversify(comboSearch(gs,99,S.cotemin),3); }
  V.lastC=C;
  if(!C.length) return `<div class="card"><b>Les 3 meilleurs combinés du soir</b><div class="small muted" style="margin-top:4px">${S.onlyReal?"Pas encore de cotes Winamax relevées pour ce soir : envoie-moi les vidéos, ou coche « Mes estimations » dans Top safe.":"Aucun combiné n'atteint la cote recherchée avec tes filtres actuels."}</div></div>`;
  return `<div class="top3"><div class="day">Les 3 meilleurs combinés du soir <span class="muted small">(cote ${f2(S.cotemin)} et plus, tes filtres de Top safe)</span></div>${C.map((c,i)=>comboCard(c,i+1)).join("")}<button class="add" data-gotop="1" style="margin:4px 0 14px">Voir tout le Top safe →</button></div>`;
}
function viewSoiree(){
  let h=`<h2>Matchs à venir</h2>`;
  if(!D.games.length) return h+`<div class="empty">Aucun match à venir dans les données. Relancez ACTUALISER.bat.</div>`;
  h+=releveBlock(); h+=top3Block();
  let cur="";
  for(const g of D.games){
    const dl=dayLabel(g.when); if(dl!==cur){cur=dl;h+=`<div class="day">${esc(dl)}</div>`;}
    const H=TEAMS[g.h], A=TEAMS[g.a], e=expect(g), ab=absOfGame(g).filter(a=>a.s==="Out"||a.s==="Doubtful"||a.s==="Questionable");
    h+=`<button class="card game" data-g="${esc(g.id)}"><div class="teams"><span>${esc(AB[g.a])}</span><span class="at">à</span><span>${esc(AB[g.h])}</span><span class="when num">${hhmm(g.when)}</span></div>
    <div class="rec num">${esc(A.n)} ${A.w!=null?`(${A.w}–${A.l})`:""} · ${esc(H.n)} ${H.w!=null?`(${H.w}–${H.l})`:""}</div>
    ${e?`<div class="line num chipsrow"><span class="kc tot"><small>Total</small><b>${Math.round(e.tot)}</b><i>${Math.round(e.lo)}–${Math.round(e.hi)}</i></span><span class="kc fav ${Math.abs(e.eh-e.ea)>=12?"big":""}"><small>Favori</small><b>${e.eh>=e.ea?esc(AB[g.h]):esc(AB[g.a])}</b><i>+${f1(Math.abs(e.eh-e.ea))}</i></span><span class="kc"><small>Rythme</small><b>${f1(e.pace)}</b><i>poss.</i></span></div>`:""}
    ${absBlock(g,ab)}${impactBlock(g)}</div></button>`;
  }
  return h+`<p class="muted small">Estimations tirées des moyennes d'équipe (saison). Total = fourchette ± un écart-type. « Qui en profite » : moyennes du joueur sur les matchs de la saison où les coéquipiers absents ce soir (Out, plus de 15 min de moyenne) manquaient déjà, comparées aux matchs où ils jouaient ; seules les hausses nettes sont affichées (au moins +3 points, +1,5 rebond ou passe, +0,7 panier à 3 pts, +2,5 tirs ou +4 minutes, et +15 %). Petits échantillons : à prendre comme une tendance. Touchez un match pour l'analyse.</p>`;
}

function basePanel(){
  const b=S.base||[]; if(!b.length) return `<div class="typebox"><b>Paris en base</b><div class="small muted" style="margin-top:4px">Touche « 📌 Mettre en base » sous un pari : il sera dans tous les combinés proposés, et la recherche complète avec d'autres paris jusqu'à ta cote.</div></div>`;
  const lab=k=>{if(EQL[k]) return EQL[k]; const [pid,st,t]=k.split("|"); const q=PID[+pid]; return (q?q.n:pid)+" · "+tl(+t,st);};
  return `<div class="typebox base"><b>Paris en base</b> <span class="muted small">(${b.length}) : dans tous les combinés</span>
  <div class="chips" style="margin-top:8px">${b.map(k=>`<button class="mini" data-base="${esc(k)}">✕ ${esc(lab(k))}</button>`).join("")}<button class="mini" data-baseall="1">Tout retirer</button></div></div>`;
}
function exclPanel(){
  const ex=S.excl||[], n=(V.sel||[]).length;
  const lab=k=>{if(EQL[k]) return EQL[k]; const [pid,st,t]=k.split("|"); const q=PID[+pid]; return (q?q.n:pid)+" · "+tl(+t,st);};
  return `<div class="typebox"><b>Paris à ne plus proposer</b> ${ex.length?`<span class="muted small">(${ex.length})</span>`:""}
  <div class="small muted" style="margin:4px 0">Coche la case à côté d'un pari, puis lance la recherche : il ne sera plus proposé. Utile pour chercher une cote plus haute sans retomber sur les paris déjà joués.</div>
  <button class="mini" data-exgo="1" ${n?"":"disabled"}>Exclure les ${n} pari${n>1?"s":""} coché${n>1?"s":""} et relancer</button>
  ${ex.length?`<div class="chips" style="margin-top:8px">${ex.map(k=>`<button class="mini" data-unex="${esc(k)}">✕ ${esc(lab(k))}</button>`).join("")}<button class="mini" data-exall="1">Tout réactiver</button></div>`:""}</div>`;
}
function noRealNote(gs){const C=(window.NBA_COTES&&window.NBA_COTES.games)||{}; const m=gs.filter(g=>!C[g.id]); return S.onlyReal&&m.length?`<div class="warn"><b>Cotes Winamax uniquement</b> : pas encore de cotes relevées pour ${m.map(g=>esc(AB[g.a])+" – "+esc(AB[g.h])).join(", ")}, ${m.length>1?"ces matchs ne sont":"ce match n'est"} donc pas proposé${m.length>1?"s":""}. Envoie une vidéo Winamax, ou coche « Mes estimations » pour les voir.</div>`:"";}
function betCtl(){return `<div class="oddsrc"><span class="muted small">Cotes utilisées :</span><label class="chk"><input type="checkbox" id="oreal" ${S.useReal?"checked":""}> Cotes Winamax</label><label class="chk"><input type="checkbox" id="oest" ${S.useEst?"checked":""}> Mes estimations</label><span class="muted small">${S.onlyReal?"Seuls les paris avec une cote Winamax relevée sont proposés.":S.onlyEst?"Toutes les cotes sont estimées, même là où une cote Winamax existe.":"Cote Winamax quand elle existe, sinon estimation."}</span></div>
  <label>Cote min par sélection<input type="number" id="lmin" step="0.05" min="1" placeholder="aucune" value="${S.lmin||""}"></label>
  <label>Cote max par sélection<input type="number" id="lmax" step="0.05" min="1" placeholder="aucune" value="${S.lmax||""}"></label>
  <label>Fréquence min par pari<select id="fmin"><option value="0">Aucune</option>${[50,60,70,75,80,85,90,95].map(x=>`<option value="${x}" ${Math.round((S.fmin||0)*100)===x?"selected":""}>${x} % et plus</option>`).join("")}</select></label>
  <label>Fréquence min sur les 5 derniers<select id="f5min"><option value="0">Aucune</option>${[60,80,100].map(x=>`<option value="${x}" ${Math.round((S.f5min||0)*100)===x?"selected":""}>${x} % et plus (${x/20}/5)</option>`).join("")}</select></label>
  <label>Fréquence min sur les 10 derniers<select id="f10min"><option value="0">Aucune</option>${[50,60,70,75,80,85,90,95].map(x=>`<option value="${x}" ${Math.round((S.f10min||0)*100)===x?"selected":""}>${x} % et plus</option>`).join("")}</select></label>
  <label>Matchs minimum<input type="number" id="mn" step="1" min="0" value="${S.minN}"></label>
  <label>Minutes moyennes min (joueurs)<input type="number" id="mpg" step="1" min="0" max="48" value="${S.mpg}"></label>`;}
function viewTop(){ $("#view").classList.remove("chS");
  const K=V.topK||99;
  let h=`<h2>Mon top « safe »</h2>
  <div class="ctl"><label>Cote recherchée${K>1?" (totale)":" (minimum)"}<input type="number" id="cm" step="0.05" min="1.01" value="${S.cotemin}"></label>
  <label>Type de pari<select id="kind"><option value="99" ${K===99?"selected":""}>Au mieux (le plus sûr : 1 à 10 paris, autant de joueurs que nécessaire)</option>${[1,2,3,4,5,6,7,8,9,10].map(k=>`<option value="${k}" ${K===k?"selected":""}>${k===1?"Simple (1 joueur)":"Combiné de "+k+" paris"}</option>`).join("")}</select></label><div class="sub" style="margin:-4px 0 8px">Règle Winamax : dans un même match, une performance (pts+reb, pts+passes…) ne se combine avec aucun autre pari. Elle peut figurer dans un combiné si elle est le seul pari de son match. Un pari Plus/Moins sur les points, rebonds, passes ou 3 points est proposé, mais seul pari de son match dans un combiné (comme une performance) ; les paliers « Plus de x,5 » se combinent entre eux.</div>
  <label>Nombre de matchs différents<select id="nmatch"><option value="0">Libre</option>${[1,2,3,4,5,6,7,8,9,10].map(k=>`<option value="${k}" ${S.nMatch===k?"selected":""}>${k} match${k>1?"s":""}</option>`).join("")}</select></label>
  <label>Paris max issus d'un même match<select id="maxperg"><option value="0">Libre</option>${[1,2,3,4,5,6].map(k=>`<option value="${k}" ${S.maxPerG===k?"selected":""}>${k} pari${k>1?"s":""} max</option>`).join("")}</select></label>
  ${betCtl()}
  <label>Périmètre<select id="scope"><option value="all">Toute la soirée</option>${D.games.map(g=>`<option value="${esc(g.id)}" ${V.topScope===g.id?"selected":""}>${esc(AB[g.a])} – ${esc(AB[g.h])} (${hhmm(g.when)})</option>`).join("")}</select></label></div>`;
  const gs=(V.topScope&&V.topScope!=="all")?D.games.filter(g=>g.id===V.topScope):D.games;
  const N=(V.topScope&&V.topScope!=="all")?10:15;
  const modeBar=`<div class="seg" role="group" aria-label="Mode" style="margin:0 0 10px"><button data-tmode="combo" class="${S.topMode!=="list"?"on":""}">Combinés proposés</button><button data-tmode="list" class="${S.topMode==="list"?"on":""}">Meilleurs paris (je compose)</button></div>`;
  h=h.replace('<div class="ctl"><label>Cote recherchée',modeBar+presetBar()+'<div class="ctl"><label>Cote recherchée');
  h+=typeChips(); h+=basePanel(); h+=absPanel(gs); h+=exclPanel(); h+=noRealNote(gs); h+=`<div class="seg"><span class="muted small">Graphiques :</span>${[["5","5 derniers"],["10","10 derniers"],["s","Saison"]].map(([k,l])=>`<button data-ch="${k}" class="${(S.chM||(S.chS?"s":"10"))===k?"on":""}">${l}</button>`).join("")}</div>`; h+=S.onlyReal?"":disc;
  if(S.topMode==="list") return h+bestList(gs);
  if(K===1){
    const L=betsFor(gs).slice(0,N);
    if(L.some(b=>valInfo(b))) h+=VLEG; h+=L.length?L.map((b,i)=>betCard(b,i+1)).join(""):`<div class="empty">Aucun pari ne respecte ces critères. Baissez la cote cherchée ou le nombre de matchs.</div>`;
    return h+`<p class="muted small">Un seul pari par joueur : le seuil le plus régulier dont la cote estimée atteint ta cote. Les joueurs « Out » et ceux qui jouent moins de ${S.mpg} min en moyenne sont exclus (réglable).</p>`;
  }
  if(gs.length>1) h+=`<div class="warn">Combiné sur <b>plusieurs matchs</b> : on peut mélanger des paris de matchs différents, et plusieurs paris d'un même joueur (ex. points + rebonds). Les paris de matchs ou d'équipes différents sont supposés indépendants.</div>`;
  if(K!==99&&K>1&&S.nMatch){const nb=baseLegs().length, tot=K+0*nb;
    if(tot<S.nMatch||(S.maxPerG&&tot>S.nMatch*S.maxPerG)) return h+`<div class="empty">Réglages incompatibles : un combiné de ${K} paris ne peut pas couvrir ${S.nMatch} match${S.nMatch>1?"s":""} différent${S.nMatch>1?"s":""}${S.maxPerG?` avec ${S.maxPerG} pari${S.maxPerG>1?"s":""} max par match`:""}. Change le type de pari ou ces réglages.</div>`;}
  if(gs.length<(S.nMatch||0)) return h+`<div class="empty">Le périmètre choisi ne contient que ${gs.length} match${gs.length>1?"s":""} : impossible d'en combiner ${S.nMatch}. Choisis « Toute la soirée » ou baisse le nombre de matchs.</div>`;
  const C=diversify(comboSearch(gs,K,S.cotemin),10); V.lastC=C; if(C.length) h+=GLEG; if(C.some(c=>c.legs.some(l=>valInfo(l)))) h+=VLEG;
  h+=C.length?C.map((c,i)=>comboCard(c,i+1)).join(""):`<div class="empty">Aucun combiné ${K===99?"":"de "+K+" paris "}n'atteint cette cote avec assez de matchs en commun (${S.minN} minimum)${S.nMatch||S.maxPerG?` en respectant ${S.nMatch?S.nMatch+" match"+(S.nMatch>1?"s":"")+" différent"+(S.nMatch>1?"s":""):""}${S.nMatch&&S.maxPerG?" et ":""}${S.maxPerG?S.maxPerG+" pari"+(S.maxPerG>1?"s":"")+" max par match":""}`:""}. Essaie une cote plus basse, un périmètre plus large${S.nMatch||S.maxPerG?", d'autres réglages de matchs":""} ou moins de matchs minimum.</div>`;
  return h+`<p class="muted small">Classement par fréquence basse (intervalle de confiance). Pour des joueurs de la même équipe, c'est la réussite simultanée observée sur les matchs de la saison où tous ont joué ; pour des équipes différentes, le produit des fréquences, pour ne pas favoriser les petits échantillons. Cote estimée = calibrée sur des cotes Winamax réelles à partir de la fréquence observée, comprise entre ta cote et ×1,35. Un combiné reste bien plus risqué que chaque pari seul.</p>`+LEG;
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
  return BYTEAM[t].filter(p=>!isOut(g,p.id)).slice(0,8).map(p=>{const r=seasonRows(p), l=r.slice(-10), l5=r.slice(-5); return {p,ms:mean(r,s),m10:mean(l,s),m5:mean(l5,s),fs:freq(r,s,th),f10:freq(l,s,th),f5:freq(l5,s,th)};});
}
function mirror(g){
  const s=V.ms||"PTS", T=THR[s]; let th=V.mt; if(th==null||!T.includes(th)) th=T[Math.min(T.length-1,Math.floor(T.length/3))];
  const A=top8(g.a,g,s,th), H=top8(g.h,g,s,th), n=Math.max(A.length,H.length);
  const cell=x=>x?`<td class="pl"><b>${esc(x.p.n)}</b><span class="small num"><br>Moy. ${f1(x.ms)} saison · ${f1(x.m10)} sur 10 · ${f1(x.m5)} sur 5<br>${tl(th,s)} : ${fb(x.fs.f)} saison · ${fb(x.f10.f)} sur 10 · ${fb(x.f5.f)} sur 5</span></td>`:`<td class="pl"></td>`;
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
<b>Value</b> cote Winamax comparée à la cote « juste » (1 ÷ fréquence la plus prudente entre saison et 10 derniers) : vert = Winamax paie plus, rouge = moins. Indication seulement, pas de tri<br>
<b>Out</b> absent · <b>Très incertain</b> (Doubtful) · <b>Incertain</b> (Questionable) · <b>Probable</b><br>
<b>sans X (k/n)</b> fréquence du joueur sur les seuls matchs de la saison où ses coéquipiers absents ce soir (« Out », plus de 15 min de moyenne) manquaient déjà ; si l'échantillon est trop petit avec tous, seul le plus important est gardé ; indicative, elle ne sert pas au classement<br>
<b>Paris d'équipe, 3 fréquences</b> — <b>saison</b> : part des matchs de la saison où le pari aurait gagné, chaque match étant corrigé selon l'adversaire du soir, le rythme et le lieu (réussites/matchs entre parenthèses) · <b>modèle</b> : probabilité calculée à partir du score prévu des deux équipes · <b>Winamax</b> : probabilité que donne la cote Winamax une fois sa marge retirée (— si pas de cote relevée). Le site classe les paris sur la plus basse des trois, par prudence.<br>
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
  h+=absPanel([g]);
  const L=betsFor([g]).slice(0,10);
  h+=`<div><h3>Top 10 des paris du match</h3><div class="ctl"><label>Cote min (estimée)<input type="number" id="cm" step="0.05" min="1.01" value="${S.cotemin}"></label>${betCtl()}</div>${typeChips()}${noRealNote([g])}${S.onlyReal?"":disc}${L.length?L.map((b,i)=>betCard(b,i+1)).join(""):`<div class="empty">Aucun pari avec ces critères.</div>`}</div></div>`;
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
    const rows=seasonRows(p), n=rows.length; if(n<T.minN||p.av[0]<S.mpg) continue;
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
  <label>Matchs minimum<input type="number" id="td_n" min="0" step="1" value="${T.minN}"></label></div>
  <div class="warn">Un joueur n'apparaît que si sa fréquence atteint le minimum sur les <b>deux</b> périodes. Classement et cote sur la moyenne des deux périodes. ${T.mode==="N"?(night.length?`Équipes des ${night.length} match${night.length>1?"s":""} du ${esc(dayLabel(night[0].when).toLowerCase())}.`:"Aucun match à venir."):"Toutes les équipes."} Seuls les joueurs à ${S.mpg} min de moyenne ou plus sont listés (réglable), pour ne pas proposer de paris absents des sites. Fréquences historiques, pas des probabilités ; aucune absence prise en compte.</div>`;
  if(!out.length) return h+`<div class="empty">Aucun joueur ne remplit ces critères. Baisse la fréquence minimum ou change le seuil.</div>`+LEG;
  const nTop=T.more?100:40, L=out.slice(0,nTop);
  const trend=(a,b)=>a.f-b.f>=0.1?"↑ en hausse":a.f-b.f<=-0.1?"↓ en baisse":"→ stable";
  h+=`<div class="card" style="padding:6px"><table class="cmp tend"><thead><tr><td class="l">#</td><td class="pl l">Joueur</td><td class="v small">P1</td><td class="v small">P2</td><td class="v small">${T.mode==="N"?"Lieu du soir":"DOM | EXT"}</td><td class="v small">Cote</td></tr></thead><tbody>`+
   L.map((o,i)=>`<tr><td class="l num">${i+1}</td><td class="pl"><b>${esc(o.p.n)}</b> <span class="muted small">${esc(AB[o.p.t])}${T.mode==="N"?" · vs "+esc(AB[o.opp]):""}</span><br><span class="small muted">${trend(o.a,o.b)}</span></td>
   <td class="v num">${fb(o.a.f)}<br><span class="small muted">${o.a.k}/${o.a.n}</span></td><td class="v num">${fb(o.b.f)}<br><span class="small muted">${o.b.k}/${o.b.n}</span></td>
   <td class="v num small">${T.mode==="N"?`<b>${o.home?"DOM":"EXT"}</b><br>${o.w.n?fp(o.w.f)+" ("+o.w.k+"/"+o.w.n+")":"–"}`:`${o.d.n?fp(o.d.f):"–"} | ${o.e.n?fp(o.e.f):"–"}`}</td>
   <td class="v num"><b>${f2(o.cote)}</b></td></tr>`).join("")+`</tbody></table></div>`;
  if(out.length>40&&!T.more) h+=`<button class="gear more" data-tdmore="1">+ Afficher les ${Math.min(60,out.length-40)} suivants</button>`; else if(T.more&&out.length>40) h+=`<button class="gear more" data-tdmore="0">− Replier (top 40)</button>`;
  h+=`<p class="muted small">${out.length} joueur${out.length>1?"s":""} retenu${out.length>1?"s":""}. Cote estimée = calage sur de vraies cotes Winamax appliqué à la moyenne des deux fréquences (écart typique ≈ 25 %, bien plus sur les seuils rares ; ce n'est pas la cote d'un bookmaker).</p>`+LEG;
  return h;
}

function legInfo(l){
  const p=PID[l.pid], rows=seasonRows(p), a=freq(rows,l.s,l.t), nx=nextOpp(p), eo=estX(a.f,l.s,freq(rows.slice(-10),l.s,l.t).f), ro=l.o>1?null:realOdd(p.id,l.s,l.t,nx&&nx.g), real=l.o>1||ro!=null;
  return {l,p,a,o:l.o>1?l.o:ro!=null?ro:eo,eo,real,fo:fair(a.f),g:nx?nx.g.id:null,m:nx?AB[nx.g.a]+" – "+AB[nx.g.h]:"pas de match prévu"};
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
  <div class="big"><div class="oz"><b class="num">${f2(prodO)}</b><span>${allReal?"produit des cotes saisies":anyReal?"produit (cotes saisies et estimées)":"produit des cotes estimées"}</span></div><div class="oz"><b class="num">${oj?f2(oj):"–"}</b><span>estimée d'après les matchs observés (${k}/${n})</span></div><div class="fz ${fcl(indep)}"><b class="num">${fp(indep)}</b><span>fréquence si indépendants</span></div><div class="fz ${fcl(fj)}"><b class="num">${fj==null?"–":fp(fj)}</b><span>fréquence observée ensemble</span></div></div>
  <label class="small muted" style="display:block;margin-top:8px">Cote du combiné affichée par le bookmaker (« Mon match », optionnel)<input class="lo" data-bk="${esc(key)}" inputmode="decimal" placeholder="ex. ${f2(prodO)}" value="${bk?String(bk).replace(".",","):""}"></label>
  <div class="small" style="margin-top:8px">Gain potentiel pour <b class="num">${f2(MISE)}</b> € misés : <b class="num">${f2(gain)} €</b> (cote ${f2(ref)} ${bk?"saisie":"produit"}).</div>${verdict}
  <button class="add" style="margin-top:8px" data-save="${esc(key)}">💾 Enregistrer ce pari (suivi)</button>
  ${n<S.minN?`<div class="warn"><b>Échantillon trop court</b> (${n} match${n>1?"s":""} en commun, minimum ${S.minN}) : la cote observée n'est pas fiable.</div>`:""}
  ${samePlayer?`<div class="warn">Plusieurs sélections portent sur le <b>même joueur</b> : elles sont très liées, le produit des cotes sous-estime la fréquence réelle. Fiez-vous à la cote observée.</div>`:""}
  ${sameTeam&&!samePlayer?`<div class="warn">Des joueurs de la <b>même équipe</b> sont liés (rythme, score du match) : un bookmaker calcule ces « Mon match » avec ses propres corrélations, le produit est approximatif.</div>`:""}
  ${games.size>1?`<div class="warn">Les sélections ne viennent pas toutes du <b>même match</b> : le produit des cotes est plus pertinent que la fréquence observée.</div>`:""}
  </div>`;
}

/* ---- Mes paris : enregistrement et vérification automatique le lendemain ---- */
let SAVED=[]; try{SAVED=JSON.parse(localStorage.getItem("nba_mesparis")||"[]");}catch(e){}
const saveSaved=()=>{try{localStorage.setItem("nba_mesparis",JSON.stringify(SAVED));}catch(e){}};
function saveBet(key){
  const I=CART.map(legInfo).filter(x=>key==="__all"||(x.g||"none")===key); if(!I.length) return;
  const prodO=I.reduce((m,x)=>m*x.o,1), bk=num(BK[key]);
  const g0=I[0].g?gById(I[0].g):null;
  SAVED.unshift({id:Date.now(),ts:new Date().toLocaleString("fr-FR"),mise:MISE,cote:+(bk||prodO).toFixed(2),
    legs:I.map(x=>({pid:x.p.id,n:x.p.n,s:x.l.s,t:x.l.t,gid:x.g,m:x.m,o:+x.o.toFixed(2)}))});
  saveSaved(); V.flash="Pari enregistré dans « Mes paris »."; 
}
const gidDay=gid=>{if(!gid) return null; const y=+gid.slice(0,4),m=+gid.slice(4,6),d=+gid.slice(6,8); return Math.round((Date.UTC(y,m-1,d)-Date.parse(D.epoch+"T00:00:00Z"))/864e5);};
function legResult(l){
  const p=PID[l.pid], di=gidDay(l.gid); if(!p||di==null) return {st:"?",txt:"match inconnu"};
  const r=p.g.find(r=>r[0]===di&&r[3]===0);
  if(r){const v=sv(r,l.s); return {st:v>=l.t?"W":"L",txt:`réalisé : ${v} (${({PTS:"pts",REB:"reb",AST:"passes","3PM":"3 pts",PR:"pts+reb",PA:"pts+passes",RA:"reb+passes",PRA:"pts+reb+passes"})[l.s]||l.s})`};}
  const played=PLY.some(q=>q.t===p.t&&q.g.some(r=>r[0]===di&&r[3]===0));
  return played?{st:"V",txt:"n'a pas joué"}:{st:"P",txt:"en attente du résultat"};
}
function viewSuivi(){
  let h=`<h2>Mes paris</h2>`;
  if(V.flash){h+=`<div class="warn">${esc(V.flash)}</div>`; V.flash=null;}
  if(!SAVED.length) return h+`<div class="empty">Aucun pari enregistré. Compose ton pari dans le Panier puis touche « 💾 Enregistrer ce pari (suivi) ». Le lendemain, le résultat de chaque sélection est vérifié automatiquement avec les statistiques officielles des matchs.</div>`;
  let mis=0,gain=0,nw=0,nl=0,np=0;
  const cards=SAVED.map(b=>{
    const R=b.legs.map(legResult), lost=R.some(r=>r.st==="L"), pend=R.some(r=>r.st==="P"||r.st==="?"), voids=R.some(r=>r.st==="V");
    const st=lost?"L":pend?"P":voids?"V":"W";
    if(st!=="P"){mis+=b.mise; if(st==="W"){gain+=b.mise*b.cote;nw++;} else if(st==="L") nl++; else gain+=b.mise;} else np++;
    const lab={W:"✅ Gagné",L:"❌ Perdu",P:"⏳ En attente",V:"↺ Sélection non jouée (à vérifier : souvent remboursée)"}[st];
    return `<div class="card sv ${st}"><div class="svh"><b>${lab}</b><span class="num">cote <b>${f2(b.cote)}</b> · mise ${f2(b.mise)} €${st==="W"?` · gain <b>${f2(b.mise*b.cote)} €</b>`:""}</span></div>
    ${b.legs.map((l,i)=>`<div class="svl ${R[i].st}"><span>${{W:"✅",L:"❌",P:"⏳",V:"↺","?":"?"}[R[i].st]}</span> <b>${esc(l.n)}</b> · <b class="pari num">${tl(l.t,l.s)}</b> <span class="muted small">${esc(l.m||"")} · ${esc(R[i].txt)}</span></div>`).join("")}
    <div class="small muted" style="margin-top:6px">Enregistré le ${esc(b.ts)} <button class="mini" data-delbet="${b.id}">Supprimer</button></div></div>`;
  }).join("");
  const net=gain-mis;
  h+=`<div class="card"><b>Bilan</b><div class="big"><div><b class="num">${nw}/${nw+nl}</b><span>paris gagnés (terminés)</span></div><div><b class="num">${f2(mis)} €</b><span>misés (terminés)</span></div><div><b class="num" style="color:${net>=0?"#1f9d55":"#d64545"}">${net>=0?"+":""}${f2(net)} €</b><span>bénéfice net</span></div></div><div class="small muted">${np} pari${np>1?"s":""} en attente. Les résultats se mettent à jour avec les statistiques officielles (actualisation automatique du site). Enregistré sur cet appareil.</div></div>`;
  return h+cards;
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
  if(!V.calc){const g=D.games[0]; const t=g?g.h:0; const p=BYTEAM[t][0]||PLY[0]; V.calc={t:p.t,pid:p.id,s:"PTS",th:null,scope:"s",where:"tous",ab:[0,0,0],abm:"ABS"};}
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
/* toute l'équipe avec / sans les coéquipiers choisis : moyenne de la stat, saison en cours */
function teamWith(c,ids){ const nm=ids.map(id=>PID[id]?PID[id].n.split(" ").slice(-1)[0].replace(/^(Jr\.?|II|III|IV)$/,"")||PID[id].n:"").join(", ");
  const mean=R=>R.length?R.reduce((t,r)=>t+sv(r,c.s),0)/R.length:null;
  const L=BYTEAM[c.t].filter(q=>!ids.includes(q.id)).map(q=>{const P=rowsFor(q,"s","tous",-1,ids,"PRES"), A=rowsFor(q,"s","tous",-1,ids,"ABS"); return {q,np:P.length,na:A.length,mp:mean(P),ma:mean(A)};}).filter(x=>x.np+x.na>=5).sort((x,y)=>(y.mp||0)-(x.mp||0));
  if(!L.length) return "";
  const cell=(m,n)=>n?`${f1(m)} <span class="muted">(${n})</span>`:"–";
  return `<div class="card"><b>Toute l'équipe avec / sans ${esc(nm)}</b> <span class="muted small">· ${esc(({PTS:"Points",REB:"Rebonds",AST:"Passes","3PM":"Tirs à 3 pts réussis",PR:"Points + rebonds",PA:"Points + passes",RA:"Rebonds + passes",PRA:"Points + rebonds + passes"})[c.s]||c.s)} par match, saison en cours (nombre de matchs entre parenthèses)</span>
  <table class="cmp tw" style="margin-top:6px"><tr><td class="l">Joueur</td><td class="l">Avec</td><td class="l">Sans</td><td class="l">Écart</td></tr>
  ${L.map(x=>{const d=(x.mp!=null&&x.ma!=null)?x.mp-x.ma:null; const thin=Math.min(x.np,x.na)<5;
    return `<tr${x.q.id===c.pid?' class="me"':""}><td><button class="lnk" data-cpick="${x.q.id}">${esc(x.q.n)}</button></td><td class="num">${cell(x.mp,x.np)}</td><td class="num">${cell(x.ma,x.na)}</td><td class="num ${d==null?"":d>=0?"up":"dn"}">${d==null?"–":(d>0?"+":"")+f1(d)}${thin&&d!=null?" ⚠":""}</td></tr>`;}).join("")}</table>
  <div class="small muted" style="margin-top:4px">« Avec » = matchs où ${ids.length>1?"ils étaient tous présents":"il était présent"} ; « Sans » = ${ids.length>1?"tous absents":"absent"}. ⚠ = moins de 5 matchs d'un côté, à prendre avec prudence. Touche un nom pour ouvrir ce joueur avec le même filtre.</div></div>`;
}
function viewCalc(){
  const c=calcState(), p=PID[c.pid], nx=nextOpp(p);
  if(c.abm!=="PRES") c.abm="ABS";
  const ids=c.ab.filter(Boolean), rows=rowsFor(p,c.scope,c.where,nx?nx.o:-1,ids,c.abm), a=freq(rows,c.s,c.th);
  const s10=freq(rowsFor(p,"10",c.where,nx?nx.o:-1,ids,c.abm),c.s,c.th);
  const ROc=realOdd(p.id,c.s,c.th,nx&&nx.g);
  const T=THR[c.s], idx=T.indexOf(c.th), lo=Math.max(0,Math.min(idx-6,T.length-13)), hi=Math.min(T.length,lo+13);
  let h=`<h2>Calculateur de seuil</h2><div class="ctl"><label>Équipe<select id="ct">${TEAMS.map((t,i)=>`<option value="${i}" ${i===c.t?"selected":""}>${esc(t.n)}</option>`).join("")}</select></label>
  <label>Joueur<select id="cp">${BYTEAM[c.t].map(x=>`<option value="${x.id}" ${x.id===c.pid?"selected":""}>${esc(x.n)}</option>`).join("")}</select></label></div>`;
  h+=`  <div class="card"><b>Coéquipiers</b> <span class="muted small">(1 à 3 : stats et graphique ne gardent que les matchs où ils étaient ${c.abm==="PRES"?"tous présents":"tous absents"})</span>
   <div class="seg" role="group" aria-label="Filtre coéquipiers" style="margin-top:6px"><button aria-pressed="${c.abm==="ABS"}" data-abm="ABS">Absents</button><button aria-pressed="${c.abm==="PRES"}" data-abm="PRES">Présents</button></div>
   ${[0,1,2].map(i=>{const id=c.ab[i], st=id?offStatus(id):"";return `<div class="ctl" style="margin-top:6px"><label>${c.abm==="PRES"?"Présent":"Absent"} ${i+1}<select data-ab="${i}"><option value="0">Aucun</option>${BYTEAM[c.t].filter(x=>x.id!==c.pid).map(x=>`<option value="${x.id}" ${x.id===id?"selected":""}>${esc(x.n)}</option>`).join("")}</select></label>${st?`<span class="pill" style="background:${STC[st]};color:#222;border-color:transparent;align-self:end">${STL[st]}</span>`:""}</div>`;}).join("")}
   <div class="small muted" style="margin-top:6px">Pastille = statut officiel (rapport NBA + ESPN) : <span class="pill" style="background:#F4B6B6;color:#222">Out</span> <span class="pill" style="background:#F8CBAD;color:#222">Très incertain</span> <span class="pill" style="background:#FFE699;color:#222">Incertain</span> <span class="pill" style="background:#C6E0B4;color:#222">Probable</span> · pas de pastille = pas dans le rapport.</div></div>
`;
  h+=`<div class="chips" role="group" aria-label="Statistique">${STATS.map(s=>`<button aria-pressed="${s===c.s}" data-s="${s}">${s}</button>`).join("")}</div>
  <div class="ctl" style="margin-top:12px"><div class="stepper"><button id="dn" aria-label="Seuil précédent">−</button><output class="num" id="th">${c.th}+</output><button id="up" aria-label="Seuil suivant">+</button></div>
  <div class="seg" role="group" aria-label="Échantillon"><button aria-pressed="${c.scope==="s"}" data-sc="s">Saison</button><button aria-pressed="${c.scope==="10"}" data-sc="10">10 derniers</button><button aria-pressed="${c.scope==="2s"}" data-sc="2s">2 saisons</button></div>
  <div class="seg" role="group" aria-label="Lieu"><button aria-pressed="${c.where==="tous"}" data-w="tous">Tous</button><button aria-pressed="${c.where==="dom"}" data-w="dom">Domicile</button><button aria-pressed="${c.where==="ext"}" data-w="ext">Extérieur</button>${nx?`<button aria-pressed="${c.where==="adv"}" data-w="adv">vs ${esc(AB[nx.o])}</button>`:""}</div></div>`;
  h+=`<div class="card"><div class="muted small">${esc(p.n)} · ${tl(c.th,c.s)} · ${esc(c.scope==="s"?"saison 2026-27":c.scope==="10"?"10 derniers matchs":"2026-27 et 2025-26")}</div>
  <div class="big"><div class="fz ${fcl(a.n?a.f:null)}"><b class="num">${a.n?fp(a.f):"–"}</b><span>${a.k}/${a.n} matchs</span></div><div class="fz ${fcl(s10.n?s10.f:null)}"><b class="num">${s10.n?fp(s10.f):"–"}</b><span>sur 10 derniers (${s10.k}/${s10.n})</span></div>
  <div><b class="num">${f2(fair(a.f))}</b><span>cote équitable (1 ÷ fréquence)</span></div><div class="oz"><b class="num">${f2(ROc!=null?ROc:estX(a.f,c.s,freq(rows.slice(-10),c.s,c.th).f))}</b><span>${ROc!=null?"cote Winamax relevée":"cote estimée (calée Winamax)"}</span></div></div>
  <div class="sub" style="margin:4px 0">${(()=>{const sr=seasonRows(p); if(sr.length<8) return ""; const m=sr.reduce((x,r)=>x+sv(r,c.s),0)/sr.length; return "Ligne Winamax probable (Plus/Moins) : environ "+(Math.round(m-0.5)+0.5).toString().replace(".",",")+" (moyenne saison "+m.toFixed(1).replace(".",",")+" ; sur les relevés du 14/12, écart moyen entre la ligne et la moyenne : 0,4 à 0,6 sur 3 pts, passes, rebonds ; environ 2 sur les cumuls avec points)";})()}</div>
  <div class="ctl" style="margin:6px 0;align-items:end"><label class="small muted">Cote du bookmaker (optionnel)<input class="lo" id="co" inputmode="decimal" placeholder="ex. ${f2(estX(a.f,c.s,freq(rows.slice(-10),c.s,c.th).f))}"></label><button class="add" data-add="${p.id}|${c.s}|${c.th}">+ Ajouter au panier</button>${CART.length?`<button class="add" data-gocart="1">Voir le panier (${CART.length})</button>`:""}</div>${a.n<S.minN?`<div class="warn">Échantillon court (${a.n} matchs, minimum ${S.minN}) : à prendre avec prudence.</div>`:""}
  <div class="ladder">${T.slice(lo,hi).map(t=>{const q=freq(rows,c.s,t),rr=realOdd(p.id,c.s,t,nx&&nx.g),o=rr!=null?rr:estX(q.f,c.s,freq(rows.slice(-10),c.s,t).f);return `<button class="rung" data-th="${t}" ${t===c.th?'aria-current="true"':""}><span class="t num">+${(t-0.5).toFixed(1).replace(".",",")}</span><span class="bar ${fcl(q.n?q.f:null)}"><i style="width:${q.n?Math.round(q.f*100):0}%"></i></span><span class="p num">${q.n?fb(q.f):"–"}</span><span class="o num">${o?f2(o):"–"}${rr!=null?"✓":""}</span></button>`;}).join("")}</div><div class="small muted">✓ = cote Winamax relevée (sinon estimée)</div></div>`;
  if(ids.length){
    const gA=rowsFor(p,c.scope,c.where,nx?nx.o:-1,ids,"ABS"), gP=rowsFor(p,c.scope,c.where,nx?nx.o:-1,ids,"PRES");
    const mean=(R)=>R.length?R.reduce((t,r)=>t+sv(r,c.s),0)/R.length:null, line=(lab,R)=>{const q=freq(R,c.s,c.th);return `<tr><td>${lab}</td><td class="num">${R.length}</td><td class="num">${R.length?fp(q.f):"–"}</td><td class="num">${f1(mean(R))}</td></tr>`;};
    h+=`<div class="card"><b>Avec / sans ${ids.length>1?"ces absents":"cet absent"}</b><table class="cmp" style="margin-top:6px"><tr><td></td><td class="l">Matchs</td><td class="l">% seuil</td><td class="l">Moyenne</td></tr>${line("Tous absents",gA)}${line("Tous présents",gP)}</table>
    ${gA.length<5?`<div class="warn"><b>Échantillon insuffisant</b> (${gA.length} match${gA.length>1?"s":""} avec ${ids.length>1?"ces joueurs absents":"ce joueur absent"}) : aucune conclusion fiable.</div>`:""}
    <div class="small muted">« Absent » = aucun match enregistré ce jour-là alors que le coéquipier fait partie de l'équipe (saison en cours : tout match de l'équipe sans lui ; saison précédente : entre son premier et son dernier match) (absence, inactivité ou DNP non distingués). Association historique, pas causalité. Mêmes filtres (échantillon, lieu) que ci-dessus.</div></div>`;
  }
  if(ids.length) h+=teamWith(c,ids);
  h+=chartSvg(rows,c.s,c.th);
  if(nx){const g=nx.g, dc=TEAMS[nx.o].dc&&TEAMS[nx.o].dc[c.s], ab=absOfGame(g);
    h+=`<div class="card"><b>Prochain match : ${esc(AB[g.a])} à ${esc(AB[g.h])}</b> <span class="muted small">${esc(dayLabel(g.when))} · ${hhmm(g.when)}</span>
    ${dc?`<div class="small" style="margin-top:6px"><b>Déf. adverse</b> (${esc(AB[nx.o])}) : ${ord(dc[1])}/30${dc[1]<=8?" (solide)":dc[1]>=23?" (perméable)":""} aux ${LABD[c.s]} · ${ord(dc[2])} sur 10 matchs</div>`:""}
    ${ab.length?`<div class="small" style="margin-top:6px">${ab.map(x=>`<span class="pill ${stTag(x.s)}" style="background:${STC[x.s]||""};color:#222">${esc(x.p)} · ${FR[x.s]||x.s}</span>`).join(" ")}</div>`:""}</div>`;}
  return h+disc;
}

/* ---------- rendu et événements ---------- */
function viewEq(){
  const C=(window.NBA_COTES&&window.NBA_COTES.games)||{};
  let h=`<h2>Équipes</h2><div class="small muted" style="margin-bottom:8px">Cotes Winamax relevées sur tes vidéos d'écran (seules les lignes affichées à l'écran sont lues, donc la couverture est partielle). Aucune ligne n'est inventée. Vérifie sur Winamax avant de parier.</div>`;
  let n=0;
  for(const g of D.games){
    const T=(C[g.id]||{}).T; if(!T) continue; n++;
    const hn=AB[g.h],an=AB[g.a], f=x=>Number(x).toFixed(2).replace(".",","), L=x=>String(x).replace(".",",");
    let b="";
    if(T.res) b+=`<div class="hdr2"><span>Résultat (1N2)</span><span class="num">${esc(hn)} ${f(T.res.h)} · Nul ${f(T.res.x)} · ${esc(an)} ${f(T.res.a)}</span></div>`;
    if(T.win) b+=`<div class="hdr2"><span>Vainqueur</span><span class="num">${esc(hn)} ${f(T.win.h)} · ${esc(an)} ${f(T.win.a)}</span></div>`;
    const tb=(t,rows,fn)=>rows&&rows.length?`<div style="margin-top:6px"><b class="small">${t}</b><table class="cmp"><tbody>${rows.map(fn).join("")}</tbody></table></div>`:"";
    b+=tb("Handicap",T.hcp,r=>`<tr><td class="pl">${esc(hn)} ${r.l>0?"+":""}${L(r.l)}</td><td class="num">${f(r.h)}</td><td class="num">${f(r.a)}</td><td class="pl">${esc(an)} ${-r.l>0?"+":""}${L(-r.l)}</td></tr>`);
    const pm=r=>`<tr><td class="pl">Plus de ${L(r.l)}</td><td class="num">${f(r.p)}</td><td class="num">${f(r.m)}</td><td class="pl">Moins de ${L(r.l)}</td></tr>`;
    b+=tb("Total de points du match",T.tot,pm)+tb("Points "+esc(hn),T.tth,pm)+tb("Points "+esc(an),T.tta,pm);
    h+=`<div class="card"><b>${esc(an)} – ${esc(hn)}</b> <span class="muted small">${esc(dayLabel(g.when))} · ${hhmm(g.when)}</span>${b||'<div class="small muted">Aucune ligne lue.</div>'}</div>`;
  }
  return n?h:h+`<div class="empty">Aucune cote d'équipe disponible.</div>`;
}
function viewNow(){return V.tab==="eq"?viewEq():V.tab==="soiree"?viewSoiree():V.tab==="top"?viewTop():V.tab==="match"?viewMatch():V.tab==="bilan"?viewBilan():V.tab==="cart"?viewCart():V.tab==="suivi"?viewSuivi():viewCalc();}
function render(){
  const v=$("#view");
  v.innerHTML=viewNow();
  document.querySelectorAll("#tabs button").forEach(b=>b.setAttribute("aria-selected",b.dataset.t===V.tab));
  window.scrollTo(0,0);
}
function rerender(){const y=window.scrollY; const v=$("#view"); v.innerHTML=viewNow(); window.scrollTo(0,y);}
$("#tabs").addEventListener("click",e=>{const b=e.target.closest("button[data-t]"); if(b){V.tab=b.dataset.t;render();}});
$("#view").addEventListener("click",e=>{
  const xg=e.target.closest("[data-exgo]"); if(xg){S.excl=Array.from(new Set((S.excl||[]).concat(V.sel||[]))); V.sel=[]; saveS(); rerender(); return;}
  const ux=e.target.closest("[data-unex]"); if(ux){S.excl=(S.excl||[]).filter(z=>z!==ux.dataset.unex); saveS(); rerender(); return;}
  const bs=e.target.closest("[data-base]"); if(bs){const k=bs.dataset.base; S.base=isBase(k)?(S.base||[]).filter(z=>z!==k):(S.base||[]).concat([k]); saveS(); rerender(); return;}
  if(e.target.closest("[data-baseall]")){S.base=[]; saveS(); rerender(); return;}
  const aa=e.target.closest("[data-absadd]"); if(aa){const gid=($("#am_g")||{}).value||aa.dataset.absadd, id=+$("#am_p").value, st=$("#am_s").value;
    MANU=MANU.filter(x=>!(x.gid===gid&&x.id===id)); MANU.push({gid,id,s:st}); V.amo=true; saveManu(); rerender(); return;}
  const adl=e.target.closest("[data-absdel]"); if(adl){MANU.splice(+adl.dataset.absdel,1); saveManu(); rerender(); return;}
  const bbz=e.target.closest("[data-bbase]"); if(bbz){S.bBase=bbz.dataset.bbase; V.bopen=true; saveS(); rerender(); return;}
  const tk=e.target.closest("[data-trk]"); if(tk){const c=(V.lastC||[])[+tk.dataset.trk]; if(c){trkAdd(c); tk.textContent="✓ Suivi"; tk.disabled=true; tk.classList.add("on");} return;}
  const td=e.target.closest("[data-trkdel]"); if(td){TRK=TRK.filter(t=>t.id!==+td.dataset.trkdel); saveTrk(); rerender(); return;}
  const rs=e.target.closest("details.releve>summary"); if(rs){V.relopen=!rs.parentNode.open;}
  const tmodeB=e.target.closest("[data-tmode]"); if(tmodeB){S.topMode=tmodeB.dataset.tmode; saveS(); rerender(); return;}
  const gc=e.target.closest("[data-gocart]"); if(gc){V.tab="cart"; render(); window.scrollTo(0,0); return;}
  const pr=e.target.closest("[data-preset]"); if(pr){ const k=pr.dataset.preset; if(k==="raz") Object.assign(S,{cotemin:DEF.cotemin,fmin:null,f10min:null,f5min:null,mpg:20,lmin:null,lmax:null}); else Object.assign(S,PRESETS[k].v); saveS(); rerender(); return; }
  const gt=e.target.closest("[data-gotop]"); if(gt){ V.tab="top"; render(); return; }
  const abm=e.target.closest("[data-abm]"); if(abm){V.calc.abm=abm.dataset.abm; rerender(); return;}
  const cpk=e.target.closest("[data-cpick]"); if(cpk){const id=+cpk.dataset.cpick; V.calc.pid=id; V.calc.ab=V.calc.ab.map(x=>x===id?0:x); rerender(); window.scrollTo(0,0); return;}
  const mcb=e.target.closest("[data-mc]"); if(mcb){mcb.closest(".mc").dataset.m=mcb.dataset.mc; return;}
  const ch=e.target.closest("[data-ch]"); if(ch){S.chM=ch.dataset.ch; S.chS=S.chM==="s"; saveS(); ch.parentNode.querySelectorAll("button").forEach(b=>b.classList.toggle("on",b===ch)); document.querySelectorAll(".mc").forEach(m=>m.dataset.m=S.chM); return;}
  if(e.target.closest("[data-exall]")){S.excl=[]; saveS(); rerender(); return;}
  const g=e.target.closest("[data-g]"); if(g){V.gid=g.dataset.g;V.tab="match";render();return;}
  const ac=e.target.closest("[data-addc]"); if(ac){ac.dataset.addc.split(";").forEach(q=>{const [pid,st,t]=q.split("|"); if(!CART.some(x=>x.pid==+pid&&x.s===st&&x.t==+t)) CART.push({pid:+pid,s:st,t:+t});}); saveC(); ac.textContent="Ajouté ✓"; ac.disabled=true; refreshSum(); return;}
  const ad=e.target.closest("[data-add]"); if(ad){const [pid,st,t]=ad.dataset.add.split("|"); const co=$("#co"), ov=co?num(co.value):null; const ex=CART.find(x=>x.pid==+pid&&x.s===st&&x.t==+t); if(ex){if(ov>1)ex.o=ov;} else CART.push(ov>1?{pid:+pid,s:st,t:+t,o:ov}:{pid:+pid,s:st,t:+t}); saveC(); ad.textContent="Ajouté ✓"; ad.disabled=true; refreshSum(); return;}
  if(e.target.closest("[data-gocart]")){V.tab="cart";render();return;}
  const sv0=e.target.closest("[data-save]"); if(sv0){saveBet(sv0.dataset.save); V.tab="suivi"; render(); return;}
  const db=e.target.closest("[data-delbet]"); if(db){SAVED=SAVED.filter(b=>b.id!==+db.dataset.delbet); saveSaved(); rerender(); return;}
  const nl=e.target.closest("[data-newleg]"); if(nl){
    const g=gById(V.cartGame&&gById(V.cartGame)?V.cartGame:D.games[0].id); if(!g||CART.length>=10) return;
    const pool=BYTEAM[g.h].concat(BYTEAM[g.a]).filter(q=>!isOut(g,q.id)&&q.av[0]>=S.mpg).sort((u,v)=>v.av[0]-u.av[0]);
    const q=pool.find(z=>!CART.some(c=>c.pid===z.id))||pool[0]||BYTEAM[g.h][0]; if(!q) return;
    const r=seasonRows(q), th=THP.PTS.find(t=>freq(r,"PTS",t).f<=0.8)||THP.PTS[0];
    CART.push({pid:q.id,s:"PTS",t:th}); saveC(); rerender(); return;}
  const rm=e.target.closest("[data-rm]"); if(rm){CART.splice(+rm.dataset.rm,1);saveC();rerender();return;}
  if(e.target.closest("[data-clear]")){CART=[];saveC();rerender();return;}
  if(e.target.closest("[data-plyt]")){S.plyoff=!S.plyoff; if(S.plyoff&&S.eqoff) S.eqoff=false; saveS(); rerender(); return;}
  const eqb=e.target.closest("[data-eqt]"); if(eqb){const k=eqb.dataset.eqt, cur=EQK.map(z=>z[0]).filter(onEQ), nx=cur.includes(k)?cur.filter(z=>z!==k):cur.concat([k]); S.eqoff=false; S.eqt=nx.length===EQK.length?null:nx; if(!nx.length) S.eqoff=true; saveS(); rerender(); return;}
  const ty=e.target.closest("[data-ty]"); if(ty){const x=ty.dataset.ty, cur=STATS.filter(onT); const nx=onT(x)?cur.filter(z=>z!==x):cur.concat([x]); if(nx.length){S.types=STATS.filter(z=>nx.includes(z));saveS();rerender();} return;}
  const tp=e.target.closest("[data-typ]"); if(tp){S.types=tp.dataset.typ==="all"?STATS.slice():["PTS","REB","AST","3PM"].filter(z=>STATS.includes(z)); saveS(); rerender(); return;}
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
  if(e.target.dataset.sel!==undefined){const k=e.target.dataset.sel; V.sel=(V.sel||[]).filter(z=>z!==k); if(e.target.checked) V.sel.push(k); const b=$("[data-exgo]"); if(b){const n=V.sel.length; b.disabled=!n; b.textContent="Exclure les "+n+" pari"+(n>1?"s":"")+" coché"+(n>1?"s":"")+" et relancer";} return;}
  if(id==="gsel"){V.gid=e.target.value;rerender();}
  else if(id==="mt"){V.mt=+e.target.value;rerender();}
  else if(id&&id.startsWith("td_")){tendCalc(); const T=V.td, v=e.target.value;
    if(id==="td_th")T.th=+v; else if(id==="td_f")T.fmin=+v; else if(id==="td_p1")T.p1=+v; else if(id==="td_p2")T.p2=+v; else if(id==="td_e1")T.e1=+v; else if(id==="td_e2")T.e2=+v; else if(id==="td_n")T.minN=nN(v,5);
    T.more=false; rerender();}
  else if(id==="ct"){V.calc.t=+e.target.value;V.calc.pid=0;V.calc.ab=[0,0,0];rerender();}
  else if(id==="cp"){V.calc.pid=+e.target.value;V.calc.ab=[0,0,0];rerender();}
  else if(e.target.dataset.ab!==undefined){V.calc.ab[+e.target.dataset.ab]=+e.target.value;rerender();}
  else if(id==="blmin"){S.blmin=+e.target.value;saveS();rerender();}
  else if(id==="cm"){S.cotemin=Math.max(1.01,+e.target.value||DEF.cotemin);saveS();rerender();}
  else if(id==="lmin"||id==="lmax"){const x=parseFloat(String(e.target.value).replace(",",".")); S[id]=x>=1?x:null; if(S.lmin&&S.lmax&&S.lmin>S.lmax){const t=S.lmin;S.lmin=S.lmax;S.lmax=t;} saveS();rerender();}
  else if(id==="fmin"){S.fmin=(+e.target.value||0)/100||null;saveS();rerender();}
  else if(id==="oreal"||id==="oest"){ if(id==="oreal") S.useReal=e.target.checked; else S.useEst=e.target.checked;
    if(!S.useReal&&!S.useEst){ if(id==="oreal") S.useEst=true; else S.useReal=true; }  /* au moins une source cochée */
    syncOdds(); saveS(); rerender();}
  else if(id==="f10min"){S.f10min=(+e.target.value||0)/100||null;saveS();rerender();}
  else if(id==="f5min"){S.f5min=(+e.target.value||0)/100||null;saveS();rerender();}
  else if(id==="mn"){S.minN=nN(e.target.value,DEF.minN);saveS();rerender();}
  else if(id==="mpg"){S.mpg=Math.min(48,nN(e.target.value,20));saveS();rerender();}
  else if(id==="scope"){V.topScope=e.target.value;rerender();}
  else if(id==="kind"){V.topK=+e.target.value;rerender();}
  else if(id==="babs"){S.bAbs=e.target.checked; for(const k in _bAb) delete _bAb[k]; saveS(); rerender();}
  else if(id==="bday"){V.bday=+e.target.value;rerender();}
  else if(id==="am_g"){V.amg=e.target.value;V.amo=true;rerender();}
  else if(id==="nmatch"){S.nMatch=+e.target.value||0;saveS();rerender();}
  else if(id==="maxperg"){S.maxPerG=+e.target.value||0;saveS();rerender();}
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
  $("#sheetin").innerHTML=`<h2>Réglages</h2><div class="ctl">${CALI?`<div class="small muted" style="flex-basis:100%">Cotes estimées calées sur ${CALI.n.toLocaleString("fr-FR")} cotes Winamax (${CALI.soirees} soirées, mise à jour du ${esc(CALI.date)}) : écart moyen ${String(CALI.ecart).replace(".",",")} % (contre ${String(CALI.ancien).replace(".",",")} % avec l'ancien calage).</div>`:""}<label>Marge supplémentaire sur les cotes estimées (%) – 0 = calage Winamax<input type="number" id="r_m" step="1" min="0" max="30" value="${Math.round(S.marge*100)}"></label>
  <label>Cote estimée minimale<input type="number" id="r_c" step="0.05" min="1.01" value="${S.cotemin}"></label><label>Matchs minimum<input type="number" id="r_n" min="0" value="${S.minN}"></label><label>Minutes moyennes minimum (tops)<input type="number" id="r_g" min="0" max="40" value="${S.mpg}"></label></div>
  <div class="ctl"><label>Gros marqueur (pts)<input type="number" id="r_0" value="${S.role[0]}"></label><label>Gros rebondeur (reb)<input type="number" id="r_1" value="${S.role[1]}"></label><label>Gros passeur (pas.)<input type="number" id="r_2" value="${S.role[2]}"></label><label>Beaucoup de tirs (tirs tentés)<input type="number" id="r_3" value="${S.role[3]}"></label></div>
  <div class="warn">Données : matchs jusqu'au ${esc(D.last)} · application générée le ${esc(D.gen)}${D.absrep?" · rapport d'absences du "+esc(D.absrep):" · aucun rapport d'absences lu"}.<br>Pour mettre à jour : lancez ACTUALISER.bat sur le PC.</div>
  <div class="ctl"><button class="gear" style="background:var(--ink);color:#fff;min-height:44px" id="r_ok">Enregistrer</button><button class="gear" style="color:var(--ink);border-color:var(--line);min-height:44px" id="r_x">Fermer</button></div>`;
  $("#sheet").setAttribute("open","");
}
$("#gear").onclick=openSheet;
$("#sheet").addEventListener("click",e=>{
  if(e.target.id==="sheet"||e.target.id==="r_x"){$("#sheet").removeAttribute("open");}
  if(e.target.id==="r_ok"){
    S.marge=Math.min(.3,Math.max(0,(+$("#r_m").value||0)/100)); S.cotemin=Math.max(1.01,+$("#r_c").value||DEF.cotemin); S.minN=nN($("#r_n").value,DEF.minN); S.mpg=Math.max(0,Math.min(40,+$("#r_g").value||0));
    S.role=[0,1,2,3].map(i=>+$("#r_"+i).value||DEF.role[i]); saveS(); $("#sheet").removeAttribute("open"); rerender();
  }
});
saveC();
$("#stamp").textContent="matchs jusqu'au "+D.last;
render();
if("serviceWorker" in navigator && location.protocol.startsWith("http")){try{navigator.serviceWorker.register("sw.js");}catch(e){}}
})();

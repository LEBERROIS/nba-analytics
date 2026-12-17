// Recalage des cotes estimées sur toutes les cotes Winamax relevées (cotes.js), avec validation « une soirée de côté ».
// Usage : node scripts/calage_cotes.js application --ecrire   (à relancer après chaque ajout de cotes)
const APP=process.argv[2]; global.window={}; require(APP+"/data.js"); require(APP+"/cotes.js");
const D=window.NBA, C=window.NBA_COTES, AB=D.teams.map(t=>t.a), TI={}; AB.forEach((a,i)=>TI[a]=i);
const PID={}; D.players.forEach(p=>PID[p.id]=p);
const sv=(r,s)=>s==="PTS"?r[5]:s==="REB"?r[6]:s==="AST"?r[7]:s==="3PM"?r[8]:s==="PR"?r[5]+r[6]:s==="PA"?r[5]+r[7]:s==="RA"?r[6]+r[7]:r[5]+r[6]+r[7];
const dayOf=gid=>{const y=+gid.slice(0,4),m=+gid.slice(4,6),d=+gid.slice(6,8); return Math.round((Date.UTC(y,m-1,d)-Date.UTC(2026,0,1))/864e5);};
const pts=[];
for(const gid in C.games){ const G=C.games[gid], day=dayOf(gid), [_,a,h]=gid.split("_"), ta=TI[a], th=TI[h]; if(ta==null||th==null) continue;
  for(const r of G.p){ const [pid,s,t,o]=r, p=PID[pid]; if(!p||!(o>1.01)) continue;
    const opp=p.t===th?ta:p.t===ta?th:null; if(opp==null) continue;
    const rows=p.g.filter(x=>x[3]===0&&x[0]<day); if(rows.length<5) continue;
    const to=D.teams[opp].dc||{}; let w=0,wk=0;
    for(const x of rows){ const z=D.teams[x[1]]&&D.teams[x[1]].dc; let W=1; if(z&&z[s]&&to[s]&&z[s][0]>0&&to[s][0]>0) W=Math.max(0.2,Math.exp(-Math.pow(Math.log(z[s][0]/to[s][0]),2)/(2*0.05*0.05))); w+=W; if(sv(x,s)>=t) wk+=W; }
    const f=w?wk/w:0; pts.push({night:gid.slice(0,8),f,o}); } }
const lg=q=>Math.log(q/(1-q)), X=f=>{const n=22, fs=(f*n+1)/(n+2), q=Math.min(.98,Math.max(.02,fs)); return lg(q);};
const pred=(c,f)=>1/(1+Math.exp(-(c[0]*X(f)**2+c[1]*X(f)+c[2])));
const est=(c,f)=>Math.max(1.01,1/pred(c,f));
function fit(P){ // moindres carrés pondérés en logit, cotes comprises entre 1,01 et 15
  const A=[[0,0,0],[0,0,0],[0,0,0]], b=[0,0,0];
  for(const q of P){ const x=X(q.f), y=lg(Math.min(.99,Math.max(.01,1/q.o))), v=[x*x,x,1], wt=1; for(let i=0;i<3;i++){b[i]+=wt*v[i]*y; for(let j=0;j<3;j++) A[i][j]+=wt*v[i]*v[j];} }
  // résolution 3x3
  const M=A.map((r,i)=>r.concat([b[i]])); for(let i=0;i<3;i++){ let p=i; for(let k=i+1;k<3;k++) if(Math.abs(M[k][i])>Math.abs(M[p][i])) p=k; [M[i],M[p]]=[M[p],M[i]]; for(let k=0;k<3;k++) if(k!==i){ const fct=M[k][i]/M[i][i]; for(let j=i;j<4;j++) M[k][j]-=fct*M[i][j]; } }
  return [0,1,2].map(i=>+(M[i][3]/M[i][i]).toFixed(4)); }
const err=(c,P)=>{ const e=P.map(q=>Math.abs(est(c,q.f)/q.o-1)).sort((a,b)=>a-b); return {moy:+(e.reduce((a,v)=>a+v,0)/e.length*100).toFixed(1), med:+(e[e.length>>1]*100).toFixed(1), n:P.length}; };
const OLD=[-0.0442,0.8876,0.3938], P=pts.filter(q=>q.o<=15), nights=[...new Set(P.map(q=>q.night))].sort();
console.log("cotes utilisables :",P.length,"soirées :",nights.join(", "));
let oldS=[],newS=[];
for(const n of nights){ const tr=P.filter(q=>q.night!==n), te=P.filter(q=>q.night===n), c=fit(tr);
  const eo=err(OLD,te), en=err(c,te); oldS.push(eo); newS.push(en);
  console.log(`soirée ${n} mise de côté : ancien calage ${eo.moy} % (médiane ${eo.med}) · nouveau ${en.moy} % (médiane ${en.med}) · ${te.length} cotes`); }
const CALL=fit(P); console.log("calage final (toutes les soirées) :",JSON.stringify(CALL)," écart sur l'ensemble :",err(CALL,P).moy,"% (ancien",err(OLD,P).moy,"%)");
const better=newS.reduce((a,v,i)=>a+(v.moy<oldS[i].moy?1:0),0);
console.log(JSON.stringify({cal:CALL,better,nights:nights.length,old:err(OLD,P),neu:err(CALL,P)}));
// écriture du calage dans cotes.js (l'application le lit au démarrage)
if(process.argv[3]==="--ecrire"){ const fs=require("fs"), path=APP+"/cotes.js";
  if(better*2<nights.length){ console.log("Nouveau calage PAS meilleur sur la majorité des soirées : cotes.js inchangé."); process.exit(0); }
  C.cal={c:CALL,n:P.length,soirees:nights.length,ecart:err(CALL,P).moy,ancien:err(OLD,P).moy,date:new Date().toISOString().slice(0,10)};
  fs.writeFileSync(path,"window.NBA_COTES="+JSON.stringify(C)+";\n"); console.log("calage écrit dans cotes.js"); }

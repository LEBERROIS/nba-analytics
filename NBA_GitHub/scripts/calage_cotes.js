// Recalage des cotes estimées sur toutes les cotes Winamax relevées (cotes.js), avec validation « une soirée de côté ».
// Usage : node scripts/calage_cotes.js <dossier application> [--ecrire]   (à relancer après chaque ajout de cotes)
// Deux modèles : « base » (fréquence saison seule, sert aussi aux combinés) et « fin » (fréquence saison + 10 derniers + type de pari).
// Chaque modèle n'est écrit que s'il fait mieux que la référence sur la majorité des soirées mises de côté.
const APP=require("path").resolve(process.argv[2]||"application"); global.window={}; require(APP+"/data.js"); require(APP+"/cotes.js");
const D=window.NBA, C=window.NBA_COTES, AB=D.teams.map(t=>t.a), TI={}; AB.forEach((a,i)=>TI[a]=i); const PID={}; D.players.forEach(p=>PID[p.id]=p);
const sv=(r,s)=>s==="PTS"?r[5]:s==="REB"?r[6]:s==="AST"?r[7]:s==="3PM"?r[8]:s==="PR"?r[5]+r[6]:s==="PA"?r[5]+r[7]:s==="RA"?r[6]+r[7]:r[5]+r[6]+r[7];
const dayOf=gid=>Math.round((Date.UTC(+gid.slice(0,4),+gid.slice(4,6)-1,+gid.slice(6,8))-Date.UTC(2026,0,1))/864e5);
const ST=["PTS","REB","AST","3PM","PR","PA","RA","PRA"], P=[];
for(const gid in C.games){ const G=C.games[gid], day=dayOf(gid), [_,a,h]=gid.split("_"), ta=TI[a], th=TI[h]; if(ta==null||th==null) continue;
  for(const r of G.p){ const [pid,s,t,o]=r, p=PID[pid]; if(!p||!(o>1.01)||o>15) continue; const opp=p.t===th?ta:p.t===ta?th:null; if(opp==null) continue;
    const rows=p.g.filter(x=>x[3]===0&&x[0]<day); if(rows.length<5) continue; const to=D.teams[opp].dc||{}; let w=0,wk=0;
    for(const x of rows){ const z=D.teams[x[1]]&&D.teams[x[1]].dc; let W=1; if(z&&z[s]&&to[s]&&z[s][0]>0&&to[s][0]>0) W=Math.max(0.2,Math.exp(-Math.pow(Math.log(z[s][0]/to[s][0]),2)/(2*0.05*0.05))); w+=W; if(sv(x,s)>=t) wk+=W; }
    const l10=rows.slice(-10); P.push({night:gid.slice(0,8),f:w?wk/w:0,f10:l10.filter(x=>sv(x,s)>=t).length/l10.length,o,s}); } }
const lg=q=>Math.log(q/(1-q)), cl=(q,a)=>Math.min(1-a,Math.max(a,q)), xf=(f,n)=>lg(cl((f*n+1)/(n+2),.02));
const F={base:q=>{const x=xf(q.f,22); return [x*x,x,1];},
  fin:q=>{const x=xf(q.f,22), y=xf(q.f10,10); return [x*x*x,x*x,x,1,y,y*x].concat(ST.slice(1).map(s=>q.s===s?1:0)).concat(ST.slice(1).map(s=>q.s===s?x:0));}};
function solve(A,b){const n=b.length,M=A.map((r,i)=>r.concat([b[i]])); for(let i=0;i<n;i++){let p=i;for(let k=i+1;k<n;k++)if(Math.abs(M[k][i])>Math.abs(M[p][i]))p=k;[M[i],M[p]]=[M[p],M[i]]; if(Math.abs(M[i][i])<1e-12)M[i][i]=1e-12; for(let k=0;k<n;k++)if(k!==i){const f=M[k][i]/M[i][i];for(let j=i;j<=n;j++)M[k][j]-=f*M[i][j];}} return M.map((r,i)=>+(r[n]/r[i]).toFixed(5));}
function fit(L,f){const m=f(L[0]).length,A=[...Array(m)].map(()=>Array(m).fill(0)),b=Array(m).fill(0); for(const q of L){const v=f(q),y=lg(cl(1/q.o,.01)); for(let i=0;i<m;i++){b[i]+=v[i]*y; for(let j=0;j<m;j++)A[i][j]+=v[i]*v[j];}} for(let i=0;i<m;i++)A[i][i]+=1e-3*L.length; return solve(A,b);}
const est=(c,f,q)=>{const v=f(q); let z=0; for(let i=0;i<v.length;i++) z+=c[i]*v[i]; return Math.max(1.01,1+Math.exp(-z));};
const mae=(c,f,L)=>L.reduce((a,q)=>a+Math.abs(est(c,f,q)/q.o-1),0)/L.length*100;
const REF=[-0.0442,0.8876,0.3938], nights=[...new Set(P.map(q=>q.night))].sort();
console.log("cotes utilisables :",P.length,"· soirées :",nights.join(", "));
let wb=0,wf=0; for(const n of nights){ const tr=P.filter(q=>q.night!==n), te=P.filter(q=>q.night===n), cb=fit(tr,F.base), cf=fit(tr,F.fin);
  const r=mae(REF,F.base,te), b=mae(cb,F.base,te), f=mae(cf,F.fin,te); if(b<r) wb++; if(f<b) wf++;
  console.log(`soirée ${n} de côté (${te.length} cotes) : référence ${r.toFixed(1)} % · base ${b.toFixed(1)} % · fin ${f.toFixed(1)} %`); }
const CB=fit(P,F.base), CF=fit(P,F.fin), okB=wb*2>nights.length, okF=wf*2>nights.length;
console.log(`base meilleure que la référence sur ${wb}/${nights.length} · fin meilleur que base sur ${wf}/${nights.length}`);
if(process.argv.includes("--ecrire")){ const fs=require("fs");
  if(!okB){ console.log("Calage non retenu : cotes.js inchangé."); process.exit(0); }
  C.cal={c:CB,r:okF?CF:null,n:P.length,soirees:nights.length,ecart:+(okF?mae(CF,F.fin,P):mae(CB,F.base,P)).toFixed(1),ancien:+mae(REF,F.base,P).toFixed(1),date:new Date().toISOString().slice(0,10)};
  fs.writeFileSync(APP+"/cotes.js","window.NBA_COTES="+JSON.stringify(C)+";\n"); console.log("calage écrit :",okF?"modèle fin":"modèle base", C.cal.ecart,"%"); }

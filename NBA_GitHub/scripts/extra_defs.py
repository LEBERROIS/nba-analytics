# définitions communes (ex-extra_teams.py)
LQ=q(SH_L)
LROW=lambda col:f"{LQ}${col}$2:${col}$2000"
def eqc(name): return rE(CN(ci[name]))
fA2=f"{q(SH_A)}$A$5:${LASTC}${4+nA}"; fH2=f"{q(SH_H)}$A$5:${LASTC}${4+nH}"
f_n1c=F(border=1,border_color=LG,align="center",num_format="0.0"); f_pc=F(border=1,border_color=LG,align="center",num_format="0.0%")
f_note=F(italic=True,font_color="#666666",border=1,border_color=LG)
def bar(ws,r,text,c1=1,c2=15):
    ws.write(r,c1,text,f_sec)
    for c in range(c1+1,c2+1): ws.write_blank(r,c,None,f_sec)
CALCINFO_T={}

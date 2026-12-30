from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from data import *
wb=Workbook()
def sh(n,head,rows,w):
    s=wb.create_sheet(n);s.append(head);[s.append(list(r)) for r in rows]
    for c in s[1]: c.font=Font(bold=True,color="FFFFFF");c.fill=PatternFill("solid",fgColor="0D3B46")
    for i,x in enumerate(w): s.column_dimensions[chr(65+i)].width=x
    for r in s.iter_rows():
        for c in r: c.alignment=Alignment(wrap_text=True,vertical="top")
    s.freeze_panes="A2";return s
wb.remove(wb.active)
sh("竞品参数",["厂商","型号","定位","产地","流量下限 mL/min","流量上限 mL/min","最高压力 bar","柱内径","特点","来源链接","备注"],[(p[0],p[1],p[2],p[3],None if p[2]=="分析型" else p[4],*p[5:9],SRC[p[9]][2],p[10]) for p in P],[14,24,12,8,12,12,18,16,46,60,26])
for t,i in (("评分表-分析型",1),("评分表-制备型",2)):
    s=sh(t,["维度","权重 %","供应商 A（0–10）","供应商 B（0–10）","供应商 C（0–10）","供应商 D（0–10）","打分方法"],[(r[0],r[i],None,None,None,None,r[3]) for r in SCORE],[24,10,18,18,18,18,60])
    n=len(SCORE)+1
    s.append(["加权总分（满分 100）",f"=SUM(B2:B{n})"]+[f'=IF(COUNT({c}2:{c}{n})={n-1},SUMPRODUCT($B$2:$B${n},{c}2:{c}{n})/10,"待填完")' for c in "CDEF"])
    for c in s[n+1]: c.font=Font(bold=True)
    for r in range(2,n+1):
        for c in "CDEF": s[f"{c}{r}"].fill=PatternFill("solid",fgColor="FFF6DD")
sh("技术协议",["适用","要求（建议起始值）","验证方式","供应商承诺值","实测值"],URS,[12,62,36,22,22])
sh("验收清单",["阶段","动作","通过标准","结果","签字"],ACC,[16,46,46,20,14])
sh("自研模块",["模块","作用","目标值（建议）","自制或外购","风险","验证重点","负责人","截止日期"],MOD,[18,34,40,34,8,36,12,14])
wb.save("../downloads/SFC采购与自研工作簿.xlsx")

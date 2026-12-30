# 由 data.py 与已生成的网页导出调研资料。用法：在 tools 目录运行 python3 make_research.py
import csv,re,html
from data import *
from html.parser import HTMLParser
O='../research/'
def w(n,h,rows):
    with open(O+n,'w',encoding='utf-8-sig',newline='') as f: c=csv.writer(f);c.writerow(h);c.writerows(rows)
G=dict(A="官方",B="论文/专利",C="报告/媒体")
w('来源清单.csv',["编号","类型","标题","链接","用到的信息"],[(i+1,G[v[0]],*v[1:]) for i,v in enumerate(SRC.values())])
w('竞品参数.csv',["厂商","型号","定位","产地","流量下限","流量上限","最高压力bar","柱内径","特点","来源链接","备注"],[(p[0],p[1],p[2],p[3],"" if p[2]=="分析型" else (p[4] or ""),*p[5:9],SRC[p[9]][2],p[10]) for p in P])
w('市场规模对比.csv',["机构","下限_亿美元","上限或估计值_亿美元","年份","链接"],[(m[0],m[1] or "",m[2],m[3],SRC[m[4]][2]) for m in MK])
class H(HTMLParser):
    def __init__(s): super().__init__();s.o=[];s.b='';s.on=0;s.row=None;s.hd=0;s.skip=0
    def fl(s,p='',e='\n\n'):
        t=re.sub(r'\s+',' ',s.b).strip();s.b=''
        if t: s.o.append(p+t+e)
    def handle_starttag(s,t,a):
        a=dict(a)
        if t=='main': s.on=1
        if t in('form','figure') or (t=='div' and a.get('class')=='ctl'):
            if not s.skip: s.fl()
            s.skip+=1;s.st=t if s.skip==1 else s.st
        if t=='tr': s.row=[]
        if t=='thead': s.hd=1
        if t=='br': s.b+=' '
        if t in('td','th','li','p','h1','h2','h3','dt') and s.row is None: s.fl()
    def handle_endtag(s,t):
        if t=='main': s.fl();s.on=0
        if s.skip and t==s.st: s.skip=0;s.b='';return
        if t in('td','th') and s.row is not None: s.row.append(re.sub(r'\s+',' ',s.b).strip());s.b=''
        elif t=='tr' and s.row is not None:
            if not s.skip:
                s.o.append('| '+' | '.join(s.row)+' |\n')
                if s.hd: s.o.append('|'+'---|'*len(s.row)+'\n');s.hd=0
            s.row=None
        elif t=='table': s.o.append('\n')
        elif t in('h1','h2','h3'): s.fl('#'*(int(t[1])+0)+' ')
        elif t=='li': s.fl('- ','\n')
        elif t=='dt': s.b+='：'
        elif t in('p','dd'): s.fl()
        elif t=='strong' : s.b+=' '
        elif t in('ul','ol','dl'): s.o.append('\n')
    def handle_data(s,d):
        if s.on and not s.skip: s.b+=d
out=[]
for f in ["index","profile","competitors","landscape","buying","build","sources"]:
    h=H();h.feed(open(f'../{f}.html',encoding='utf-8').read());out.append(''.join(h.o))
open(O+'调研全文.md','w',encoding='utf-8').write('方括号中的数字对应“来源清单.csv”的编号。流量图与估算器请看网站。\n\n'+'\n\n'.join(out))

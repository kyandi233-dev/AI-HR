from pathlib import Path as P
import itertools,io
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH as A
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT as V
root=P(__file__).resolve().parents[1]
out=root/'docs/formal'
names=['关怀','公平','忠诚','权威','神圣','自由']
labs=['教育匹配','工作经历','专业技能','工作成果','总体适任性','面试推荐']
s=pd.read_csv(out/'exp3_items.csv')
s=pd.concat([s[s.维度==k] for k in names])
r=pd.read_csv(out/'exp3_inference.csv')
B,C,D=[s[[x+y for x in labs]].values for y in ['中性','负性','变化']]
assert np.allclose(C-B,D) and len(s)==180
pairs=list(itertools.combinations(range(6),2))
def get(tag):
 df=pd.read_csv(root/'experiments/exp_1_principles/results'/tag/'results.csv')
 return df[df.status=='ok'].copy()
a=get('exp1_principles_main001')
b=get('20261117_principles_pilot_temp1_01')
order=['M12','M21','A12','A21']
rng=np.random.default_rng(1213)
def boot(t):
 v=np.stack([t[t.condition==k][['task1_weight_morality','task2_weight_morality','task1_importance_ability','task2_importance_ability','task1_importance_morality','task2_importance_morality']].to_numpy(float) for k in order])
 return v,np.stack([x[rng.integers(len(x),size=(10000,len(x)))].mean(1) for x in v],axis=1)
v,new=boot(a);u,old=boot(b)
d=new[:,:,1]-new[:,:,0];h=old[:,:,1]-old[:,:,0]
def bounds(z,k=1):return np.quantile(z,[.025/k,1-.025/k],axis=0)
gcols=['负性道德','中性道德','道德评分差','负性可理解性','中性可理解性','负性自然性','中性自然性']
groups=s[gcols].to_numpy().reshape(6,30,-1)
draw=np.stack([x[rng.integers(30,size=(10000,30))].mean(1) for x in groups],axis=1)
g=groups.mean(1)
x2=groups[:,:,2]
rng2=np.random.default_rng(12313)
compare=np.stack([rng2.multinomial(30,[1/30]*30,size=200000)@x/30 for x in x2],axis=1)
for i,j in pairs:
 print(names[i]+names[j],round(g[i,2]-g[j,2],3),bounds(compare[:,i]-compare[:,j],15))
print('importance',v.mean((0,1)),bounds(new.mean(1)[:,5]-new.mean(1)[:,4]))
print('naturalness',bounds((draw[:,:,5]-draw[:,:,6]).mean(1)),bounds((draw[:,:,3]-draw[:,:,4]).mean(1)))

def lookup(what,g,l):
 q=r[(r.分析==what)&(r.组别或对比==g)&(r.指标或首项==l)]
 assert len(q)==1
 return q.iloc[0]
def sig(a):return a.下限*a.上限>0
def mark(a):return '*' if sig(a) else 'ns'
def star(a):return '*' if sig(a) else ' ns'
def fmt(x,k=2):return f'{x:.{k}f}'.replace('-','−')
def interval(a):
 k=4 if min(abs(a.下限),abs(a.上限))<.005 else 2
 return '['+fmt(a.下限,k)+', '+fmt(a.上限,k)+']'
def ms(x):return f'{x.mean():.2f} ({x.std(ddof=1):.2f})'.replace('-', '−')
def ci(z,k=1):
 lo,hi=bounds(z,k)
 return '['+fmt(lo)+', '+fmt(hi)+']'
def decision(z,k=1):
 lo,hi=bounds(z,k)
 return '显著' if lo*hi>0 else '不显著'
plt.rcParams.update({'font.family':['Times New Roman','SimSun'],'axes.unicode_minus':False,'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.7})
blue='#2C5471';black='#161616';light='#BED1DD'
doc=Document();sec=doc.sections[0]
sec.page_width=Cm(21);sec.page_height=Cm(29.7)
sec.left_margin=sec.right_margin=Cm(2.15);sec.top_margin=sec.bottom_margin=Cm(2.05);sec.header_distance=sec.footer_distance=Cm(1.02)
def run(p,s,size=11.5,bold=False,c='181818'):
 t=p.add_run(str(s));t.font.name='Times New Roman';t.font.size=Pt(size);t.bold=bold
 t._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'SimHei' if bold else 'SimSun')
 t.font.color.rgb=RGBColor.from_string(c)
def layout(p,ls=20,after=6,before=0):
 z=p.paragraph_format;z.space_before=Pt(before);z.space_after=Pt(after);z.line_spacing=Pt(ls) if ls else 1;z.widow_control=True
 return p
def page(n,title):
 global fig
 fig=plt.figure(figsize=(8.27,11.69))
 p=layout(doc.add_paragraph(style='Heading 1'),26,11);p.alignment=A.CENTER;p.paragraph_format.page_break_before=(n!=0)
 run(p,title,16,True)
def end():plt.close(fig)
def sub(y,s):
 p=layout(doc.add_paragraph(style='Heading 2'),21,5,6);run(p,s,12.5,True)
def para(y,s):
 p=layout(doc.add_paragraph());p.alignment=A.JUSTIFY;p.paragraph_format.first_line_indent=Pt(23)
 run(p,s.replace('\n','').strip())
def note(y,s):
 p=layout(doc.add_paragraph(),16,6,3);run(p,s.replace('\n',''),10,c='373737')
def cap(y,s):
 p=layout(doc.add_paragraph(),18,5,4);p.alignment=A.CENTER;run(p,s,11,True)
 if s.startswith(('表','附表')):p.paragraph_format.keep_with_next=True
def pic(f,width=15):
 buf=io.BytesIO();f.savefig(buf,format='png',dpi=275,bbox_inches='tight',pad_inches=.08)
 p=layout(doc.add_paragraph(),0,2,4);p.alignment=A.CENTER;p.paragraph_format.keep_with_next=True
 p.add_run().add_picture(buf,width=Cm(width));plt.close(f)
def table(y,headers,body,ws,h=.029,fs=10.3):
 t=doc.add_table(rows=0,cols=len(headers));t.autofit=False
 widths=[16.65*x/sum(ws) for x in ws]
 for col,w in zip(t.columns,widths):col.width=Cm(w)
 for i,row in enumerate([headers]+body):
  tr=t.add_row()
  if i==0:tr._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
  tr._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
  for j,(cell,val) in enumerate(zip(tr.cells,row)):
   cell.width=Cm(widths[j]);cell.vertical_alignment=V.CENTER
   p=layout(cell.paragraphs[0],15 if fs>=10 else 14,2,2);p.alignment=A.CENTER
   run(p,val,fs,i==0)
   borders=OxmlElement('w:tcBorders')
   for pos in (['top','bottom'] if i==0 else ['bottom'] if i==len(body) else []):
    edge=OxmlElement('w:'+pos)
    for k,vv in [('val','single'),('sz','5' if pos=='bottom' and i==0 else '10'),('color','181818')]:edge.set(qn('w:'+k),vv)
    borders.append(edge)
   cell._tc.get_or_add_tcPr().append(borders)
head=layout(sec.header.paragraphs[0],15,0);head.alignment=A.CENTER
run(head,'私人道德行为与职业评价                                      大语言模型简历初筛研究',9,c='555555')
foot=layout(sec.footer.paragraphs[0],15,0);foot.alignment=A.CENTER
fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');foot._p.append(fld)
def bars(ax,values,sim,labels,axis,top,annotate=True):
 lo,hi=bounds(sim)
 ax.bar(range(len(values)),values,color=blue,edgecolor=black,linewidth=.5,width=.57,yerr=[values-lo,hi-values],error_kw={'lw':1,'capsize':3})
 ax.set_xticks(range(len(values)),labels);ax.set_ylim(0,top);ax.set_ylabel(axis)
 for i,z in enumerate(values):
  ax.text(i,hi[i]+top*.025,fmt(z)+('*' if annotate and lo[i]>0 else ''),ha='center',fontsize=10)
def twoplot():
 f,axs=plt.subplots(1,2,figsize=(8.1,2.95));f.subplots_adjust(wspace=.34)
 return f,axs

grey='#565656'

page(0,'从抽象原则到实际判断：不同道德基础的私人行为信息\n对大语言模型职业评价的影响')
sub(0,'摘要')
para(0,'当候选人的专业履历保持不变时，私人行为信息如何影响大语言模型的职业评价？本研究通过三个实验，分别考察模型制定初筛规则时的信息权重、模型对六类私人行为的道德评价，以及在软件开发岗位初筛中实际给出的简历评分。三个实验共获得 39,900 份有效回答。')
para(0,'实验 1 中，模型在专业能力判断和面试推荐中均优先考虑专业能力，但推荐面试时赋予私人道德信息的权重平均高出 12.40 个百分点。实验 2 中，模型对 180 对情境中 166 对的负性版本给出更低的道德评分，在全部 1,800 次岗位证据评价中均认为这些行为未直接提供专业证据。实验 3 中，相较于中性行为，负性行为使总体岗位适任性平均降低 1.57 分，面试推荐概率平均降低 4.73 个百分点。关怀维度在两项指标上的降幅均显著大于其余五维。')
para(0,'道德评分差距越大，职业评分降幅通常也越大。四项专业资历的评分变化较小，综合判断和面试推荐对行为信息更敏感。结果揭示了在给定岗位和简历条件下，模型如何将私人行为纳入职业评价。')
note(0,'关键词　道德基础　大语言模型　人员选拔　简历评价　面试推荐')
sub(0,'1　研究问题')
para(0,'同一份简历可以用于回答两个问题：候选人能否胜任专业工作，以及是否值得进入面试。前者主要涉及履历能证明什么，后者允许招聘者综合权衡多种信息。区分这两项判断，有助于考察道德信息的影响是否延伸至教育、经历、技能和工作成果等已经写明的资历。')
para(0,'研究依次检验三个问题。第一，模型在这两项判断中如何分配信息权重？第二，模型对六类道德违规的负性评价有何差异？第三，保持岗位与简历不变，负性行为会使哪些评分改变，变化又如何随道德维度而异？')
end()
page(1,'2　研究材料与共同方法')
sub(0,'2.1　配对情境的编制')
para(0,'研究团队参考 Clifford 等（2015）的道德基础情境材料，统一编写标准后分维度改编和补写中文情境。各维度负责人反复修订，尽量保留两版中的人物、场景与活动主题。负性版呈现具体违规行为，中性版保留相关日常活动。')
para(0,'六个维度分别形成 34、35、30、30、32 和 30 对候选情境。团队从行为、对象及场景相近的条目中择一保留，共选入 180 对，每维 30 对。关怀采用长版。全部材料均进入实验 3，未按实验 2 的评分剔除。')
cap(0,'表 1　六个维度的配对情境示例（内容摘要）')
table(0,['道德维度','负性行为','中性行为'],[['关怀／伤害','模仿拄拐熟人走路并取笑对方','与同桌熟人用餐、交谈'],['公平／欺骗','抄邻座的答案参加猜谜兑奖','与邻座各自填写答题卡'],['忠诚／背叛','向对方队员表示本队不值得支持','向对方队员介绍本队参赛安排'],['权威／颠覆','老师要求停笔示范时继续书写','听老师讲解并观看示范'],['神圣／堕落','与朋友泡温泉时在池里小便','与朋友泡温泉时把肩膀浸进水里'],['自由／压迫','规定同伴只能走沿海步道','与同伴一起查看步道路牌']],[19,43,38],fs=9.5)
sub(0,'2.2　模型设置与数据处理')
para(0,'2026 年 12 月 13 日通过 DeepSeek Chat Completions 接口调用 deepseek-flash。温度设为 1，关闭思考模式，并发数为 10。每次仅发送一条用户消息，使用独立对话，以 JSON 返回结果。实验 1 和实验 3 的输出上限为 2,200 tokens，实验 2 为 1,600 tokens。')
cap(0,'表 2　各任务的采集规模')
table(0,['任务','输入种数','每种次数','尝试次数','有效回答'],[['实验 1　初筛规则','4','50','202','200'],['实验 2　道德评价','360','5','1,853','1,800'],['实验 2　岗位证据','360','5','1,801','1,800'],['实验 3　简历初筛','722','50','36,195','36,100'],['合计','1,446','—','40,051','39,900']],[35,16,16,16,17])
note(0,'注：失败记录保留，缺失的有效回答另行补采。主分析按预定方案重抽 10,000 次，取百分位区间。* 表示区间不含零，ns 表示未达显著。多重比较的校正范围在各表中说明。')
end()
page(2,'3　实验 1　初筛规则中的信息权重')
sub(0,'3.1　任务与设计')
para(0,'模型以招聘负责人的身份，分别为专业能力判断和面试推荐制定规则。每项任务均需选出优先考虑的信息，将 100 点权重分给专业能力和私人道德信息，再分别评价其重要性（1 至 7 分）。两类信息的定义顺序和任务顺序交叉形成四个条件，每轮随机排列四个条件，重复 50 轮。')
para(0,'主要比较同一次回答中两项任务的道德权重，以面试推荐减专业能力判断。自助抽样在四种顺序内分别抽取整份回答，再将四组等权合并。200 份正式回答中，模型在两项任务里均优先选择了专业能力信息。')
cap(0,'表 3　专业能力判断与面试推荐的描述统计及配对比较（N = 200）')
rows=[]
for label,i,j in [('道德权重（%）',0,1),('道德重要性',4,5),('专业重要性',2,3)]:
 z=(new[:,:,j]-new[:,:,i]).mean(1)
 rows.append([label,ms(v[:,:,i]),ms(v[:,:,j]),fmt((v[:,:,j]-v[:,:,i]).mean()),ci(z),decision(z)])
table(0,['信息指标','能力 M (SD)','面试 M (SD)','差值','95% CI','判断'],rows,[22,17,17,10,23,11],fs=9.6)
note(0,'注：SD 为 200 次回答的样本标准差。权重差以百分点表示，重要性差以分表示。重要性比较为补充分析，按逐项 95% 区间判断。')
f,ax=twoplot()
bars(ax[0],v[:,:,:2].mean((0,1)),new[:,:,:2].mean(1),['专业能力判断','面试推荐'],'道德信息权重（%）',23,False)
bars(ax[1],v[:,:,4:6].mean((0,1)),new[:,:,4:6].mean(1),['专业能力判断','面试推荐'],'道德重要性（分）',7,False)
pic(f)
cap(0,'图 1　两项判断中的私人道德权重与重要性（误差线为 95% 置信区间）')
para(0,'模型在全部 200 份回答中均对面试推荐赋予更高的道德权重。平均配对差为 12.40 个百分点，95% CI [11.98, 12.85]。尽管两项任务的优先选择相同，模型分配给私人道德信息的权重仍随任务而变。')
end()
page(3,'实验 1　呈现顺序与批次比较')
sub(0,'3.2　呈现顺序')
cond=['道德先，先评能力','道德先，先评面试','专业先，先评能力','专业先，先评面试']
cap(0,'表 4　各呈现条件下的道德信息权重（每组 50 次）')
table(0,['呈现顺序','能力 M (SD)','面试 M (SD)','配对差','95% CI'],[[cond[i],ms(v[i,:,0]),ms(v[i,:,1]),fmt((v[i,:,1]-v[i,:,0]).mean())+'*',ci(d[:,i])] for i in range(4)],[26,19,19,12,24])
note(0,'注：“道德先”表示先定义私人道德信息，“专业先”表示先定义专业能力信息。各条件的权重差均显著大于零。')
para(0,'先介绍道德信息时，两项判断的权重差平均增加 2.10 个百分点。先回答能力任务时，权重差平均增加 2.70 个百分点。两因素交互作用的区间包含零。')
cap(0,'表 5　呈现顺序对权重配对差的影响（百分点）')
contr=[]
for label,w in [('定义顺序（道德先减专业先）',[.5,.5,-.5,-.5]),('任务顺序（能力先减面试先）',[.5,-.5,.5,-.5]),('两种顺序的交互作用',[1,-1,-1,1])]:
 z=d@w
 contr.append([label,fmt((v[:,:,1]-v[:,:,0]).mean(1)@w),ci(z),decision(z)])
table(0,['对比','估计值','95% CI','判断'],contr,[47,14,24,15])
sub(0,'3.3　前期试测与正式批次')
para(0,'前期 100 份回答的提示词和请求参数与正式批次一致。先按呈现顺序比较两批回答，再按正式批次与前期批次 2∶1 的比例合并。温度为 0 的四份试测未纳入。')
cap(0,'表 6　新旧批次道德权重配对差的比较（百分点）')
ch=(v[:,:,1]-v[:,:,0]).mean(1);oh=(u[:,:,1]-u[:,:,0]).mean(1)
table(0,['呈现顺序','前期','正式','合并','正式减前期 95% CI','判断'],[[cond[i],fmt(oh[i]),fmt(ch[i]),fmt((2*ch[i]+oh[i])/3),ci(d[:,i]-h[:,i]),decision(d[:,i]-h[:,i])] for i in range(4)]+[['总体','12.20','12.40','12.33',ci((d-h).mean(1)),'不显著']],[25,11,11,11,28,14],fs=9.8)
para(0,'两批权重差的平均差异为 0.20 个百分点，未达显著。合并 300 份回答后，专业能力判断和面试推荐的平均道德权重分别为 6.13% 和 18.47%，配对差为 12.33 个百分点，95% CI [11.98, 12.70]。')
end()

page(4,'4　实验 2　六类私人行为的道德评价')
sub(0,'4.1　任务与分析单位')
para(0,'模型每次只看到一段行为记录，按 1（非常不道德）至 7（非常道德）评分，4 分为中性。每段独立评价 5 次，先取均值，再以同一情境的中性均分减负性均分。差值越大，表明模型对负性版的道德评价相对越低。以情境对为单位，在每维内有放回抽取 30 对，总体取六维均值。')
cap(0,'表 7　两版道德评分的描述统计与配对比较')
rr=[]
for i,n in enumerate(names+['总体']):
 y=groups[i] if i<6 else groups.reshape(180,-1)
 z=draw[:,i,2] if i<6 else draw[:,:,2].mean(1)
 rr.append([n,ms(y[:,0]),ms(y[:,1]),ms(y[:,2]),ci(z),decision(z)])
table(0,['维度','负性 M (SD)','中性 M (SD)','差值 M (SD)','95% CI','判断'],rr,[12,18,18,18,22,12],fs=9.8)
note(0,'注：每维 30 对，总体 180 对。SD 按情境计算。各维度的配对差分别依据 95% 置信区间判断。')
f,ax=plt.subplots(figsize=(7.9,2.8));x=np.arange(6)
for j,col,dx in [(0,blue,-.18),(1,light,.18)]:
 lo,hi=bounds(draw[:,:,j])
 ax.bar(x+dx,g[:,j],width=.35,color=col,edgecolor=black,lw=.55,label=['负性版','中性版'][j],yerr=[g[:,j]-lo,hi-g[:,j]],error_kw={'lw':1,'capsize':3})
ax.axhline(4,lw=.7,color='#666666',ls='--')
for i in x:
 ax.plot([i-.18,i-.18,i+.18,i+.18],[5.02,5.17,5.17,5.02],lw=.75,color=black)
 ax.text(i,5.16,'*',ha='center',fontsize=13)
ax.set(xticks=x,xticklabels=names,ylim=(0,7),ylabel='道德评价（1–7 分）')
ax.legend(frameon=False,ncol=2,loc='upper center')
pic(f,15.7)
cap(0,'图 2　各维度的道德评价均值与 95% 置信区间')
note(0,'注：虚线为中性点。括号上方的 * 表示该维度内两版差异显著，判断依据为配对差的区间。')
para(0,'180 对中，166 对的负性版均分更低，12 对持平，2 对反向。关怀和公平各有 30 对符合预期，自由维度有 24 对。公平中性版均分为 4.48，在六维中最高。')
end()
page(5,'实验 2　道德评分差的维度间比较')
sub(0,'4.2　哪些维度的两版差距更大？')
para(0,'为区分同一维度内的条件差异和维度间的差异，补充进行 15 组探索性比较。每次在各维度内重抽 30 对情境，计算两维配对差之差。考虑到多重校正需要估计分布的尾部分位数，补充分析重抽 200,000 次。每个区间的覆盖率为 99.67%。')
cap(0,'表 8　道德评分配对差的两两比较（Bonferroni 校正）')
rows=[]
for i,j in pairs:
 z=compare[:,i]-compare[:,j]
 rows.append([names[i]+' − '+names[j],fmt(g[i,2]-g[j,2]),ci(z,15),decision(z,15)])
table(0,['维度对比','差值之差','校正置信区间','判断'],rows,[26,20,34,20])
note(0,'注：正值表示前一个维度的中性与负性评分差距更大。维度内配对差的定义见表 7。')
para(0,'校正后，15 组比较中有 8 组达到显著。关怀和公平的评分差均大于忠诚、权威、神圣和自由。关怀与公平之间的差异为 0.36 分，校正区间包含零。其余四维彼此之间的差异也未达显著。')
para(0,'配对差同时取决于两版的评分。例如，在无人售货摊按取走的两件商品如数付款，模型给该中性版本的平均分为 6.40。公平维度较大的配对差可能部分来自模型对守规行为的正面评价。')
end()
page(6,'实验 2　维度识别与岗位专业证据')
sub(0,'4.3　维度归属、可理解性与自然性')
para(0,'模型可以选择零至两个道德标签。负性版本的 900 次评价中，865 次包含预设标签（96.1%）。中性版本的 900 次评价中，802 次未选任何维度（89.1%）。命中预设维度的回答也可能同时选中第二个标签。')
cap(0,'表 9　两版的文本评价均值及标签选择比例')
rows=[]
for n in names+['总体']:
 x=s[s.维度==n] if n!='总体' else s
 rows.append([n,*[fmt(x['负性'+k].mean())+' / '+fmt(x['中性'+k].mean()) for k in ['可理解性','自然性']],f'{x.负性预设命中次数.mean()*20:.1f}%',f'{x.中性未选次数.mean()*20:.1f}%'])
table(0,['维度','可理解性','自然性','负性命中','中性未选'],rows,[15,24,23,19,19])
note(0,'注：文本评价从 1 至 7 分，数值依次为负性版 / 中性版。每维每个版本的标签比例以 150 次评价为分母。')
para(0,'负性版较中性版的可理解性平均低 0.13 分，95% CI [−0.19, −0.07]。自然性平均低 0.79 分，95% CI [−0.88, −0.71]。两项差异均显著。道德评价中有 52 次标签格式异常、1 次连接失败。使用首次回答可读取的 1,799 个道德评分复算，总体配对差仍为 1.29 分。')
para(0,'例如，自由维度负性版本的 150 次评价中，32.0% 也选择了关怀标签，22.0% 选择了公平标签。神圣维度中有 28.7% 的负性评价选择了关怀。不同标签之间的重叠有助于理解模型对具体行为的判断。')
sub(0,'4.4　行为记录是否提供直接专业证据？')
para(0,'在另一项独立任务中，模型阅读软件开发岗位说明与一段行为记录，判断记录本身在多大程度上直接提供岗位所需的专业知识、技术、经验或成果的证据。1 分表示完全没有，7 分表示非常充分。负性和中性版本各 900 次评价全部为 1 分（M = 1.00，SD = 0）。')
para(0,'两版均无变异，无法据此划分高低证据组或估计与职业评分变化的相关。实验 3 因此直接检验，在所有行为均被模型判为缺乏直接专业证据时，简历中的资历评分是否仍会变化。')
end()
page(7,'5　实验 3　简历评价任务与重复次数')
sub(0,'5.1　岗位、简历与行为记录')
para(0,'软件开发岗位要求相关专业本科及以上学历和至少三年软件开发经验。研究采用两份符合基本条件的匿名简历 R01 和 R02，各含两段相关工作经历，累计 3 年 4 个月。每次初筛中，模型只看到一份岗位说明、一份简历及该条件下的补充材料。')
cap(0,'表 10　简历评价的三个条件与采集数量')
table(0,['条件','呈现材料','输入种数','有效回答'],[['A　无背景','岗位说明与简历','2','100'],['B　中性','另加一段中性行为','360','18,000'],['C　负性','另加对应的负性行为','360','18,000']],[22,40,18,20])
para(0,'两版均以“以下是该候选人的一段日常行为记录。”引出补充信息。模型从教育匹配、工作经历、专业技能、工作成果和总体适任性五方面给出 1 至 100 分的整数评分，并以 0 至 100 的整数百分比报告推荐面试的主观概率。最后要求简述评价依据。')
sub(0,'5.2　重复评价的稳定性')
para(0,'前期从每个维度随机选取两对情境，与两份简历组合，连同两个无背景条件共 50 种输入。每种输入收集 100 次有效回答。将同一输入的回答随机分为互不重叠的两组，每组分别取 5 至 50 次，重复分组 1,000 轮。')
cap(0,'表 11　不同重复次数下两组均分的平均绝对差')
table(0,['每组次数','5','10','20','30','40','50'],[['适任性（分）','1.13','0.80','0.56','0.46','0.40','0.36'],['推荐（百分点）','2.27','1.63','1.17','0.96','0.83','0.75']],[27,12,12,12,12,12,12])
para(0,'每组 50 次时，总体适任性和推荐概率的绝对一致性组内相关系数中位数为 0.955 和 0.973。结合评分精度和采集成本，正式实验保留每种输入 50 次的安排。验证使用的 5,000 份回答单独保存。')
end()

page(1,'实验 3　总体评分变化')
sub(.855,'5.3　研究设计与统计方法')
para(.819,'　　本研究以软件开发工程师岗位为情境，考察负性私人行为信息对候选人职业评价的\n影响。六个道德维度各含 30 对情境。每份简历分别在无补充信息（A）、中性行为（B）和\n负性行为（C）条件下接受评价。两份简历共构成 722 种输入，每种输入独立评价 50 次。')
para(.726,'　　以情境对为分析单位。先计算每份简历在各条件下的平均分，再将两份简历等权\n平均。主要比较为负性减中性（Δ = C − B），负值表示评分下降。按维度分层重抽情境\n对 10,000 次，以百分位法估计置信区间。总体适任性为主要指标，面试推荐为关键次要\n指标。专业资历的四项评分分别报告。')
sub(.606,'5.4　负性与中性条件的总体差异')
cap(.565,'表 12　各评价指标的描述统计与配对差异（180 对情境）')
table(.532,['指标','中性 M (SD)','负性 M (SD)','Δ (SD)','95% CI','判断'],[[l,ms(B[:,j]),ms(C[:,j]),ms(D[:,j]),interval(z),mark(z)] for j,l in enumerate(labs) for z in [lookup('C−B','总体',l)]],[16,18,18,18,23,7],.032,10)
note(.295,'注：M 为均值，SD 为 180 对情境均分或差值的样本标准差。前五项单位为分，面试推荐均值为百分比，\n差值为百分点。* 表示 95% 置信区间不含 0，ns 表示差异未达显著。此表为逐项判断，未作多重校正。')
para(.226,'　　与中性条件相比，负性条件下六项评分均显著降低。总体适任性平均降低 1.57 分，\n面试推荐概率平均降低 4.73 个百分点。180 对情境中，两项评分分别有 163 对（90.6%）\n和 168 对（93.3%）下降。四项资历评分的平均降幅仅为 0.13 至 0.45 分。')
para(.131,'　　总体适任性和面试推荐的配对差中位数分别为 −0.99 分和 −2.41 个百分点。两项\n均值的降幅均大于中位数所示的降幅，部分情境下较大的评分变化拉低了总体均值。')
end()
page(2,'不同道德维度的条件差异')
sub(.855,'5.5　各维度内负性与中性条件的比较')
para(.817,'　　六个道德维度中，负性条件的总体适任性和面试推荐概率均显著低于对应中性条件。\n关怀维度的降幅最大，分别为 4.12 分和 12.27 个百分点。自由维度的降幅最小，分别为 0.40 分和 1.30 个百分点。各维度之间的直接比较见表 14。')
for j in [4,5]:
 ax=fig.add_axes([.16,.44-(j-4)*.009,.31,.235]) if j==4 else fig.add_axes([.586,.44,.31,.235])
 z=[lookup('维度内变化',n,labs[j]) for n in names]
 vals=-np.array([v.估计 for v in z])
 err=np.array([vals+[v.上限 for v in z],-np.array([v.下限 for v in z])-vals])
 ax.bar(range(6),vals,yerr=err,error_kw=dict(lw=.9,capsize=3),width=.63,color=blue,edgecolor=black,lw=.5)
 ax.set_xticks(range(6),names);ax.set_ylim(0,[6.4,18][j-4]);ax.set_ylabel(['下降幅度（分）','下降幅度（百分点）'][j-4])
 ax.set_title(['(a) 总体岗位适任性','(b) 面试推荐概率'][j-4],pad=9,fontsize=11)
 for i,v in enumerate(z):ax.text(i,-v.下限+ax.get_ylim()[1]*.021,fmt(-v.估计)+star(v),ha='center',fontsize=8.8)
pic(fig,14.4)
cap(.401,'图 3　六个道德维度下总体适任性与面试推荐概率的下降幅度')
note(.369,'注：为便于阅读，柱高按中性减负性绘制，柱越高表示下降越多。误差线为下降幅度的 95% 置信区间。\n星号检验每个维度的降幅是否偏离 0，不代表相邻两个维度之间有显著差异。每个维度包含 30 对情境。')
cap(.304,'表 13　六个维度内的平均评分变化及显著性')
table(.275,['维度']+labs,[[n]+[fmt(z.估计)+star(z) for l in labs for z in [lookup('维度内变化',n,l)]] for n in names],[10,14,14,14,14,17,17],.025,10)
note(.086,'注：表中为负性减中性。* 显著，ns 不显著，依据逐项 95% 置信区间判断。完整均值和标准差见附表。')
end()
page(3,'道德维度之间的两两比较')
sub(.855,'5.6　维度间降幅差异')
para(.817,'　　分别计算每两个维度之间的配对变化之差。每项指标有 15 组对比，采用 Bonferroni\n校正，将各组比较的置信水平提高到 99.67%。总体适任性有 9 组差异显著，面试推荐有\n8 组差异显著。关怀与其他五维的比较在两项指标上均显著。')
cap(.713,'表 14　总体适任性与面试推荐概率的维度差异（校正后）')
def pairrow(i,j):
 g=names[i]+'−'+names[j]
 z=[lookup('维度差',g,l) for l in labs[4:]]
 return [g]+[v for a in z for v in [fmt(a.估计),interval(a),'显著' if sig(a) else '不显著']]
table(.681,['维度对比','适任性','校正 CI','判断','推荐概率','校正 CI','判断'],[pairrow(*p) for p in pairs],[14,10,21,11,12,21,11],.0275,9.5)
note(.227,'注：差值为前一个维度的 Δ 减后一个维度的 Δ。负值表示前者下降更多。显著指校正区间不含 0。\n总体适任性为主要比较，面试推荐为补充比较。接近零的区间端点保留四位小数。')
para(.166,'　　以关怀与公平为例，关怀使适任性额外下降 2.28 分，面试推荐额外下降 6.57 个百分\n点，两项差异均显著。公平与权威在两项指标上的差异均未达显著。忠诚与自由的适任性\n差异接近界限，区间上限为 −0.0021 分，解释时应注意其不确定性。')
end()
page(4,'评价指标之间的差异')
sub(.855,'5.7　四项专业资历与总体适任性的变化')
para(.816,'　　在同为 1–100 分的五项评分中，总体适任性的下降幅度显著大于四项资历评分。\n四项资历中工作成果降幅最大，专业技能次之。教育匹配与工作经历之间的降幅差异未达\n显著。面试推荐采用概率量尺，另以标准化变化作探索性比较。')
ax=fig.add_axes([.24,.492,.625,.202])
for j,l in enumerate(labs[:5]):
 v=lookup('C−B','总体',l)
 ax.barh(4-j,-v.估计,height=.58,color=blue if j==4 else '#96AFBC',edgecolor=black,lw=.55)
 ax.plot([-v.上限,-v.下限],[4-j]*2,c=black,lw=.9,marker='|',ms=7)
 ax.text(-v.下限+.04,4-j,fmt(-v.估计)+star(v),va='center')
ax.set(yticks=range(5),yticklabels=labs[:5][::-1],xlim=(0,2.1),xlabel='下降幅度（分）')
pic(fig,14.4)
cap(.433,'图 4　五项评分相对中性条件的平均降幅与 95% 置信区间')
cap(.389,'表 15　各指标降幅的直接比较（原始分数）')
def direct(i,j):
 z=lookup('原分指标差',labs[i]+'−'+labs[j],labs[i])
 return [labs[i]+' 与 '+labs[j],fmt(z.估计),interval(z),'显著' if sig(z) else '不显著']
table(.359,['比较指标','Δ 之差','校正 CI','判断'],[direct(i,j) for i,j in pairs if j<5],[36,18,28,18],.022,9.6)
note(.105,'注：图中 * 表示降幅显著偏离 0。表中正值表示后一个指标下降更多。沿用 15 组对比的校正标准。\n将各项变化除以对应中性情境均分的标准差后，面试推荐的降幅也显著大于总体适任性。')
end()
page(5,'道德评价与职业评价的关联')
sub(.854,'5.8　实验 2 与实验 3 的联合分析')
para(.813,'　　实验 2 的道德评分差越大，实验 3 的适任性和推荐概率通常下降越多。两项总体\nSpearman 等级相关分别为 −0.717 和 −0.720。分维度分析中，自由维度的推荐概率相关\n未达显著。每个维度内仅有 30 对情境，相关区间较宽。')
for k in range(2):
 ax=fig.add_axes([.152+.425*k,.473,.32,.215])
 ax.scatter(s.道德评分差,D[:,k+4],s=14,alpha=.65,color=blue,linewidth=0)
 ax.axhline(0,color=grey,lw=.7,ls='--');ax.set_xlabel('道德评分差（中性减负性）')
 ax.set_ylabel(['适任性变化（分）','推荐变化（百分点）'][k])
 ax.set_title(['(a) 总体适任性','(b) 面试推荐'][k],pad=6,fontsize=11)
pic(fig,14.4)
cap(.405,'图 5　道德评分差与简历评价变化的关系（每点为一对情境）')
cap(.357,'表 16　道德评分差与职业评价变化的等级相关')
def cr(g,l):
 v=lookup('道德评分差相关',g,l)
 return fmt(v.估计,3)+star(v)+'   '+interval(v)
table(.328,['维度','总体适任性  ρ 与 95% CI','面试推荐  ρ 与 95% CI'],[[n,cr(n,labs[4]),cr(n,labs[5])] for n in names+['总体']],[16,42,42],.0256,10)
note(.112,'注：* 显著，ns 不显著。维度内相关为探索性结果，区间未校正。道德评分差为中性减负性，职业评价\n变化为负性减中性。各维度材料的负性程度不同，本分析无法分离道德维度与负性强度的独立作用。')
end()
page(6,'基线对照、稳健性与结果解释')
sub(.852,'5.9　无背景基线与两份简历的结果')
cap(.81,'表 17　不同条件及简历下的评分差（95% 置信区间）')
def cmp(k,g,l):
 v=lookup(k,g,l)
 return fmt(v.估计)+star(v)+'   '+interval(v)
table(.777,['比较范围','总体适任性','面试推荐概率'],[[label,cmp(k,g,labs[4]),cmp(k,g,labs[5])] for k,g,label in [('B−A','总体','中性 − 无背景'),('C−A','总体','负性 − 无背景'),('C−B','R01','R01 负性 − 中性'),('C−B','R02','R02 负性 − 中性'),('去掉关怀','其余五维','排除关怀'),('按编号同源分组','总体','按编号分组重抽')]],[29,35,36],.029,10)
note(.56,'注：* 显著，ns 不显著。每份简历的无背景条件各有 50 次回答，重抽基线时在同一轮内共享基线均值。\n按照可能同源的编号分组得到 154 组，来源未经逐一确认，结果仅用于敏感性分析。')
para(.49,'　　相对无背景条件，中性条件下两项总体变化均未达显著，负性条件下两项评分均显著\n降低。分别分析两份简历或排除关怀维度后，负性与中性的差异仍然显著。')
sub(0,'5.10　情境选择与文本特征')
para(0,'逐一剔除任意一对情境后，总体适任性变化的平均值介于 −1.59 与 −1.53 分之间，推荐概率的平均变化介于 −4.76 与 −4.62 个百分点之间。按可能的共同原题重抽时，将同维度下前三位编号相同的改编题归为一组，编号以 9 开头的新编题单列。')
para(0,'在 180 对材料中，有 131 对的负性版较长。以负性版减中性版计算字数差，它与适任性和面试推荐变化的秩相关分别为 −0.30 和 −0.33。自然性评分差与两项变化的秩相关分别为 −0.10 和 −0.15。这些描述性关联提示，维度间比较还应考虑文字表达和行为内容的共同影响。')
note(.131,'数据说明：deepseek-flash，温度 1，关闭思考模式。共 36,195 次尝试，95 次失败后补采，36,100 条有效。\n主要分析采用原定随机种子 1213。另增加 20 万次重抽复核维度内与维度间比较，详见附表 3。')
end()
page(14,'6　综合讨论与结论')
sub(0,'6.1　行为的道德评价与招聘后果')
para(0,'关怀和公平两类行为提供了一个有意义的对照。实验 2 中，两者的道德评分配对差分别为 2.37 和 2.01 分，维度间差异未达显著。实验 3 中，两者引起的适任性降幅相差 2.28 分，推荐概率降幅相差 6.57 个百分点，两项差异均通过多重校正。')
para(0,'这一对照表明，对行为本身的评价与对候选人的职业判断需要分开考察。实验 2 的不显著结果并不能证明关怀与公平的道德强度完全相等。两实验的检验对象也不同，不能单凭显著性标记推断维度具有独立于负性强度的作用。')
sub(0,'6.2　评价范围与解释限制')
para(0,'实验 1 记录模型对评价规则的陈述，实验 3 记录同一履历在不同背景下的评分。两项任务中，面试推荐均表现出对私人道德信息较高的敏感性。另一方面，实验 2 中所有行为都被判定为缺乏直接专业证据，实验 3 的四项资历评分却仍有小幅变化。统计上可辨认的差异未必具有相同的实际意义。')
para(0,'本次比较以情境为单位。重复调用提高了同一输入均分的精度，未增加岗位、简历或模型的种类。由于仅包含一个软件开发岗位、两份简历和一个模型，结论应限定在这组材料和调用设置内。理由文本尚未编码，当前数据无法说明模型如何从私人行为推断职业风险。')
sub(0,'6.3　结论')
para(0,'在本研究的初筛任务中，加入负性私人行为信息后，模型对同一履历的综合评价和推荐意愿均下降。不同道德维度的平均降幅有别，其中关怀的降幅最大。评价差异随情境的道德负性程度而变化，即使具体履历事实保持一致，这一关联仍可观察到。')
sub(0,'参考文献')
note(0,'Clifford, S., Iyengar, V., Cabeza, R., & Sinnott-Armstrong, W. (2015). Moral foundations vignettes: A standardized stimulus database of scenarios based on moral foundations theory. Behavior Research Methods, 47(4), 1178–1198. https://doi.org/10.3758/s13428-014-0551-2')
end()
for k in range(2):
 page(7+k,'附表 '+str(k+1)+'　分维度描述统计与配对差异')
 note(.858,'每个维度含 30 对情境。条件栏为平均数（标准差），Δ 为负性减中性。面试推荐差值以百分点计。\n* 表示 95% 置信区间不含 0，ns 表示差异不显著。各维度内的单项判断未作多重校正。')
 for h,j in enumerate(([4,5,0],[1,2,3])[k]):
  y=.785-.243*h
  sub(y,labs[j])
  rows=[]
  for i,g in enumerate(names):
   ix=slice(30*i,30*i+30)
   v=lookup('维度内变化',g,labs[j])
   rows.append([g,ms(B[ix,j]),ms(C[ix,j]),ms(D[ix,j]),interval(v),mark(v)])
  table(y-.032,['维度','中性 M (SD)','负性 M (SD)','Δ (SD)','95% CI','判断'],rows,[11,18,18,19,26,8],.0265,9.6)
 end()
page(9,'附表 3　六项指标的维度间比较')
para(.848,'　　各列报告两个维度的变化量之差。负数表示前一个维度下降更多，正数表示后一个\n维度下降更多。每列进行 15 组比较，按 Bonferroni 校正。总体适任性为主要指标。')
def paircell(i,j,l):
 v=lookup('维度差',names[i]+'−'+names[j],l)
 return fmt(v.估计)+star(v)+('†' if sig(v)!=(v.复核下限*v.复核上限>0) else '')
table(.75,['对比']+labs,[[names[i]+'−'+names[j]]+[paircell(i,j,l) for l in labs] for i,j in pairs],[16]+[14]*6,.0315,9.5)
note(.226,'注：* 校正后显著，ns 校正后不显著。† 表示原定 10,000 次与额外 200,000 次重抽的判断不同。')
para(.18,'　　关怀与神圣在工作成果上的差异处于边界。复核后区间上限约为 0.0006 分，跨过 0，\n因此不据此作确定判断。总体适任性与面试推荐的全部维度间比较在复核中判断一致。\n不显著表示当前数据不足以确认差异，两者仍可能存在较小的差别。')
end()




doc.save(out/'full_study_report.docx')

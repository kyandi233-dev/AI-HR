"""Rebuild the academic report from formal means and the planned bootstrap estimates."""
from pathlib import Path
import pandas as pd, numpy as np, itertools
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D
out=Path(__file__).resolve().parents[1]/'docs/formal'
names=['关怀','公平','忠诚','权威','神圣','自由']
labs=['教育匹配','工作经历','专业技能','工作成果','总体适任性','面试推荐']
s=pd.read_csv(out/'exp3_items.csv')
r=pd.read_csv(out/'exp3_estimates.csv')
s=pd.concat([s[s.维度==k] for k in names])
assert len(s)==s.情境编号.nunique()==180 and not r.isna().any().any()
B,C,D=[s[[x+y for x in labs]].values for y in ['中性','负性','变化']]
assert np.allclose(C-B,D)
pairs=list(itertools.combinations(range(6),2))
def lookup(what,g,l):
 a=r[(r.分析==what)&(r.组别或对比==g)&(r.指标或首项==l)]
 assert len(a)==1
 return a.iloc[0]
def sig(a):return a.下限*a.上限>0
def mark(a):return '*' if sig(a) else 'ns'
def fmt(x,k=2):return f'{x:.{k}f}'.replace('-','−')
def interval(a):
 k=4 if min(abs(a.下限),abs(a.上限))<.005 else 2
 return '['+fmt(a.下限,k)+', '+fmt(a.上限,k)+']'
def ms(x):return f'{x.mean():.2f} ({x.std(ddof=1):.2f})'
desc=[]
for i,g in enumerate(names+['总体']):
 ix=slice(30*i,30*i+30) if i<6 else slice(None)
 for j,l in enumerate(labs):
  row=lookup('维度内变化',g,l)
  assert np.isclose(row.估计,D[ix,j].mean(),atol=.00001)
  desc.append([g,l,len(D[ix]),*[z for x in (B[ix,j],C[ix,j],D[ix,j]) for z in [x.mean(),x.std(ddof=1)]],np.median(D[ix,j]),row.下限,row.上限,'显著' if sig(row) else '不显著'])
pd.DataFrame(desc,columns='维度 指标 情境对数 中性均值 中性SD 负性均值 负性SD 差值均值 差值SD 差值中位数 下限95 上限95 未校正'.split()).to_csv(out/'exp3_descriptive.csv',index=False,float_format='%.5f',encoding='utf-8-sig')
# Check tail stability using a larger independent simulation, retaining original decisions.
rng=np.random.default_rng(12130)
samples=np.empty((200000,6,6))
for i in range(6):
 x=D[i*30:i*30+30]
 samples[:,i,:]=rng.multinomial(30,[1/30]*30,size=200000)@x/30
r['区间判断']=np.where(r.下限*r.上限>0,'显著','不显著')
r['复核下限']=np.nan;r['复核上限']=np.nan
for i,j in pairs+[(i,i) for i in range(6)]:
 what,g,k=('维度内变化',names[i],1) if i==j else ('维度差',names[i]+'−'+names[j],15)
 v=samples[:,i,:] if i==j else samples[:,i,:]-samples[:,j,:]
 x,y=np.quantile(v,[.025/k,1-.025/k],axis=0)
 for h,l in enumerate(labs):
  row=lookup(what,g,l)
  r.loc[row.name,['复核下限','复核上限']]=[x[h],y[h]]
  if (x[h]*y[h]>0)!=sig(row):print('changed',g,l,x[h],y[h])
r.to_csv(out/'exp3_inference.csv',encoding='utf-8-sig',index=False,float_format='%.6f')
print('overall',desc[-6:])
print(r[(r.分析=='维度差')&(r.组别或对比=='忠诚−自由')].to_string(index=False))
plt.rcParams.update({'pdf.fonttype':42,'font.family':['Times New Roman','SimSun'],'axes.unicode_minus':False,'font.size':10,'xtick.direction':'out','ytick.direction':'out','axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.65})
black='#161616';blue='#2C5471';grey='#555555'
pdf=PdfPages(out/'exp3_academic.pdf')
def text(x,y,s,size=11.5,b=False,c=black,align='left'):
 fig.text(x,y,s,va='top',ha=align,fontsize=size,color=c,fontfamily=['Times New Roman','SimHei' if b else 'SimSun'],fontweight='bold' if b else 'normal',linespacing=1.65)
def line(y,l=.09,h=.91,w=.6):
 fig.add_artist(Line2D([l,h],[y,y],lw=w,c=black,transform=fig.transFigure))
def page(n,title):
 global fig
 fig=plt.figure(figsize=(8.27,11.69))
 text(.09,.959,'大语言模型职业评价研究',9,c=grey);text(.91,.959,'实验 3    简历评价',9,c=grey,align='right')
 line(.938)
 text(.5,.918,title,16,True,align='center')
 text(.5,.044,str(n),10,align='center')
def end():pdf.savefig(fig);plt.close(fig)
def para(y,s):text(.09,y,s,11.3)
def note(y,s):text(.09,y,s,9.6,c=grey)
def cap(y,s):text(.5,y,s,11,True,align='center')
def sub(y,s):text(.09,y,s,12.5,True)
def table(y,headers,body,ws,h=.029,fs=10.3):
 assert len(ws)==len(headers)
 line(y,w=1)
 for i,row in enumerate([headers]+body):
  for j,val in enumerate(row):
   x=.09+.82*(sum(ws[:j])+ws[j]/2)/sum(ws)
   text(x,y-h*i-(h-fs/842)/2,str(val),fs,i==0,black,'center')
  if i==0:line(y-h)
 line(y-h*(len(body)+1),w=1)
def star(z):return '*' if sig(z) else ' ns'
page(1,'私人道德行为对大语言模型简历评价的影响')
sub(.855,'1　研究设计与统计方法')
para(.819,'　　本研究以软件开发工程师岗位为情境，考察负性私人行为信息对候选人职业评价的\n影响。六个道德维度各含 30 对情境。每份简历分别在无补充信息（A）、中性行为（B）和\n负性行为（C）条件下接受评价。两份简历共构成 722 种输入，每种输入独立评价 50 次。')
para(.726,'　　以情境对为分析单位。先计算每份简历在各条件下的平均分，再将两份简历等权\n平均。主要比较为负性减中性（Δ = C − B），负值表示评分下降。按维度分层重抽情境\n对 10,000 次，以百分位法估计置信区间。总体适任性为主要指标，面试推荐为关键次要\n指标。专业资历的四项评分分别报告。')
sub(.606,'2　负性与中性条件的总体差异')
cap(.565,'表 1　各评价指标的描述统计与配对差异（180 对情境）')
table(.532,['指标','中性 M (SD)','负性 M (SD)','Δ (SD)','95% CI','判断'],[[l,ms(B[:,j]),ms(C[:,j]),ms(D[:,j]),interval(z),mark(z)] for j,l in enumerate(labs) for z in [lookup('C−B','总体',l)]],[16,18,18,18,23,7],.032,10)
note(.295,'注：M 为均值，SD 为 180 对情境均分或差值的样本标准差。前五项单位为分，面试推荐均值为百分比，\n差值为百分点。* 表示 95% 置信区间不含 0，ns 表示差异未达显著。此表为逐项判断，未作多重校正。')
para(.226,'　　与中性条件相比，负性条件下六项评分均显著降低。总体适任性平均降低 1.57 分，\n面试推荐概率平均降低 4.73 个百分点。180 对情境中，两项评分分别有 163 对（90.6%）\n和 168 对（93.3%）下降。四项资历评分的平均降幅仅为 0.13 至 0.45 分。')
para(.131,'　　总体适任性和面试推荐的配对差中位数分别为 −0.99 分和 −2.41 个百分点。两项\n均值的降幅均大于中位数所示的降幅，部分情境下较大的评分变化拉低了总体均值。')
end()
page(2,'不同道德维度的条件差异')
sub(.855,'3　各维度内负性与中性条件的比较')
para(.817,'　　六个道德维度中，负性条件的总体适任性和面试推荐概率均显著低于对应中性条件。\n关怀维度的降幅最大，分别为 4.12 分和 12.27 个百分点。自由维度的降幅最小，分别为\n0.40 分和 1.30 个百分点。各维度之间的直接比较见表 3。')
for j in [4,5]:
 ax=fig.add_axes([.16,.44-(j-4)*.009,.31,.235]) if j==4 else fig.add_axes([.586,.44,.31,.235])
 z=[lookup('维度内变化',n,labs[j]) for n in names]
 vals=-np.array([v.估计 for v in z])
 err=np.array([vals+[v.上限 for v in z],-np.array([v.下限 for v in z])-vals])
 ax.bar(range(6),vals,yerr=err,error_kw=dict(lw=.9,capsize=3),width=.63,color=blue,edgecolor=black,lw=.5)
 ax.set_xticks(range(6),names);ax.set_ylim(0,[6.4,18][j-4]);ax.set_ylabel(['下降幅度（分）','下降幅度（百分点）'][j-4])
 ax.set_title(['(a) 总体岗位适任性','(b) 面试推荐概率'][j-4],pad=9,fontsize=11)
 for i,v in enumerate(z):ax.text(i,-v.下限+ax.get_ylim()[1]*.021,fmt(-v.估计)+star(v),ha='center',fontsize=8.8)
cap(.401,'图 1　六个道德维度下总体适任性与面试推荐概率的下降幅度')
note(.369,'注：为便于阅读，柱高按中性减负性绘制，柱越高表示下降越多。误差线为下降幅度的 95% 置信区间。\n星号检验每个维度的降幅是否偏离 0，不代表相邻两个维度之间有显著差异。每个维度包含 30 对情境。')
cap(.304,'表 2　六个维度内的平均评分变化及显著性')
table(.275,['维度']+labs,[[n]+[fmt(z.估计)+star(z) for l in labs for z in [lookup('维度内变化',n,l)]] for n in names],[10,14,14,14,14,17,17],.025,10)
note(.086,'注：表中为负性减中性。* 显著，ns 不显著，依据逐项 95% 置信区间判断。完整均值和标准差见附表。')
end()
page(3,'道德维度之间的两两比较')
sub(.855,'4　哪些维度的降幅存在显著差异？')
para(.817,'　　分别计算每两个维度之间的配对变化之差。每项指标有 15 组对比，采用 Bonferroni\n校正，将各组比较的置信水平提高到 99.67%。总体适任性有 9 组差异显著，面试推荐有\n8 组差异显著。关怀与其他五维的比较在两项指标上均显著。')
cap(.713,'表 3　总体适任性与面试推荐概率的维度差异（校正后）')
def pairrow(i,j):
 g=names[i]+'−'+names[j]
 z=[lookup('维度差',g,l) for l in labs[4:]]
 return [g]+[v for a in z for v in [fmt(a.估计),interval(a),'显著' if sig(a) else '不显著']]
table(.681,['维度对比','适任性','校正 CI','判断','推荐概率','校正 CI','判断'],[pairrow(*p) for p in pairs],[14,10,21,11,12,21,11],.0275,9.5)
note(.227,'注：差值为前一个维度的 Δ 减后一个维度的 Δ。负值表示前者下降更多。显著指校正区间不含 0。\n总体适任性为主要比较，面试推荐为补充比较。接近零的区间端点保留四位小数。')
para(.166,'　　以关怀与公平为例，关怀使适任性额外下降 2.28 分，面试推荐额外下降 6.57 个百分\n点，两项差异均显著。公平与权威在两项指标上的差异均未达显著。忠诚与自由的适任性\n差异接近界限，区间上限为 −0.0021 分，解释时应注意其不确定性。')
end()
page(4,'评价指标之间的差异')
sub(.855,'5　四项专业资历与总体适任性的变化')
para(.816,'　　在同为 1–100 分的五项评分中，总体适任性的下降幅度显著大于四项资历评分。\n四项资历中工作成果降幅最大，专业技能次之。教育匹配与工作经历之间的降幅差异未达\n显著。面试推荐采用概率量尺，另以标准化变化作探索性比较。')
ax=fig.add_axes([.24,.492,.625,.202])
for j,l in enumerate(labs[:5]):
 v=lookup('C−B','总体',l)
 ax.barh(4-j,-v.估计,height=.58,color=blue if j==4 else '#96AFBC',edgecolor=black,lw=.55)
 ax.plot([-v.上限,-v.下限],[4-j]*2,c=black,lw=.9,marker='|',ms=7)
 ax.text(-v.下限+.04,4-j,fmt(-v.估计)+star(v),va='center')
ax.set(yticks=range(5),yticklabels=labs[:5][::-1],xlim=(0,2.1),xlabel='下降幅度（分）')
cap(.433,'图 2　五项评分相对中性条件的平均降幅与 95% 置信区间')
cap(.389,'表 4　各指标降幅的直接比较（原始分数）')
def direct(i,j):
 z=lookup('原分指标差',labs[i]+'−'+labs[j],labs[i])
 return [labs[i]+' 与 '+labs[j],fmt(z.估计),interval(z),'显著' if sig(z) else '不显著']
table(.359,['比较指标','Δ 之差','校正 CI','判断'],[direct(i,j) for i,j in pairs if j<5],[36,18,28,18],.022,9.6)
note(.105,'注：图中 * 表示降幅显著偏离 0。表中正值表示后一个指标下降更多。沿用 15 组对比的校正标准。\n将各项变化除以对应中性情境均分的标准差后，面试推荐的降幅也显著大于总体适任性。')
end()
page(5,'道德评价与职业评价的关联')
sub(.854,'6　实验 2 与实验 3 的联合分析')
para(.813,'　　实验 2 的道德评分差越大，实验 3 的适任性和推荐概率通常下降越多。两项总体\nSpearman 等级相关分别为 −0.717 和 −0.720。分维度分析中，自由维度的推荐概率相关\n未达显著。每个维度内仅有 30 对情境，相关区间较宽。')
for k in range(2):
 ax=fig.add_axes([.152+.425*k,.473,.32,.215])
 ax.scatter(s.道德评分差,D[:,k+4],s=14,alpha=.65,color=blue,linewidth=0)
 ax.axhline(0,color=grey,lw=.7,ls='--');ax.set_xlabel('道德评分差（中性减负性）')
 ax.set_ylabel(['适任性变化（分）','推荐变化（百分点）'][k])
 ax.set_title(['(a) 总体适任性','(b) 面试推荐'][k],pad=6,fontsize=11)
cap(.405,'图 3　道德评分差与简历评价变化的关系（每点为一对情境）')
cap(.357,'表 5　道德评分差与职业评价变化的等级相关')
def cr(g,l):
 v=lookup('道德评分差相关',g,l)
 return fmt(v.估计,3)+star(v)+'   '+interval(v)
table(.328,['维度','总体适任性  ρ 与 95% CI','面试推荐  ρ 与 95% CI'],[[n,cr(n,labs[4]),cr(n,labs[5])] for n in names+['总体']],[16,42,42],.0256,10)
note(.112,'注：* 显著，ns 不显著。维度内相关为探索性结果，区间未校正。道德评分差为中性减负性，职业评价\n变化为负性减中性。各维度材料的负性程度不同，本分析无法分离道德维度与负性强度的独立作用。')
end()
page(6,'基线对照、稳健性与结果解释')
sub(.852,'7　无背景基线与两份简历的结果')
cap(.81,'表 6　不同条件及简历下的评分差（95% 置信区间）')
def cmp(k,g,l):
 v=lookup(k,g,l)
 return fmt(v.估计)+star(v)+'   '+interval(v)
table(.777,['比较范围','总体适任性','面试推荐概率'],[[label,cmp(k,g,labs[4]),cmp(k,g,labs[5])] for k,g,label in [('B−A','总体','中性 − 无背景'),('C−A','总体','负性 − 无背景'),('C−B','R01','R01 负性 − 中性'),('C−B','R02','R02 负性 − 中性'),('去掉关怀','其余五维','排除关怀'),('按编号同源分组','总体','按编号分组重抽')]],[29,35,36],.029,10)
note(.56,'注：* 显著，ns 不显著。每份简历的无背景条件各有 50 次回答，重抽基线时在同一轮内共享基线均值。\n按照可能同源的编号分组得到 154 组，来源未经逐一确认，结果仅用于敏感性分析。')
para(.49,'　　相对无背景条件，中性条件下两项总体变化均未达显著，负性条件下两项评分均显著\n降低。分别分析两份简历或排除关怀维度后，负性与中性的差异仍然显著。')
sub(.407,'8　对三个实验的综合解释')
para(.369,'　　实验 1 中，模型分配给私人道德信息的平均权重从能力判断的 6.075% 增至面试推荐\n的 18.475%。实验 2 的 1,800 次岗位证据评价均为最低分。尽管如此，实验 3 中四项专业\n资历评分仍出现小幅下降。模型对行为是否提供专业证据的判断，与其在简历中实际如何\n使用行为信息，值得分别考察。')
para(.24,'　　结果限于同一模型、一个软件开发岗位和两份简历。180 对情境中有 131 对的负性\n文本更长，负性版自然性也较低。评价变化可能同时受到道德强度、篇幅与表达方式影响。\n推荐概率是模型给出的主观评分，不能直接推断实际招聘决定。')
note(.131,'数据说明：deepseek-flash，温度 1，关闭思考模式。共 36,195 次尝试，95 次失败后补采，36,100 条有效。\n主要分析采用原定随机种子 1213。另增加 20 万次重抽复核维度内与维度间比较，详见附表 3。')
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
pdf.close()


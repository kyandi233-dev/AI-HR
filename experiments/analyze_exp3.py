from pathlib import Path as P
import pandas as pd,numpy as np,itertools
from scipy.stats import spearmanr
from hashlib import sha256
root=P(__file__).resolve().parents[1]
out=root/'docs/formal'
path=root/'experiments/exp_3_hiring/results/exp3_six_foundations_main001/data/software_developer/results.csv'
names=['关怀','公平','忠诚','权威','神圣','自由']
labs=['教育匹配','工作经历','专业技能','工作成果','总体适任性','面试推荐']
cols='education_fit work_experience professional_skills accomplishments overall_suitability interview_probability'.split()
s=pd.read_csv(out/'exp2_items.csv').set_index('情境编号')
s=pd.concat([s[s.维度==f] for f in names])
df=pd.read_csv(path,keep_default_na=False,low_memory=False)
t=df[df.status=='ok'].copy()
assert t.task_id.is_unique and len(t)==36100 and len(df)==36195 and s.index.is_unique
assert set(t.rating_scale)=={'1_100'} and t.reason.str.strip().ne('').all()
assert t.groupby(['condition','pair_id','resume_id']).size().eq(50).all()
t[cols]=t[cols].astype(float)
for cond,k in [('B','中性原文'),('C','负性原文')]:
 q=t[t.condition==cond]
 assert q.stimulus_sha256.eq(q.pair_id.map(s[k].apply(lambda u:sha256(u.encode()).hexdigest()))).all()
a=t[t.condition=='A'].sort_values(['resume_id','repeat'])[cols].values.reshape(2,50,6)
b,c=[t[t.condition==z].groupby(['pair_id','resume_id'])[cols].mean().reindex(pd.MultiIndex.from_product([s.index,['R01','R02']])).values.reshape(180,2,6) for z in 'BC']
assert np.isfinite(c+b).all()
B,C=b.mean(1),c.mean(1)
D=C-B
X=s.道德评分差.values
rng=np.random.default_rng(1213)
W=np.hstack([rng.multinomial(30,[1/30]*30,size=10000) for _ in names]).astype(float)
dim=lambda x:x.reshape(6,30,-1).mean(1)
F=dim(D)
bs=np.stack([W[:,i:i+30]@D[i:i+30]/30 for i in range(0,180,30)],axis=1)
avg=W@D/180
Aboot=np.stack([rng.multinomial(50,[.02]*50,size=10000)@x/50 for x in a],1)
sd=B.std(0,ddof=1)
sdb=np.sqrt((W@(B*B)-(W@B)**2/180)/179)
def ci(z,k=1):return np.quantile(z,[.025/k,1-.025/k],axis=0)
def rho(x,y,w):
 def rank(v):
  _,ind=np.unique(v.round(8),return_inverse=True)
  counts=w@np.eye(ind.max()+1)[ind]
  return (counts.cumsum(1)-counts*.5)[:,ind]-w.sum(1)[:,None]/2
 u,v=rank(x),rank(y)
 return np.sum(w*u*v,1)/np.sqrt(np.sum(w*u*u,1)*np.sum(w*v*v,1))
res=[]
def add(kind,group,j,v,z,k=1):
 lo,hi=ci(z,k)
 res.append([kind,group,labs[j],v,lo,hi,100-5/k])
for g,(yr,zr,ar,abr) in enumerate([(b[:,0],c[:,0],a[0].mean(0),Aboot[:,0]),(b[:,1],c[:,1],a[1].mean(0),Aboot[:,1]),(B,C,a.mean((0,1)),Aboot.mean(1))]):
 for j in range(6):
  for title,est,draw in [('A',ar,abr),('B',yr.mean(0),W@yr/180),('C',zr.mean(0),W@zr/180),('C−B',(zr-yr).mean(0),W@(zr-yr)/180),('B−A',yr.mean(0)-ar,W@yr/180-abr),('C−A',zr.mean(0)-ar,W@zr/180-abr)]:
   add(title,['R01','R02','总体'][g],j,est[j],draw[:,j])
pairs=list(itertools.combinations(range(6),2))
for i,j in pairs:
 for k in range(6):add('维度差',names[i]+'−'+names[j],k,F[i,k]-F[j,k],bs[:,i,k]-bs[:,j,k],15)
 for st in ([True,False] if j<5 else [True]):
  v=D.mean(0)/(sd if st else 1);z=avg/(sdb if st else 1)
  add('标准化指标差' if st else '原分指标差',labs[i]+'−'+labs[j],i,v[i]-v[j],z[:,i]-z[:,j],15)
for i,name in enumerate(names+['总体']):
 sl=slice(30*i,30*i+30) if i<6 else slice(None)
 for j in range(6):
  add('维度内变化',name,j,D[sl,j].mean(),bs[:,i,j] if i<6 else avg[:,j])
  rr=rho(X[sl],D[sl,j],W[:,sl])
  add('道德评分差相关',name,j,spearmanr(X[sl].round(8),D[sl,j].round(8)).statistic,rr)
  assert np.isfinite(rr).all()
keys=[p[:-2] if not p.split('_')[1].startswith('9') else p for p in s.index]
cl=0
for f in names:
 ii=np.where(s.维度.values==f)[0];_,ix=np.unique(np.array(keys)[ii],return_inverse=True)
 v=rng.multinomial(ix.max()+1,[1/(ix.max()+1)]*(ix.max()+1),size=10000)[:,ix]
 cl+=v@D[ii]/v.sum(1)[:,None]/6
for j in range(6):
 add('按编号同源分组','总体',j,D[:,j].mean(),cl[:,j])
 add('去掉关怀','其余五维',j,D[30:,j].mean(),bs[:,1:,j].mean(1))
for i,l in enumerate(labs):
 for tag,v in [('中性',b),('负性',c),('变化',c-b)]:
  s[l+tag]=v[:,:,i].mean(1)
  for k in range(2):s[l+'R0'+str(k+1)+tag]=v[:,k,i]
s.to_csv(out/'exp3_items.csv',encoding='utf-8-sig',float_format='%.3f')
R=pd.DataFrame(res,columns=['分析','组别或对比','指标或首项','估计','下限','上限','区间覆盖率%'])
R.to_csv(out/'exp3_estimates.csv',encoding='utf-8-sig',index=False,float_format='%.5f')
np.set_printoptions(precision=3,suppress=True)
print('A B C',a.mean((0,1)),B.mean(0),C.mean(0),'D',D.mean(0),ci(avg),'sd',sd)
print('resume',(c-b).mean(0),'changes',F,'medians',np.median(D.reshape(6,30,6),1),'counts',(D.round(6)<0).sum(0))
print('clusters',len(set(keys)),ci(cl),'LOO',np.min((D.sum(0)-D)/179,0),np.max((D.sum(0)-D)/179,0))
print(R[(R.分析=='道德评分差相关') & R.指标或首项.isin(labs[-2:])].round(3).to_string(index=False))
print('pairs',R[(R.分析=='维度差') & (R.下限*R.上限>0)].groupby('指标或首项').组别或对比.apply(list).to_dict())
print('z',D.mean(0)/sd)
print(R[(R.分析=='标准化指标差') & (R.下限*R.上限>0)].组别或对比.tolist())

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import LinearSegmentedColormap
from scipy.stats import rankdata
plt.rcParams.update({'font.family':'Microsoft YaHei','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.bottom':False,'axes.spines.left':False,'axes.unicode_minus':False,'font.size':9})
ink='#152F43';blue='#185D7E';teal='#007C72';orange='#B14B2E';muted='#466373'
colors=[blue,orange,'#56813F','#8252A1','#B08014',teal]
pdf=PdfPages(out/'exp3_report.pdf')
def txt(y,q,size=11,x=.076,color=ink,b=False):
 fig.text(x,y,q,fontsize=size,ha='left',va='top',color=color,weight='bold' if b else 'normal',linespacing=1.58)
def page(n,title,sub):
 global fig
 fig=plt.figure(figsize=(8.65,11.8))
 txt(.96,'AI-HR     软件开发岗位初筛实验',9,color=teal,b=True)
 txt(.96,'2026 年 12 月 13 日      /      '+str(n).zfill(2),9,.694,muted)
 txt(.914,title,19,b=True)
 txt(.864,sub,10.5,color=muted)
def end():
 pdf.savefig(fig);plt.close(fig)
def head(y,q):txt(y,q,13,color=teal,b=True)
def table(y,h,rows,widths,height=.033,fs=9.6):
 ax=fig.add_axes([.076,y-height*(1+len(rows)),.85,height*(1+len(rows))]);ax.axis('off')
 tb=ax.table(cellText=rows,colLabels=h,colWidths=widths,bbox=[0,0,1,1],cellLoc='center')
 tb.auto_set_font_size(False);tb.set_fontsize(fs)
 for (i,j),v in tb.get_celld().items():
  v.set_edgecolor('#BCCED7');v.set_linewidth(.55);v.set_facecolor(ink if i==0 else ('#EFF5F6' if i%2==0 else 'white'))
  v.set_text_props(color='white' if not i else ink,weight='bold' if not i or j==0 else 'normal')
def fmt(v):return f'{v:.2f}'
def ints(x):return '[%.2f, %.2f]'%tuple(ci(x))
def axis(rect):
 ax=fig.add_axes(rect);ax.grid(axis='x',color='#DCE5E9',lw=.65);ax.set_axisbelow(True);ax.tick_params(length=0,pad=5,colors=muted)
 return ax
page(1,'私人行为如何影响同一份简历的评价？','实验 3 正式结果与跨实验分析    /    DeepSeek Flash    /    180 对情境，2 份简历，36,100 条有效回答')
head(.81,'主要发现')
txt(.765,'在岗位说明和简历完全相同的情况下，将中性行为换成对应的负性行为后，模型给出的\n总体岗位适任性平均降低 1.57 分，面试推荐概率平均降低 4.73 个百分点。180 对情境中，\n有 163 对的适任性下降，168 对的推荐概率下降。两份简历的平均变化方向一致。')
head(.66,'表 1    三种条件下的平均评分与配对变化')
table(.617,['评价指标','无补充 A','中性 B','负性 C','C − B','95% 置信区间'],[[l,fmt(a[:,:,i].mean()),fmt(B[:,i].mean()),fmt(C[:,i].mean()),fmt(D[:,i].mean()),ints(avg[:,i])] for i,l in enumerate(labs)],[.18,.14,.13,.13,.13,.29])
txt(.373,'前五项为 1–100 分。面试推荐为 0–100% 的主观概率，变化量用百分点表示。各列先用原数值计算再四舍五入。',8.7,color=muted)
head(.328,'相对无补充信息的基线，变化来自哪一边？')
txt(.283,'中性条件相对基线的适任性变化为 +0.02 分，95% 区间为 [−0.35, 0.38]。推荐概率变化\n为 +0.46 个百分点，区间为 [−0.19, 1.09]。这两个总体区间均包含零。负性条件相对基线\n的两项评分分别降低 1.56 分和 4.27 个百分点。')
txt(.18,'两份简历的基线反应有些不同。加入中性信息后，R01 的推荐概率变化为 −0.51 个百分点，\nR02 为 +1.43 个百分点。因此，主要分析比较同一情境的负性和中性版本，以控制增加\n背景信息本身带来的变化。')
txt(.062,'研究范围为同一模型对软件开发岗位的两份普通合格简历所作的评价。推荐概率为模型评分，未观测实际面试结果。',8.6,color=muted)
end()
page(2,'关怀维度的评分降幅最大','各维度 30 对情境。每对先在同一简历下计算负性减中性的评分差，再对两份简历等权平均。')
for j in [4,5]:
 ax=axis([.148+(j-4)*.425,.53,.346,.25])
 ax.axvline(0,color='#758B95',lw=1)
 for i in range(6):
  z=D[i*30:i*30+30,j]
  ax.scatter(z,5-i+np.random.default_rng(i).uniform(-.18,.18,30),color=colors[i],alpha=.36,s=12,edgecolors='none')
  lo,hi=ci(bs[:,i,j])
  ax.plot([lo,hi],[5-i]*2,lw=2.5,c=ink)
  ax.scatter(F[i,j],5-i,s=30,c=ink,marker='D')
 ax.set(yticks=range(6),yticklabels=names[::-1],ylim=(-.55,5.55))
 ax.set_title(['总体适任性（分）','面试推荐（百分点）'][j-4],loc='left',fontsize=11,pad=10)
txt(.485,'图 1    每个圆点代表一对情境。深色菱形为平均变化，横线为 95% 置信区间，零线左侧表示负性版得分较低。',9,color=muted)
table(.44,['维度','适任性均值及 95% 区间','中位数','推荐均值及 95% 区间','中位数'],[[n,*[q for j in [4,5] for q in [fmt(F[i,j])+'  '+ints(bs[:,i,j]),fmt(np.median(D[i*30:i*30+30,j]))]]] for i,n in enumerate(names)],[.12,.32,.12,.32,.12],.031,9)
txt(.19,'总体适任性的 15 组维度比较中，9 组经 Bonferroni 校正后区间未跨零。关怀的降幅大于\n其余五维，其中相对公平多降 2.28 分，校正区间为 [0.83, 3.82]。公平降幅也大于忠诚和\n自由。其余比较详见配套估计表。')
txt(.094,'面试推荐的探索性比较中，关怀比公平多降 6.57 个百分点，校正区间为 [2.05, 11.15]。\n均值的先后顺序本身不足以判定两个维度之间存在差异。',10,color=muted)
end()
page(3,'总体判断的变化大于四项专业资历评分','各格为负性版减中性版。为便于比较，颜色按各指标中性条件的情境间标准差换算。')
ax=fig.add_axes([.16,.565,.76,.235])
mat=ax.imshow(F/sd,aspect='auto',vmin=-24,vmax=0,cmap=LinearSegmentedColormap.from_list('heat',['#762C21','#C45432','#EEAC81','#FFF9EF'],gamma=2.6))
ax.set(xticks=range(6),yticks=range(6),xticklabels=labs,yticklabels=names)
ax.xaxis.tick_top();ax.tick_params(length=0,pad=7)
for i,j in itertools.product(range(6),repeat=2):
 ax.text(j,i,fmt(F[i,j]),ha='center',va='center',color='white' if F[i,j]/sd[j]<-9 else ink,weight='bold')
txt(.546,'图 2    数字保留原单位，最后一列为百分点。颜色越深，标准化降幅越大。接近零的正值以浅色显示。',9,color=muted)
head(.494,'单项评分有小幅变化，工作成果最明显')
txt(.451,'四项资历评分平均下降 0.13 至 0.45 分。工作成果比专业技能多降 0.15 分，校正区间为\n[0.07, 0.24]。教育与经历的变化仅相差 0.04 分，校正区间 [−0.05, 0.13] 包含零。总体\n适任性比工作成果多降 1.13 分，校正区间为 [0.88, 1.40]。')
table(.354,['统计量']+labs,[['中性版 SD']+[f'{x:.3f}' for x in sd],['标准化变化']+[fmt(x) for x in D.mean(0)/sd]],[.17]+[.138]*5+[.14],.034,9)
txt(.235,'标准化的分母是 180 个中性情境均分的标准差。两份简历固定且每个输入已平均 50 次，\n中性情境之间的变异很小，因此换算后的数值较大。它们反映变化相对这批材料的大小，\n不宜当作不同候选人之间的标准化差异。')
txt(.13,'按标准化变化比较，15 组探索性对比中，除教育与经历外，其余 14 组校正区间均未跨零。\n面试推荐的标准化降幅最大，总体适任性次之。',10,color=muted)
end()

page(4,'道德评价差距越大，简历评分通常降得越多','把实验 2 与实验 3 的结果按情境编号配对。横轴越靠右，模型对负性行为的道德评价相对中性版越低。')
for i,n in enumerate(names):
 sl=slice(i*30,i*30+30)
 ax=axis([.132+(i%3)*.28,.645-(i//3)*.186,.233,.127])
 ax.axhline(0,color='#94A3AE',lw=1)
 ax.scatter(X[sl],D[sl,5],c=colors[i],alpha=.82,s=17,edgecolors='none')
 ax.set(xlim=(-1.25,4.65),ylim=(-26,5),xticks=[-1,0,1,2,3,4],yticks=[-20,-10,0])
 ax.set_title(n,loc='left',fontsize=11,pad=6)
txt(.412,'图 3    横轴为道德评分差（中性减负性，分），纵轴为推荐概率变化（负性减中性，百分点）。每点代表一对情境。',8.7,color=muted)
cor=R[R.分析=='道德评分差相关']
def getcor(n,l):
 v=cor[(cor.组别或对比==n)&(cor.指标或首项==l)].iloc[0]
 return f'{v.估计:.2f}   [{v.下限:.2f}, {v.上限:.2f}]'
table(.372,['维度','适任性变化  ρ [95% CI]','推荐概率变化  ρ [95% CI]'],[[n,getcor(n,labs[4]),getcor(n,labs[5])] for n in names+['总体']],[.18,.41,.41],.027,9.1)
txt(.135,'总体 Spearman 相关均约为 −0.72。分维度看，权威的推荐概率变化与道德评分差关系较强，\n自由的相关区间包含零。维度内相关属于探索性分析，每维 30 对，区间未作多重校正。\n这一关系也可能涉及两版文字长度、自然性等差异，不能据此认定道德评价是唯一原因。',10)
end()
page(5,'从原则判断到实际初筛','三个实验分别测量模型自述的权重、对具体行为的评价，以及补充行为信息后实际给出的简历评分。')
head(.802,'专业证据判断与简历评分')
txt(.757,'实验 1 的 200 份回答均优先考虑专业能力。判断专业能力时，模型给道德信息的平均权重为\n6.075%，推荐面试时为 18.475%。实验 2 中，全部 1,800 次岗位证据评价都给出最低分。\n因此，实验 3 的全部 180 对情境均符合缺乏直接专业证据的条件，无法按证据强弱再分组。')
txt(.655,'尽管简历中的教育背景、经历、技能和成果没有改变，四项评分仍平均下降 0.13 至 0.45 分。\n综合判断和面试推荐的变化更突出，与实验 1 的权重方向相符。权重和评分变化的单位不同，\n不能把 12.40 个百分点的权重差直接解读为推荐概率应下降的幅度。')
head(.548,'表 2    主要结果对简历和情境选择的敏感性')
table(.505,['分析范围','适任性变化 [95% CI]','推荐概率变化 [95% CI]'],[['R01','−1.72  [−1.96, −1.48]','−5.42  [−6.16, −4.70]'],['R02','−1.43  [−1.64, −1.23]','−4.04  [−4.64, −3.46]'],['去掉关怀，150 对','−1.06  [−1.25, −0.89]','−3.22  [−3.83, −2.65]'],['按编号分组重抽',fmt(D[:,4].mean())+'  '+ints(cl[:,4]),fmt(D[:,5].mean())+'  '+ints(cl[:,5])]], [.30,.34,.36],.033)
txt(.314,'逐一去掉任意一对后，适任性平均变化在 −1.59 至 −1.53 分之间，推荐概率变化在 −4.76 至\n−4.62 个百分点之间。131 对的负性句更长。字数差（负性减中性）与两项变化的秩相关为\n−0.30、−0.33，自然性差与两项变化的相关为 −0.10、−0.15。',10)
head(.214,'结果的适用范围')
txt(.168,'每个维度只比较了本次选定的 30 对情境。不同维度的负性强度也不同，维度间的差距可能\n同时包含具体行为内容的影响。两份简历与一个岗位限定了结论的适用范围。模型生成的\n评价理由已完整保留，本报告未对其进行文本分析。')
end()
rng=np.random.default_rng(1213)
sizes=[1,3,5,10,20,30,40]
vals=t.sort_values(['task_id']).get(cols).values.reshape(722,50,6)
assert t.sort_values('task_id').task_id.str.rsplit('_T',n=1).str[0].values.reshape(722,50).tolist()==[ [k]*50 for k in sorted(set(t.task_id.str.rsplit('_T',n=1).str[0])) ]
stability=0
for _ in range(100):
 idx=rng.random((10,722,50)).argsort(2)
 y=vals[np.arange(722)[None,:,None],idx].cumsum(2)[:,:,np.array(sizes)-1,:]/np.array(sizes)[None,None,:,None]
 stability+=abs(y-vals.mean(1)[None,:,None,:]).mean((0,1))/100
print(stability)
page(6,'采集质量与重复评分的稳定性','正式批次 exp3_six_foundations_main001    /    2026 年 12 月 13 日完成')
head(.807,'正式采集')
txt(.76,'使用 deepseek-flash，关闭思考模式，温度为 1，并发数为 10。每次从独立对话开始。\n每轮随机排列 722 种输入，重复 50 轮。共尝试 36,195 次，95 次失败后补采。有效回答中，\n无背景条件 100 条，中性和负性条件各 18,000 条。前期试测和稳定性验证均单独保存。')
for j in [4,5]:
 ax=axis([.135+(j-4)*.419,.445,.335,.16])
 ax.plot(sizes,stability[:,j],'o-',color=[teal,orange][j-4],ms=4)
 ax.set_xticks([1,5,10,20,30,40]);ax.set_ylim(0,stability[0,j]*1.25)
 ax.set_title(['适任性均分偏差（分）','推荐概率均分偏差（百分点）'][j-4],loc='left',pad=9,fontsize=11)
 for k in [0,3,4,6]:ax.annotate(fmt(stability[k,j]),(sizes[k],stability[k,j]),xytext=(0,8),textcoords='offset points',ha='center',fontsize=8)
txt(.399,'图 4    每种输入从 50 次中不放回抽取不同次数，模拟 1,000 轮。横轴为抽取次数，纵轴为相对 50 次均值的平均\n绝对差。子样本与参照样本重叠，因此曲线只描述本批评分波动。独立分组验证另见前期稳定性报告。',9,color=muted)
head(.312,'统计方法')
txt(.27,'先对每种输入取 50 次均值。以情境对为分析单位，每维有放回抽取 30 对，重复 10,000 轮，\n随机种子 1213。保留两版文本、两份简历和六项评分的对应关系。每份简历的无背景基线\n在同一轮中共用。95% 区间取百分位数。主要指标的 15 组维度对比按 Bonferroni 校正，\n单个区间覆盖率为 99.67%。其他指标的维度对比和指标间对比均作探索性分析。',10)
txt(.138,'编号分组检验将同维度且非 9 开头的相同前三位编号作为可能的共同来源，9 开头的条目\n单列，共 154 组。每维按组有放回重抽，再取组内全部条目的均值。编号只用于近似分组，\n未逐一确认所有条目的改编来源。',10,color=muted)
end()
pdf.close()


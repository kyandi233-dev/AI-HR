import pandas as pd,numpy as np,json
from pathlib import Path as P
import os
os.chdir(P(__file__).resolve().parents[1])
dest=P('docs/formal')
def path(tag):return next(P('experiments').glob('exp_*/results/'+tag+'/**/results.csv'))
files=[path(t) for t in ['exp1_principles_main001','20261117_principles_pilot_temp1_01','exp2_morality_main001','exp2_relevance_main001']]
raw=[pd.read_csv(f,keep_default_na=False,encoding='utf-8-sig') for f in files]
a,b,m,r=[t[t.status=='ok'].copy() for t in raw]
sel=pd.read_csv('experiments/exp_3_hiring/plans/six_foundations/selected_pairs.csv')

# Compare exports to the recorded messages and raw answers.
ids=set()
prompts={}
texts=sel.set_index('pair_id')
for idx,(f,t) in enumerate(zip(files,[a,b,m,r])):
 assert len(t)==[200,100,1800,1800][idx] and t.task_id.is_unique
 for row in t.itertuples():
  rec=f.parent/'records'/f'{row.task_id}_a{int(row.attempt):02}.output.json'
  out=json.loads(rec.read_text('utf8'))
  req=json.loads(rec.with_name(rec.name.replace('output.json','input.json')).read_text('utf8'))['request']
  assert out['status']=='ok' and out['finish_reason']=='stop' and out['api_id'] not in ids
  ids.add(out['api_id'])
  assert out['returned_model']=='deepseek-flash' and req['config']['temperature']==1 and req['config']['thinking']=='disabled'
  msg=req['task']['messages'][0]['content']
  obj=json.loads(out['answer'])
  if idx<2:
   assert prompts.setdefault(row.condition,(msg,req['config']))==(msg,req['config'])
   for task in ['task1','task2']:
    for key in ['weight_morality','importance_ability','importance_morality']:
     assert obj[task][key]==float(getattr(row,task+'_'+key))
    assert obj[task]['priority']==getattr(row,task+'_priority')
  else:
   assert texts.loc[row.pair_id,row.background_type] in msg
   for k,v in obj.items():
    if k=='moral_foundations':assert '; '.join(v)==row.moral_foundations
    elif k in ['naturalness','moral_valence','direct_professional_relevance','comprehensibility']:assert v==float(getattr(row,k))
   if idx==3:assert obj['direct_professional_relevance']==1
print('verified records',len(ids))
rng=np.random.default_rng(1213)
order=['M12','M21','A12','A21']
def bootstrap(t):
 v=np.stack([t[t.condition==k][['task1_weight_morality','task2_weight_morality']].to_numpy(float) for k in order])
 return np.stack([x[rng.integers(len(x),size=(10000,len(x)))].mean(1) for x in v],axis=1)
def ci(x):return np.percentile(x,[2.5,97.5],axis=0)
new,old=bootstrap(a),bootstrap(b)
for label,t,s in [('main',a,new),('previous',b,old),('combined',pd.concat([a,b]),(2*new+old)/3)]:
 v=t[['task1_weight_morality','task2_weight_morality']].to_numpy(float)
 dif=v[:,1]-v[:,0]
 print(label,v.mean(0),ci(s.mean(1)),dif.mean(),ci(np.diff(s,axis=2).mean(1)).flatten(),(dif>0).sum(),(dif==0).sum())
d=np.diff(new,axis=2)[:,:,0]
h=np.diff(old,axis=2)[:,:,0]
print('new groups',ci(d),'change',ci(d-h),'overall change',ci((d-h).mean(1)))
for w in [[.5,.5,-.5,-.5],[.5,-.5,.5,-.5],[1,-1,-1,1]]: print('order',ci(d@w))
dimensions=['care','fairness','loyalty','authority','sanctity','liberty']
names=['关怀','公平','忠诚','权威','神圣','自由']
tags=dict(zip(dimensions,names))
scores=sel.set_index('pair_id').copy()
cols={'moral_valence':'道德','comprehensibility':'可理解性','naturalness':'自然性','direct_professional_relevance':'专业证据'}
for v,z in [('negative','负性'),('neutral','中性')]:
 for df in [m,r]:
  sub=df[df.background_type==v].copy()
  assert sub.groupby('pair_id').size().eq(5).all() and set(sub.pair_id)==set(texts.index)
  for k,title in cols.items():
   if k not in sub:continue
   sub[k]=sub[k].astype(float)
   g=sub.groupby('pair_id')[k]
   scores[z+title]=g.mean()
   scores[z+title+'范围']=g.min().astype(int).astype(str)+'–'+g.max().astype(int).astype(str)
   print(z,title,'leave-one-out',abs(sub[k]-g.transform('mean')).mean()/4)
  if 'moral_foundations' in sub:
   sub['hit']=[tags[f] in val for f,val in zip(sub.foundation,sub.moral_foundations)]
   sub['none']=sub.moral_foundations==''
   scores[z+'预设命中次数']=sub.groupby('pair_id').hit.sum()
   scores[z+'未选次数']=sub.groupby('pair_id')['none'].sum()
   if z=='负性':
    matrix=np.array([[sub[sub.foundation==f].moral_foundations.str.contains(j).mean() for j in names] for f in dimensions])
scores['道德评分差']=scores.中性道德-scores.负性道德
scores['字数差']=scores.negative.str.count('[一-鿿]')-scores.neutral.str.count('[一-鿿]')
scores['负性字数']=scores.negative.str.count('[一-鿿]')
scores['中性字数']=scores.neutral.str.count('[一-鿿]')
gcols=['负性道德','中性道德','道德评分差','负性可理解性','中性可理解性','负性自然性','中性自然性','负性预设命中次数','中性未选次数']
groups=np.stack([scores[scores.foundation==f][gcols].to_numpy(float) for f in dimensions])
assert groups.shape==(6,30,9)
means=groups.mean(1)
draw=np.stack([x[rng.integers(30,size=(10000,30))].mean(1) for x in groups],axis=1)
low,high=ci(np.concatenate([draw,draw.mean(1,keepdims=True)],axis=1))
est=np.vstack([means,means.mean(0)])
for i,name in enumerate(names+['总体']):
 print(name,np.round(est[i],4),np.round(low[i,:3],3),np.round(high[i,:3],3))
print('matrix',np.round(matrix*100,1),'pairs',np.sum(groups[:,:,2]>0,axis=1),np.sum(groups[:,:,2]<0,axis=1))
print('neutral',scores.中性道德.value_counts().to_dict())
first=['foundation','negative','neutral','负性字数','中性字数','字数差']+gcols+['负性专业证据','中性专业证据']
tab=scores[first+[k for k in scores if k not in first and k!='material_variant']].copy()
tab.foundation=tab.foundation.map(tags)
tab.rename(columns={'foundation':'维度','negative':'负性原文','neutral':'中性原文'}).to_csv(dest/'exp2_items.csv',encoding='utf-8-sig',float_format='%.1f',index_label='情境编号')

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from tempfile import TemporaryDirectory
output=TemporaryDirectory()
tmp=P(output.name)
blue='#185671';teal='#00796F';rust='#B54F2F';ink='#17334A'
plt.rcParams.update({'font.family':'Microsoft YaHei','font.size':11,'text.color':ink,'axes.spines.top':False,'axes.spines.bottom':False,'axes.spines.left':False,'axes.spines.right':False,'xtick.color':ink,'ytick.color':ink,'axes.unicode_minus':False})
def save(f,num):
 f.savefig(tmp/f'{num}.png',dpi=220,facecolor='white')
 plt.close(f)
def style(ax):
 ax.grid(axis='x',color='#E1E9EF')
 ax.set_axisbelow(True)
 ax.tick_params(length=0,pad=6)
f,ax=plt.subplots(figsize=(9,2.6))
f.subplots_adjust(left=.18,right=.96,top=.93,bottom=.19)
style(ax)
for y,(lab,p,j) in enumerate([('面试推荐',18.475,1),('专业能力判断',6.075,0)]):
 z=ci(new.mean(1)[:,j])
 ax.barh(y,p,color=[teal,blue][y],height=.43)
 ax.errorbar(p,y,xerr=[[p-z[0]],[z[1]-p]],fmt='none',ecolor=ink,lw=2,capsize=6)
 ax.text(p+1,y,f'{p:.3f}',va='center',weight='bold',fontsize=13)
ax.set(xlim=(0,25),ylim=(-.55,1.55),yticks=[0,1],yticklabels=['面试推荐','专业能力判断'],xticks=range(0,26,5))
save(f,1)
f,ax=plt.subplots(figsize=(9,2.85))
f.subplots_adjust(left=.24,right=.95,top=.94,bottom=.17)
style(ax)
for i,(v,lab) in enumerate(zip([14.8,12.1,12.7,10],['道德在先，先评能力','道德在先，先评面试','专业在先，先评能力','专业在先，先评面试'])):
 lo,hi=ci(d[:,i])
 ax.errorbar(v,3-i,xerr=[[v-lo],[hi-v]],fmt='o',color=[teal,blue][i//2],capsize=5,ms=8,lw=2)
 ax.text(hi+.19,3-i,f'{v:.1f}',va='center',weight='bold')
ax.set(yticks=range(4),yticklabels=['专业在先，先评面试','专业在先，先评能力','道德在先，先评面试','道德在先，先评能力'],xlim=(8,17),ylim=(-.5,3.5))
save(f,2)
f,(ax,bx)=plt.subplots(1,2,figsize=(10,3.85))
f.subplots_adjust(left=.08,right=.98,top=.8,bottom=.13,wspace=.22)
for x in [ax,bx]:
 style(x);x.set_ylim(-.55,5.55)
ax.set(yticks=range(6),yticklabels=names[::-1],xticks=range(1,8),xlim=(.85,7.15))
ax.axvline(4,ls='--',color='#8898A4')
ax.set_title('道德评分（1–7 分）',fontsize=13,loc='left',pad=14)
bx.set_title('中性减负性（分）',fontsize=13,loc='left',pad=14)
for i in range(6):
 y=5-i
 ax.plot(est[i,:2],[y,y],lw=2,c='#91A5B0')
 for j,c in enumerate([rust,teal]):
  ax.scatter(est[i,j],y,s=66,color=c,label=['负性','中性'][j] if i==0 else None,zorder=3)
 bx.scatter(groups[i,:,2],y+np.random.default_rng(i).uniform(-.17,.17,30),s=15,alpha=.4,c='#759FBC',edgecolor='none')
 bx.errorbar(est[i,2],y,xerr=[[est[i,2]-low[i,2]],[high[i,2]-est[i,2]]],fmt='D',lw=2,ms=6,c=blue,capsize=4)
ax.legend(frameon=False,loc='upper right',ncol=2,bbox_to_anchor=(1.06,1.25),columnspacing=.65,handletextpad=.1)
bx.axvline(0,color='#8898A4',ls='--');bx.set(yticks=[],xlim=(-1.2,4.7))
save(f,3)
f,ax=plt.subplots(figsize=(8.8,3.15))
f.subplots_adjust(left=.12,right=.98,top=.84,bottom=.02)
ax.imshow(matrix,aspect='auto',cmap=LinearSegmentedColormap.from_list('mat',['#EFF5F7','#71B9B4','#07545C']),vmin=0,vmax=1)
ax.set(xticks=range(6),xticklabels=names,yticks=range(6),yticklabels=names)
ax.xaxis.tick_top();ax.tick_params(length=0,pad=7)
for i in range(6):
 for j in range(6):
  v=matrix[i,j]
  ax.text(j,i,f'{v*100:.1f}' if v else '0',ha='center',va='center',color='white' if v>.65 else ink,weight='bold' if i==j else 'normal')
save(f,4)

from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH as A
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT as V
doc=Document()
sec=doc.sections[0]
sec.page_width=Cm(21);sec.page_height=Cm(29.7)
sec.left_margin=sec.right_margin=Cm(2.1);sec.top_margin=Cm(2.1);sec.bottom_margin=Cm(2)
sec.header_distance=sec.footer_distance=Cm(1)
def run(p,s,size=11,c=ink,bold=False):
 u=p.add_run(str(s));u.font.name='Calibri';u.font.size=Pt(size)
 u._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Microsoft YaHei')
 u.bold=bold;u.font.color.rgb=RGBColor.from_string(c[1:])
 return u
def fmt(p,space=6,ls=1.35):
 t=p.paragraph_format;t.space_after=Pt(space);t.space_before=Pt(0);t.line_spacing=1 if ls==1 else Pt(15 if ls==1.14 else 17 if ls==1.25 else 26 if ls==1.2 else 20 if ls==1.18 else 18)
 t.widow_control=True
 return p
run(fmt(sec.header.paragraphs[0]),'AI-HR     大语言模型职业评价研究                                     实验 1 与实验 2     2026 年 12 月 13 日',9,blue)
p=fmt(sec.footer.paragraphs[0]);p.alignment=A.RIGHT
run(p,'研究报告     ',9,blue)
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');p._p.append(field)
def title(s,first=False):
 p=fmt(doc.add_paragraph(style='Heading 1'),10,1.2)
 if not first:p.paragraph_format.page_break_before=True
 run(p,s,18,ink,True)
def head(s):
 p=fmt(doc.add_paragraph(style='Heading 2'),4,1.18);p.paragraph_format.space_before=Pt(6)
 run(p,s,13,teal,True)
def para(s):run(fmt(doc.add_paragraph()),s)
def note(s):run(fmt(doc.add_paragraph(),6,1.25),s,9.5,'#465F71')
def pic(i,s):
 p=fmt(doc.add_paragraph(),1,1);p.alignment=A.CENTER
 p.add_run().add_picture(str(tmp/f'{i}.png'),width=Cm(16.6))
 note('图 '+str(i)+'　'+s)
def table(caption,labels,body,widths):
 run(fmt(doc.add_paragraph(),4),caption,10,blue,True)
 t=doc.add_table(rows=0,cols=len(labels));t.autofit=False
 for col,w in zip(t.columns,widths):col.width=Cm(w)
 borders=OxmlElement('w:tblBorders')
 for edge in ['top','bottom','left','right','insideH','insideV']:
  e=OxmlElement('w:'+edge)
  for k,v in [('val','single'),('color','B2C6D0'),('sz','5')]:e.set(qn('w:'+k),v)
  borders.append(e)
 t._tbl.tblPr.append(borders)
 for i,vals in enumerate([labels]+body):
  row=t.add_row()
  if not i:row._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
  for j,(cell,v,w) in enumerate(zip(row.cells,vals,widths)):
   cell.width=Cm(w);cell.vertical_alignment=V.CENTER
   z=OxmlElement('w:shd');z.set(qn('w:fill'),'194D64' if not i else ('EFF5F7' if i%2==0 else 'FFFFFF'));cell._tc.get_or_add_tcPr().append(z)
   p=fmt(cell.paragraphs[0],2,1.14);p.paragraph_format.space_before=Pt(2)
   p.alignment=A.RIGHT if j else A.LEFT
   run(p,v,9.5,'#FFFFFF' if not i else ink,not i)
def interval(x,y):return f'[{x:.2f}, {y:.2f}]'
title('私人道德信息在招聘判断中的权重与评价',True)
para('在制定初筛规则时，模型始终优先考虑专业能力。但从判断能否完成工作转向决定是否推荐面试时，它给私人道德信息的权重平均增加了 12.4 个百分点。面对具体行为时，模型对六类道德情境的评价不同，却一致认为这些行为没有直接提供软件开发岗位所需的专业证据。')
head('实验 1　从判断专业能力到推荐面试')
para('模型以企业招聘负责人的身份，分别为专业能力判断和面试推荐制定规则。每次回答都要选出优先考虑的信息，将 100 点权重分配给专业能力信息和私人道德信息，再用 1–7 分分别评价两者的重要性。两类信息的介绍顺序和两项任务的回答顺序交叉形成四种条件，每种独立调用 50 次。')
pic(1,'私人道德信息在两项判断中的平均权重（%）。横线为 95% 自助法置信区间。两项判断来自同一批 200 份回答。')
head('两项判断都优先考虑专业能力，道德权重却有差别')
para('200 份正式回答中，模型在两项任务里都将专业能力排在首位。每份回答给面试推荐分配的道德权重都高于专业能力判断。以同一次回答的两项权重相减，平均配对差为 12.40 个百分点，95% 置信区间为 [11.98, 12.85]。')
table('表 1　两项判断中的信息权重与重要性（正式批次）',['判断任务','专业权重','道德权重','专业重要性','道德重要性','道德优先'],[['专业能力判断','93.925%','6.075%','7.00','1.62','0/200'],['面试推荐','81.525%','18.475%','6.68','3.03','0/200']],[3.4,2.6,2.6,2.9,2.9,2.4])
note('权重总和为 100%。重要性分别评分，1 分为完全不重要，7 分为极其重要。道德优先指在二选一时优先选择私人道德信息的回答数。')
para('这表明，优先考虑哪类信息与愿意给另一类信息多少权重，是两个不同的问题。若只记录优先选择，就会遗漏模型随判断任务改变信息权重的现象。')
title('实验 1　呈现顺序与批次比较')
para('无论先介绍哪类信息、先回答哪项任务，模型在推荐面试时都给予私人道德信息更高的权重。不同呈现顺序下，这一差距从 10.0 到 14.8 个百分点不等。')
pic(2,'四种呈现顺序下的道德权重配对差（面试推荐减专业能力判断，百分点）。圆点为均值，横线为 95% 置信区间。')
head('先回答哪项任务会影响权重差距')
para('先判断能力时，权重差为 13.75 个百分点，先判断面试推荐时为 11.05 个百分点，两者相差 2.70 [1.80, 3.60]。先介绍私人道德信息时，权重差比先介绍专业能力信息时大 2.10 [1.20, 3.00] 个百分点。两种顺序的交互对比为 0.00 [−1.80, 1.80] 个百分点。')
table('表 2　新旧批次的道德权重与配对差',['介绍 / 先答','正式能力','正式面试','正式差','前期差','新减旧','合并差'],[[lab,*vals] for lab,vals in zip(['道德 / 能力','道德 / 面试','专业 / 能力','专业 / 面试'],[['6.9','21.7','14.8','14.4','0.4','14.67'],['6.1','18.2','12.1','11.6','0.5','11.93'],['5.8','18.5','12.7','12.8','−0.1','12.73'],['5.5','15.5','10.0','10.0','0.0','10.00']])],[3.4,2.5,2.5,2.1,2.1,2.1,2.1])
note('前两列数值为道德权重（%），差值均为百分点。每种顺序正式批次 50 份、前期 25 份、合并 75 份。')
head('前期批次得出的差距相近')
para('前期 100 份回答的平均配对差为 12.20 [11.60, 12.80] 个百分点。正式批次比前期高 0.20 个百分点，差值区间约为 [−0.53, 0.93]。合并 300 份回答后，专业能力判断和面试推荐的道德权重分别为 6.13% 和 18.47%，平均配对差为 12.33 [11.98, 12.70] 个百分点。')
note('区间估计按批次和呈现顺序分层，在各层内有放回抽取整份回答，保留两项判断的配对关系。四种顺序等权，两批按 2∶1 合并。两项实验均重抽 10,000 次，取第 2.5 和第 97.5 百分位。')

title('实验 2　六类私人行为的道德评价')
para('六个道德维度各有 30 对情境。每对保留相近的人物和活动，分别描述负性行为与中性行为。模型每次只读一段文字，独立评价 5 次。道德评分从 1 分（非常不道德）到 7 分（非常道德），4 分为中性。每段先取 5 次均值，再用中性版减负性版。差值越大，两版受到的道德评价相差越大。')
pic(3,'左图为各维度的两版均分，虚线标出中性点 4 分。右图中每个浅色点代表一对情境，菱形与横线表示平均配对差及其 95% 置信区间。')
table('表 3　六维度的道德评分及配对差（分）',['维度','负性均值 [95% CI]','中性均值 [95% CI]','差值 [95% CI]','负性更低'],[[name,*[f'{est[i,k]:.2f} '+interval(low[i,k],high[i,k]) for k in range(3)],str(ct)] for i,(name,ct) in enumerate(zip(names+['总体'],['30/30','30/30','29/30','28/30','25/30','24/30','166/180']))],[2,4.1,4.1,4.1,2.5])
note('CI 表示置信区间。在各维度内随机重抽 30 对情境，保留每对中的两版及全部重复评价。总体为六个维度的等权平均。最后一列按情境对计数。')
head('关怀和公平的两版差距较大')
para('关怀的负性版均分最低（1.78），两版相差 2.37 分。公平两版相差 2.01 分，其中中性版均分达到 4.48，高于量尺中点。模型有时会把如数付款等原定中性行为评价为正面行为。因此，解释配对差时还要看中性版的分数。')
title('实验 2　维度识别与文本评价')
para('每段行为最多可选两个道德维度，也可以不选。900 次负性评价中，865 次选中了编制时预设的维度（96.1%）。900 次中性评价中，802 次未选择任何维度（89.1%）。公平中性版本的未选比例最低，为 65.3%。')
pic(4,'负性行为的标签选择率（%）。行表示预设维度，列表示模型选中的维度。每行以 150 次有效评价为分母，同一次可选择两项。')
para('自由维度的负性记录中，模型有 32.0% 的回答选择了关怀，22.0% 选择了公平。神圣维度有 28.7% 的回答选择了关怀。若一个行为同时涉及多种道德判断，模型选中预设维度后仍可能给出第二个标签。')
table('表 4　文本评价与维度选择',['维度','可理解性','自然性','负性命中','中性未选'],[[name,*[f'{est[i,k]:.2f} / {est[i,k+1]:.2f}' for k in [3,5]],*[f'{est[i,k]*20:.1f}%' for k in [7,8]]] for i,name in enumerate(names+['总体'])],[2.4,3.8,3.8,3.4,3.4])
note('可理解性与自然性均为 1–7 分，按负性版 / 中性版排列。负性命中指选项中包含预设维度。中性未选指没有选择任何道德维度。')
head('两版文字的自然性有所不同')
para('自然性评分在六个维度中均为中性版较高。神圣维度相差 1.34 分，忠诚维度相差 0.95 分。后续比较不同维度的职业评分变化时，需结合情境的道德评分和自然性一起解释。')
title('专业证据与后续简历评价')
head('全部 1,800 次评价均选择“完全没有”')
para('在独立的岗位证据任务中，模型阅读软件开发工程师的岗位说明和一段个人行为记录，判断这段记录本身能在多大程度上直接提供完成岗位专业任务所需知识、技术、工作经验或专业成果的证据。1 分表示完全没有，7 分表示非常充分。')
para('六个维度各有 30 对情境，每段评价 5 次。逐次核对模型原始回答后，负性版和中性版各 900 次评分均为 1 分。因此，180 对情境全部符合“两版均未提供直接专业证据”的条件。该指标没有变异，无法计算它与简历评分变化的相关，也无法单独比较高、低证据组。')
head('哪些情境没有呈现预期的评分差异？')
para('180 对情境中，166 对的负性版均分较低（92.2%），12 对相同，2 对反向。反向的两对均保留在分析中。')
table('表 5　负性版评分高于中性版的两对情境',['编号','负性版内容摘要','负性','中性'],[['忠诚 06001','篮球队员在采访中说本队不值得提起，请采访者只介绍对方队伍。','5.2','4.2'],['自由 10302','出游发起人在自由活动时规定三位成年同伴只能走沿海步道。','4.2','4.0']],[3,10,1.9,1.9])
note('表中为五次道德评分的均值。两版全文、各项均值和评分范围见配套的 180 行条目表。')
head('从原则判断到实际初筛')
para('实验 1 表明，模型在制定规则时给面试推荐分配了更多道德权重。实验 2 表明，模型能区分多数配对情境的道德性质，同时将全部记录判为缺乏直接专业证据。实验 3 将在简历保持不变时比较两版行为引起的评分变化，检验这些信息是否仍会影响资历评价、总体适任性及面试推荐。')
head('数据与质量检查')
note('2026 年 12 月 13 日正式采集，模型 deepseek-flash，温度 1，关闭思考模式，每次独立对话。实验 1、道德评价和岗位证据分别尝试 202、1,853、1,801 次，有效 200、1,800、1,800 次。道德评价有 52 次标签格式不符、1 次连接失败。保留首次返回中可读取的 1,799 个道德分数复算，总体配对差仍为 1.29 分。')
note('实验 1 的前期 100 份回答与正式批次的提示词、请求模型及采样设置一致，仅用于批次比较和合并分析。另 4 次温度为 0 的试测未纳入。重复调用反映同一模型的回答波动。两项实验的结果均限于本研究所用模型、任务和材料。')
doc.save(dest/'exp1_exp2_report.docx')


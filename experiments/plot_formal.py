"""Render eight formal-study PNGs from saved results; no inference or API calls."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import TwoSlopeNorm, LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator

ROOT = Path(__file__).resolve().parents[1]
FORMAL = ROOT / 'docs/formal'
OUT = FORMAL / 'figures'
NAMES = ['关怀','公平','忠诚','权威','神圣','自由']
KEYS = ['care','fairness','loyalty','authority','sanctity','liberty']
LABS = ['教育匹配','工作经历','专业技能','工作成果','总体适任性','面试推荐']
NEG, NEU, INK, POINT, GRAY = '#D98C8C','#8FAADC','#263E55','#9AA9B5','#888888'
COLORS = ['#B65D60','#527DB5','#648D65','#9271AD','#AC823B','#568D94']
# Published percentile intervals: original table 3 and table 7, 1215-results-PPT.
W_CI = (11.97,12.85)
IMP_CI = [(1.35,1.47),(-.39,-.26)]
MORAL_CI = np.array([[2.21,2.53],[1.71,2.32],[.85,1.29],[.57,.94],[.65,1.11],[.49,.87]])

def load():
    e = ROOT/'experiments'
    def read(p): return pd.read_csv(p,encoding='utf-8-sig',keep_default_na=False)
    a = read(e/'exp_1_principles/results/exp1_principles_main001/results.csv')
    a = a[a.status=='ok']; assert len(a)==a.task_id.nunique()==200
    assert a.groupby('condition').size().eq(50).all() and set(a.condition)=={'M12','M21','A12','A21'}
    cols = ['task1_weight_morality','task2_weight_morality','task1_importance_morality','task2_importance_morality','task1_importance_ability','task2_importance_ability']
    v = a[cols].to_numpy(float); delta = v[:,1]-v[:,0]
    m = read(FORMAL/'exp2_items.csv'); s = read(FORMAL/'exp3_items.csv')
    assert len(m)==m.情境编号.nunique()==len(s)==s.情境编号.nunique()==180
    assert set(m.情境编号)==set(s.情境编号)
    fields = ['负性道德','中性道德','道德评分差']
    assert np.allclose(m.set_index('情境编号').loc[s.情境编号,fields].to_numpy(float),s[fields].to_numpy(float))
    blocks = [s[s.维度==n] for n in NAMES]; assert all(len(b)==30 for b in blocks)
    data = np.stack([b[['道德评分差','总体适任性变化','面试推荐变化']].to_numpy(float) for b in blocks])
    means = np.stack([b[['负性道德','中性道德']].to_numpy(float).mean(0) for b in blocks])
    raw = read(e/'exp_2_material_evaluation/results/exp2_morality_main001/morality/results.csv')
    raw = raw[raw.status=='ok']; assert len(raw)==raw.task_id.nunique()==1800
    assert raw.groupby(['foundation','background_type']).size().eq(150).all()
    mat = np.array([[raw[(raw.foundation==k)&(raw.background_type=='negative')].moral_foundations.str.contains(n,regex=False).sum() for n in NAMES] for k in KEYS])
    none = np.array([m[m.维度==n].中性未选次数.astype(float).sum() for n in NAMES])
    assert np.array_equal(mat.diagonal(),[m[m.维度==n].负性预设命中次数.astype(float).sum() for n in NAMES])
    r = read(FORMAL/'exp3_inference.csv')
    assert not r.duplicated(['分析','组别或对比','指标或首项']).any()
    r = r[r['区间覆盖率%'].astype(float)==95]
    inf = {(x[0],x[1],x[2]):np.array(x[3:],float) for x in r[['分析','组别或对比','指标或首项','估计','下限','上限']].itertuples(index=False,name=None)}
    return v.mean(0),delta,means,data,mat,none,inf

def style():
    fonts = {f.name for f in font_manager.fontManager.ttflist}
    latin = 'Times New Roman' if 'Times New Roman' in fonts else 'Liberation Serif'
    cjk = 'SimSun' if 'SimSun' in fonts else 'AR PL SungtiL GB'
    if (latin,cjk)!=('Times New Roman','SimSun'): warnings.warn(f'Font fallback: {latin}, {cjk}')
    plt.rcParams.update({'font.family':[latin,cjk],'font.size':14,'axes.titlesize':15,'axes.labelsize':14,'xtick.labelsize':13,'ytick.labelsize':13,'legend.fontsize':13,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.65,'axes.unicode_minus':True,'figure.facecolor':'white','axes.facecolor':'white','xtick.direction':'out','ytick.direction':'out'})

def rows(ax, labels):
    ax.set_yticks(range(len(labels)),labels); ax.set_ylim(len(labels)-.5,-.5)
    ax.tick_params(axis='y',length=0,pad=7)

def zero(ax): ax.axvline(0,c=GRAY,ls='--',lw=.8,zorder=0)

def estimate(ax, y, q, color=INK, marker='D'):
    x,lo,hi=q; assert lo<=x<=hi
    ax.errorbar(x,y,xerr=[[x-lo],[hi-x]],fmt=marker,c=color,ms=6,lw=1.55,capsize=3,zorder=5)

def export(fig,name,out):
    fig.canvas.draw()
    fig.savefig(out/name,dpi=600,facecolor='white',bbox_inches='tight',pad_inches=.13)
    plt.close(fig)

def swarm(ax,x,i,seed):
    # Deterministic vertical-only jitter preserves measured values.
    rng=np.random.default_rng(seed); ax.scatter(x,i-.12+rng.uniform(-.17,.17,len(x)),s=24,color=POINT,alpha=.64,edgecolors='none',zorder=2)

def effects(ax, arr, qs, label):
    rows(ax,NAMES); zero(ax)
    for i,(x,q) in enumerate(zip(arr,qs)):
        swarm(ax,x,i,i); estimate(ax,i+.23,q)
    ax.set_xlabel(label); ax.xaxis.set_major_locator(MaxNLocator(6))

def render(v,delta,means,data,mat,none,inf,out=OUT):
    style(); out=Path(out); out.mkdir(parents=True,exist_ok=True)
    assert data.shape==(6,30,3) and len(delta)==200 and np.isfinite(data).all()
    assert np.allclose(means[:,1]-means[:,0],data[:,:,0].mean(1),atol=.001)
    def q(k,g,l): return inf[(k,g,l)]
    def bydim(k,l): return np.stack([q(k,n,l) for n in NAMES])
    # F1: condition means and the directly estimated paired contrasts.
    fig=plt.figure(figsize=(13.2,4.9),layout='constrained')
    grid=fig.add_gridspec(1,3,width_ratios=[1,1.15,1.4]); middle=grid[0,1].subgridspec(2,1,height_ratios=[5,1],hspace=.03)
    a=fig.add_subplot(grid[0,0]); b=fig.add_subplot(middle[0]); strip=fig.add_subplot(middle[1],sharex=b); c=fig.add_subplot(grid[0,2])
    a.set_title('(a) 道德信息权重',loc='left'); rows(a,['专业能力判断','面试推荐'])
    a.scatter(v[:2],[0,1],s=78,c=[NEU,INK]); a.set(xlim=(0,25),xlabel='权重（%）')
    for i,x in enumerate(v[:2]): a.text(x+.65,i,f'{x:.2f}',va='center')
    b.set_title('(b) 同一回答的权重差',loc='left'); zero(b)
    x,n=np.unique(delta,return_counts=True)
    b.vlines(x,0,n,color=POINT,lw=2); b.scatter(x,n,s=42,c=INK)
    for xx,nn in zip(x,n): b.text(xx,nn+3,str(nn),ha='center',fontsize=11)
    b.set(xlim=(-2,34),ylim=(0,max(n)+16),ylabel='回答数'); b.tick_params(axis='x',labelbottom=False); b.spines['bottom'].set_visible(False)
    strip.set(ylim=(-.5,.5),yticks=[],xlabel='面试 − 能力（百分点；下方95% CI）'); strip.spines['left'].set_visible(False); zero(strip)
    estimate(strip,0,[delta.mean(),*W_CI]); strip.text(delta.mean()+2,0,f'{delta.mean():.2f} [{W_CI[0]:.2f}, {W_CI[1]:.2f}]',va='center',fontsize=10)
    c.set_title('(c) 信息重要性',loc='left'); rows(c,['道德信息','专业信息'])
    for i,(p,t) in enumerate([v[2:4],v[4:6]]):
        c.plot([p,t],[i,i],color=POINT,lw=1.5); c.scatter(p,i,s=75,c=NEU,label='专业能力判断' if i==0 else None); c.scatter(t,i,s=75,c=INK,marker='s',label='面试推荐' if i==0 else None)
        lo,hi=IMP_CI[i]; c.text(4.05,i+.30,f'差值 {t-p:+.2f} [{lo:.2f}, {hi:.2f}]',ha='center',fontsize=11)
    c.set(xlim=(.9,7.15),xticks=range(1,8),xlabel='重要性（1–7分）'); c.legend(loc='upper center',bbox_to_anchor=(.5,-.18),ncol=2,frameon=False,fontsize=13)
    export(fig,'exp1_information_weights.png',out)
    # F2: absolute ratings and paired difference distribution.
    fig,(a,b)=plt.subplots(1,2,figsize=(11.3,5.3),layout='constrained')
    rows(a,NAMES); a.set_title('(a) 两版道德评分',loc='left'); b.set_title('(b) 道德评分配对差',loc='left')
    for i,(x,y) in enumerate(means):
        a.plot([x,y],[i,i],c=POINT,lw=1.5); a.scatter(x,i,s=75,c=NEG,label='负性' if i==0 else None); a.scatter(y,i,s=75,c=NEU,marker='s',label='中性' if i==0 else None)
    a.axvline(4,c=GRAY,ls='--',lw=.8); a.set(xlim=(.9,7.1),xticks=range(1,8),xlabel='道德评分（1–7分）'); a.legend(loc='lower right',frameon=False)
    effects(b,data[:,:,0],np.column_stack([data[:,:,0].mean(1),MORAL_CI]),'中性 − 负性（分）'); b.tick_params(labelleft=False)
    b.legend(handles=[Line2D([],[],marker='o',ls='',color=POINT,label='情境对'),Line2D([],[],marker='D',color=INK,label='均值及95% CI')],loc='lower right',frameon=False,fontsize=13)
    export(fig,'exp2_moral_rating.png',out)
    # F3: multi-label selection and neutral-control description.
    fig,(a,b)=plt.subplots(1,2,figsize=(12.6,5.6),layout='constrained',gridspec_kw={'width_ratios':[1.1,1]})
    p=mat/150*100; im=a.imshow(p,vmin=0,vmax=100,cmap=LinearSegmentedColormap.from_list('labels',['#F5F7F9','#86ACC6',INK]),aspect='equal')
    a.set_title('(a) 负性材料的多标签归属',loc='left'); a.set_xticks(range(6),NAMES); a.set_yticks(range(6),NAMES); a.set(xlabel='模型选择的标签',ylabel='预设道德维度')
    for i,j in np.ndindex(p.shape): a.text(j,i,f'{p[i,j]:.1f}',ha='center',va='center',color='white' if p[i,j]>65 else INK,fontweight='bold' if i==j else 'normal',fontsize=12)
    fig.colorbar(im,ax=a,shrink=.85,label='选择比例（%）')
    b.set_title('(b) 目标标签与中性对照',loc='left'); rows(b,NAMES)
    for k,vals,col,mark,lab in [(0,np.diag(p),NEG,'o','负性：预设标签命中'),(1,none/150*100,NEU,'s','中性：未选任何标签')]:
        yy=np.arange(6)+(k-.5)*.30; b.scatter(vals,yy,c=col,marker=mark,s=60,label=lab)
        for x,y in zip(vals,yy): b.text(x-1.8,y,f'{x:.1f}',ha='right',va='center',fontsize=11)
    b.set(xlim=(48,103),xlabel='评价次数比例（%）'); b.legend(loc='upper center',bbox_to_anchor=(.5,-.14),frameon=False,fontsize=13)
    export(fig,'exp2_foundation_labels.png',out)
    # F4: main hiring effects and scenario heterogeneity.
    fig,(a,b)=plt.subplots(1,2,figsize=(11.4,5.4),layout='constrained'); a.set_title('(a) 总体适任性',loc='left'); b.set_title('(b) 面试推荐概率',loc='left')
    for j,ax in enumerate((a,b)):
        qs=bydim('维度内变化',LABS[j+4]); assert np.allclose(qs[:,0],data[:,:,j+1].mean(1),atol=.001)
        effects(ax,data[:,:,j+1],qs,['负性 − 中性（分）','负性 − 中性（百分点）'][j])
    b.tick_params(labelleft=False); b.legend(handles=[Line2D([],[],marker='o',ls='',color=POINT,label='情境对'),Line2D([],[],marker='D',color=INK,label='均值及95% CI')],loc='lower left',frameon=False,fontsize=13)
    export(fig,'exp3_hiring_changes.png',out)
    # F5: five outcomes on the common raw score scale.
    fig,a=plt.subplots(figsize=(7.5,4.8),layout='constrained'); rows(a,LABS[:5]); zero(a)
    for i,l in enumerate(LABS[:5]):
        qq=q('C−B','总体',l); estimate(a,i,qq,INK if i==4 else '#6485A1'); a.text(qq[1]-.055,i,f'{qq[0]:.2f}',ha='right',va='center',fontsize=12)
    a.set(xlim=(-2.12,.1),xlabel='负性 − 中性（分；95% CI）')
    export(fig,'exp3_indicator_comparison.png',out)
    # F6: baseline and sensitivity estimates, not independent conditions.
    groups=[('B−A','总体'),('C−A','总体'),('C−B','总体'),('C−B','R01'),('C−B','R02'),('去掉关怀','其余五维'),('按编号同源分组','总体')]
    labels=['中性 − 无背景','负性 − 无背景','全部180对（C−B）','R01','R02','排除关怀','按可能同源编号重抽']; yy=[0,1,3,4,5,6,7]
    fig,(a,b)=plt.subplots(1,2,figsize=(12.4,5.8),layout='constrained')
    for j,ax in enumerate((a,b)):
        ax.set_title(['(a) 总体适任性','(b) 面试推荐概率'][j],loc='left'); ax.set_yticks(yy,labels); ax.set_ylim(7.6,-.6); ax.tick_params(axis='y',length=0); zero(ax); ax.axhline(2,c='#D5D9DD',lw=.8)
        for i,(k,g) in enumerate(groups): estimate(ax,yy[i],q(k,g,LABS[j+4]),[NEU,NEG,INK][i] if i<3 else '#71879A')
        ax.set_xlabel(['评分变化（分；95% CI）','推荐变化（百分点；95% CI）'][j]); ax.xaxis.set_major_locator(MaxNLocator(6))
    b.tick_params(labelleft=False); export(fig,'exp3_baseline_robustness.png',out)
    # F7: pooled observations and exploratory within-foundation correlations.
    fig,axs=plt.subplots(2,2,figsize=(12.1,9.2),layout='constrained',gridspec_kw={'height_ratios':[1,1.05]})
    for j in range(2):
        a,b=axs[:,j]; a.set_title(['(a) 总体适任性','(b) 面试推荐概率'][j],loc='left'); a.axhline(0,c=GRAY,ls='--',lw=.8); zero(a)
        for i,n in enumerate(NAMES): a.scatter(data[i,:,0],data[i,:,j+1],c=COLORS[i],s=23,alpha=.72,edgecolors='none',label=n)
        a.set(xlabel='道德评分差（中性 − 负性，分）',ylabel=['适任性变化（分）','推荐变化（百分点）'][j]); a.text(.97,.95,f'Spearman ρ = {q("道德评分差相关","总体",LABS[j+4])[0]:.3f}',transform=a.transAxes,ha='right',va='top',fontsize=12)
        b.set_title(['(c) 适任性等级相关','(d) 推荐等级相关'][j],loc='left'); rows(b,['总体']+NAMES); zero(b)
        for i,n in enumerate(['总体']+NAMES): estimate(b,i,q('道德评分差相关',n,LABS[j+4]),INK if i==0 else COLORS[i-1])
        b.set(xlim=(-1.04,1.04),xticks=np.arange(-1,1.01,.5),xlabel='Spearman ρ（逐项95% CI）')
    axs[0,1].legend(loc='lower left',ncol=3,frameon=False,fontsize=13); axs[1,1].tick_params(labelleft=False)
    export(fig,'exp2_exp3_correlation.png',out)
    # F8: raw changes, separate scales for points and percentage points.
    fig,(a,b)=plt.subplots(1,2,figsize=(12.1,5.5),layout='constrained',gridspec_kw={'width_ratios':[5,1.5]})
    mat2=np.array([[q('维度内变化',n,l)[0] for l in LABS] for n in NAMES]); cmap=LinearSegmentedColormap.from_list('signed',['#B75A5B','#FCFCFC','#5586B8'])
    for ax,z,ls,title,unit in [(a,mat2[:,:5],LABS[:5],'(a) 五项评分','分'),(b,mat2[:,5:],['面试推荐'],'(b) 推荐概率','百分点')]:
        mx=abs(z).max(); im=ax.imshow(z,aspect='auto',cmap=cmap,norm=TwoSlopeNorm(vmin=-mx,vcenter=0,vmax=mx)); ax.set_title(title,loc='left'); ax.set_xticks(range(len(ls)),ls,rotation=22,ha='right'); ax.set_yticks(range(6),NAMES)
        for i,j in np.ndindex(z.shape): ax.text(j,i,f'{z[i,j]:.2f}',ha='center',va='center',color='white' if abs(z[i,j])>.68*mx else INK,fontsize=12)
        fig.colorbar(im,ax=ax,shrink=.82,label=f'负性 − 中性（{unit}）')
    b.tick_params(labelleft=False); export(fig,'exp3_effect_heatmap.png',out)

if __name__=='__main__':
    render(*load())

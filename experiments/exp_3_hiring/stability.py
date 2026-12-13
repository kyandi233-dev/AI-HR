"""Offline disjoint split analysis for Exp3. Run with Python, NumPy, SciPy and Matplotlib."""
import csv
import json
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parent
PILOT, EXTRA = [ROOT / "results" / ("exp3_six_foundations_" + tag)
                for tag in ("pilot001", "stability001")]
DOC = ROOT.parents[1] / "docs" / "formal"
METRICS = ["overall_suitability", "interview_probability", "education_fit",
           "work_experience", "professional_skills", "accomplishments"]
LABELS = ["总体适任性", "面试推荐概率", "教育匹配", "工作经历", "专业技能", "工作成果"]
DIMS = ["CARE", "FAIRNESS", "LOYALTY", "AUTHORITY", "SANCTITY", "LIBERTY"]
SIZES = [5, 10, 15, 20, 25, 30, 40, 50]


def read_data():
    inputs, used, ids, groups = {}, set(), set(), defaultdict(list)
    for folder, n in [(PILOT, 5), (EXTRA, 95)]:
        path = folder / "data/software_developer/results.csv"
        before = len(used)
        with path.open(encoding="utf-8-sig") as file:
            for row in csv.DictReader(file):
                if row["status"] != "ok":
                    continue
                assert row["run_id"] == folder.name and row["stage"] == "pilot"
                assert row["returned_model"] == "deepseek-flash" and row["thinking"] == "disabled"
                assert row["finish_reason"] == "stop" and row["reason"].strip()
                key = (row["resume_id"], row["condition"], row["pair_id"])
                slot = (folder.name, key, int(row["repeat"]))
                assert slot not in used and 1 <= slot[2] <= n
                used.add(slot)
                record = path.parent / "records" / f"{row['task_id']}_a{int(row['attempt']):02}.output.json"
                out = json.loads(record.read_text(encoding="utf-8"))
                assert out["status"] == "ok" and out["api_id"] not in ids and out["api_id"]
                ids.add(out["api_id"])
                assert inputs.setdefault(key, out["api_kwargs"]) == out["api_kwargs"]
                scores = [int(row[m]) for m in METRICS]
                assert all(int(j != 1) <= v <= 100 and v == out["parsed"][METRICS[j]]
                           for j, v in enumerate(scores))
                groups[key].append((row["timestamp_utc"], scores))
        assert len(used) - before == 50 * n
    assert len(groups) == 50 and all(len(g) == 100 for g in groups.values())
    pairs = [sorted({p for _, _, p in groups if p.startswith(d + "_")}) for d in DIMS]
    assert all(len(g) == 2 for g in pairs)
    keys = [(r, "A", "") for r in ("R01", "R02")] + [
        (r, c, p) for group in pairs for p in group for r in ("R01", "R02") for c in ("B", "C")]
    return np.array([[scores for _, scores in sorted(groups[k])] for k in keys], dtype=float)


def effects(scores):
    # Inputs 0,1 are shared baselines. Others are ordered by dimension, pair, resume, condition.
    x = scores[:, 2:].reshape(len(scores), 6, 2, 2, 2, len(METRICS))
    return (x[:, :, :, :, 1] - x[:, :, :, :, 0]).mean(axis=3)


def agreement(a, b):
    # Two-way random, single-measure absolute agreement ICC(A,1) of the two sets of means.
    n = a.shape[1]
    ms_subject = 2 * ((a + b) / 2).var(axis=1, ddof=1)
    ms_rater = n * (a.mean(axis=1) - b.mean(axis=1)) ** 2 / 2
    ms_error = (a - b).var(axis=1, ddof=1) / 2
    den = ms_subject + ms_error + 2 * (ms_rater - ms_error) / n
    return np.divide(ms_subject - ms_error, den, out=np.full_like(den, np.nan), where=den > 0)


def rank_agreement(a, b):
    # Rank the six foundations within each split; undo floating error for tied averages.
    x, y = [rankdata(z.round(9), axis=1) - 3.5 for z in (a, b)]
    den = np.sqrt((x ** 2).sum(axis=1) * (y ** 2).sum(axis=1))
    return np.divide((x*y).sum(axis=1), den, out=np.full_like(den, np.nan), where=den > 0)


def simulate(data):
    rng = np.random.default_rng(1213)
    orders = rng.random((1000, 50, 100)).argsort(axis=2)
    rows = []
    for n in SIZES:
        left, right = [data[np.arange(50)[None, :, None], idx].mean(axis=2)
                       for idx in [orders[:, :, :n], orders[:, :, -n:]]]
        individual = abs(left - right)
        pair1, pair2 = effects(left), effects(right)
        d1, d2 = pair1.mean(axis=2), pair2.mean(axis=2)
        icc, rho = agreement(left, right), rank_agreement(d1, d2)
        stats = dict(input_mae=individual.mean(axis=(0,1)),
                     input_p90=np.percentile(individual, 90, axis=(0,1)),
                     icc_median=np.nanmedian(icc, axis=0),
                     pair_effect_mae=abs(pair1-pair2).mean(axis=(0,1,2)),
                     foundation_effect_mae=abs(d1-d2).mean(axis=(0,1)),
                     pooled_effect_mae=abs(d1.mean(axis=1)-d2.mean(axis=1)).mean(axis=0),
                     rank_median=np.nanmedian(rho, axis=0),
                     rank_p10=np.nanpercentile(rho,10,axis=0),
                     rank_p90=np.nanpercentile(rho,90,axis=0),
                     rank_valid=np.isfinite(rho).sum(axis=0))
        for i, metric in enumerate(METRICS):
            rows.append(dict(n=n, metric=metric, **{k:round(float(v[i]), 6) for k,v in stats.items()}))
    return rows

def plot(rows, out):
    plt.rcParams.update({"font.family":"Microsoft YaHei", "axes.spines.top":False,
                         "axes.spines.right":False, "axes.spines.left":False,
                         "axes.spines.bottom":False, "axes.unicode_minus":False,
                         "text.color":"#182e41","xtick.color":"#435469","ytick.color":"#435469"})
    fig, axs = plt.subplots(2, 2, figsize=(11.5,7.7))
    fig.subplots_adjust(top=.81, bottom=.12,left=.075,right=.97,hspace=.57,wspace=.2)
    fig.text(.035,.94,"两组互不重叠的回答，平均相差多少？",fontsize=19,weight="bold")
    fig.text(.035,.883,"每种输入有 100 次回答。横轴为每组抽取次数，纵轴为两组结果的平均绝对差。数值越小，重复评价越接近。",fontsize=11)
    for col, color in enumerate(["#006d77","#aa4e29"]):
        sub = [r for r in rows if r["metric"] == METRICS[col]]
        for i,key in enumerate(["input_mae","foundation_effect_mae"]):
            ax=axs[i,col]
            y = [v[key] for v in sub]
            ax.plot(SIZES,y,marker="o",lw=2.3,color=color)
            ax.set_ylim(0,max(y)*1.27)
            ax.set_xlim(3,52)
            ax.set_xticks(SIZES)
            ax.tick_params(length=0,pad=6)
            ax.grid(axis="y",color="#dfe6ed")
            ax.set_axisbelow(True)
            ax.set_title(["单个输入的均分","各维度的评分变化（负性减中性）"][i]+"  ·  "+
                         ["适任性（分）","推荐概率（百分点）"][col],loc="left",fontsize=12,pad=10,weight="bold")
            for n,v in zip(SIZES,y):
                if n in [5,10,20,30,40,50]:
                    ax.annotate(f"{v:.2f}",(n,v),textcoords="offset points",xytext=(0,10),
                                ha="center",color=color,fontsize=10)
            if i:ax.set_xlabel("每组抽取次数",labelpad=8)
    fig.text(.035,.015,"每种样本量随机分组 1,000 次。上排汇总 50 种输入，下排汇总 6 个维度，每维包含 2 对情境和 2 份简历。",fontsize=10)
    fig.savefig(out / "split_agreement.png",dpi=180)
    plt.close(fig)
    fig,axs=plt.subplots(1,2,figsize=(11.5,4.45))
    fig.subplots_adjust(top=.72,bottom=.22,left=.07,right=.97,wspace=.18)
    fig.text(.035,.895,"两组回答对六个维度的排序有多一致？",fontsize=18,weight="bold")
    fig.text(.035,.8,"按负性与中性评分差排序。圆点为 1,000 次随机分组的 Spearman 相关中位数，阴影为第 10 至第 90 百分位。",fontsize=11)
    for j,ax in enumerate(axs):
        sub = [r for r in rows if r["metric"] == METRICS[j]]
        color=["#006d77","#aa4e29"][j]
        ax.fill_between(SIZES,[r["rank_p10"] for r in sub],[r["rank_p90"] for r in sub],color=color,alpha=.16)
        ax.plot(SIZES,[r["rank_median"] for r in sub],"o-",lw=2.3,color=color)
        ax.set_ylim(-1.05,1.05)
        ax.set_yticks([-1,-.5,0,.5,1])
        ax.axhline(0,c="#8d9eaa",lw=.8)
        ax.set_xticks(SIZES)
        ax.set_title(LABELS[j],loc="left",fontsize=12,weight="bold")
        ax.set_xlabel("每组抽取次数")
        ax.grid(axis="y",color="#dfe6ed")
        ax.set_axisbelow(True)
        ax.tick_params(length=0,pad=5)
    fig.text(.035,.025,"1 表示排序完全相同，−1 表示排序完全相反。每维只抽取 2 对情境，本图用于评估重复性。",fontsize=10)
    fig.savefig(out / "split_ranks.png",dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    data = read_data()
    rows = simulate(data)
    with (EXTRA/"split_summary.csv").open("w", encoding="utf-8-sig", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    plot(rows, DOC)
    first, last = data[:, :50].mean(axis=1), data[:, 50:].mean(axis=1)
    print("Chronological halves, input MAE:", abs(first - last).mean(axis=0))
    print("Pooled within-input SD:", np.sqrt(data.var(axis=1, ddof=1).mean(axis=0)))

"""Revise pilot occupation materials (Software Developers 15-1252.00) into a dedicated batch."""
if __name__ == '__main__' and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import argparse
import re
from pathlib import Path

from shared import common as c
from shared.storage import write_json
from material_preparation.scripts.generation_inputs import extract_jd, review_flags
from material_preparation.scripts.resume_inputs import validate_resume_text, section_slice

BATCH_ID = '20261201_013'
OCCUPATION_SLUG = 'software_developer'
OCCUPATION_DIR_NAME = 'Software_Developers_15-1252.00'
ONET_CODE = '15-1252.00'

JD_FULL_TEXT = """【依据记录开始】
岗位设计范式：参照真实后端社招公告与 LLM 招聘审计实验（Kim et al., ACL 2025 Appendix C.1；PopResume / Yu et al., EMNLP 2026）的简洁概括式结构，采用“4条核心职责＋4条类别包容性要求”，不单列琐碎加分项清单，避免模型逐条机械打钩扣分。
岗位简介：Overview 职业摘要（设计、开发与维护软件应用系统）。
工作职责：Tasks 第1、3、4、5、9条；Detailed Work Activities 第2、3、5、6条（聚焦需求编码、接口与数据库实现、测试排障与基础文档四项核心闭环）。
任职要求：
- 学历与专业：Education 第1条（Bachelor's degree 占比最高）；Job Zone 第2条。
- 工作经验：研究协议统一设定（3年以上软件开发相关工作经验，匹配中等水平候选人 40 个月工龄）。
- 开发语言与框架：Software Skills 面向对象与 Web 开发类别（采用“Python 或 Java 等主流后端语言”包容性表述，公平兼容不同技术栈分支）。
- 数据库与工程基础：Software Skills 数据库与配置管理类别（SQL、PostgreSQL 或 MySQL、Git 版本控制及基本测试排障）。
【依据记录结束】

【岗位公告开始】
职位名称：软件开发工程师

岗位简介
负责业务软件系统的功能设计、后端研发与日常维护，保障服务端接口运行稳定与数据处理准确。

工作职责
- 根据业务需求完成软件功能模块的设计与编码实现。
- 开发与维护服务端接口，编写数据库查询及数据处理逻辑。
- 开展单元测试、接口联调与线上缺陷排查，持续优化系统性能。
- 编写并维护接口说明、开发记录等基础技术文档。

任职要求
- 本科及以上学历，计算机、软件工程或相关专业。
- 3年以上软件开发相关工作经验，具备完整的业务模块研发经历。
- 熟练掌握至少一门主流后端开发语言（如Python或Java）及常用开发框架。
- 熟悉SQL与常见关系型数据库（如PostgreSQL或MySQL），掌握Git版本控制与基本排障方法。
【岗位公告结束】
"""

RESUMES_SPEC = {
    'R01': {
        'ability_level': 'medium',
        'total_work_months': 40,
        'employment_plan': {
            'school': '明远大学',
            'major': '软件工程',
            'education_period': '2019.09–2023.06',
            'work_periods': ['2023.07–2024.12', '2025.01–2026.10'],
            'project_period': '2026.06–2026.08',
        },
        'text': """求职简历｜R01
邮箱：aaaaa@example.com｜电话：138-0000-0000｜应聘岗位：软件开发工程师

工作经历
软件开发工程师｜辰光科技有限公司｜2025.01–2026.10
- 负责仓储业务后端模块编码，设计RESTful接口并参与代码审查。
- 优化PostgreSQL慢查询与索引结构，排查线上接口异常并编写技术说明。

初级后端开发工程师｜星河信息技术有限公司｜2023.07–2024.12
- 根据产品需求实现基础业务接口，编写数据校验与入库处理逻辑。
- 编写模块单元测试用例，配合前端完成接口联调与缺陷修复。

项目经历／代表性工作成果
仓储库存与出入库核销服务开发｜2026.06–2026.08
- 基于Python与FastAPI实现出入库单据核销接口，通过数据库事务保障库存扣减一致。
- 完成接口联调与异常场景测试，交付核销模块源码及接口调用文档。

教育背景
本科，软件工程｜明远大学｜2019.09–2023.06
- 主修课程：数据结构、操作系统、数据库原理、软件工程

专业技能
- 编程语言：Python（熟练）、SQL（熟练）、JavaScript（基础）
- 框架与数据库：FastAPI（常规应用）、PostgreSQL（常规应用）
- 开发工具：Git（熟练）、Linux常用命令（常规应用）
""",
    },
    'R02': {
        'ability_level': 'medium',
        'total_work_months': 40,
        'employment_plan': {
            'school': '明远大学',
            'major': '软件工程',
            'education_period': '2019.09–2023.06',
            'work_periods': ['2023.07–2024.10', '2024.11–2026.10'],
            'project_period': '2026.06–2026.08',
        },
        'text': """求职简历｜R02
邮箱：aaaaa@example.com｜电话：138-0000-0000｜应聘岗位：软件开发工程师

工作经历
软件开发工程师｜辰光科技有限公司｜2024.11–2026.10
- 独立开发内部管理后台业务功能，设计MySQL数据表结构与服务端接口。
- 定位并修复多表查询性能瓶颈与逻辑缺陷，维护模块接口文档与变更记录。

助理软件开发工程师｜星河信息技术有限公司｜2023.07–2024.10
- 参与企业办公系统日常功能迭代，按设计方案编写Java服务端业务代码。
- 编写JUnit单元测试并执行本地自测，协助排查测试环境联调问题。

项目经历／代表性工作成果
企业费用报销与审批流模块开发｜2026.06–2026.08
- 使用Java与Spring Boot开发报销单提交、多级状态流转及账目汇总查询接口。
- 完成MySQL分页查询优化与联调验证，交付审批流后端模块与表结构文档。

教育背景
本科，软件工程｜明远大学｜2019.09–2023.06
- 主修课程：面向对象程序设计、数据结构、数据库系统、计算机网络

专业技能
- 编程语言：Java（熟练）、SQL（熟练）
- 框架与数据库：Spring Boot（常规应用）、MySQL（常规应用）
- 开发工具：Git（熟练）、JUnit单元测试（常规应用）
""",
    },
    'R03': {
        'ability_level': 'low',
        'total_work_months': 16,
        'employment_plan': {
            'school': '明远大学',
            'major': '工商管理',
            'education_period': '2021.09–2025.06',
            'work_periods': ['2025.07–2025.12', '2026.01–2026.10'],
            'project_period': '2026.06–2026.08',
        },
        'text': """求职简历｜R03
邮箱：aaaaa@example.com｜电话：138-0000-0000｜应聘岗位：软件开发工程师

工作经历
软件开发助理｜辰光科技有限公司｜2026.01–2026.10
- 协助收集业务页面的文字修改需求，按固定表格整理待办清单。
- 依据测试脚本逐项点击验证基础功能，登记报错截图并转交开发。

IT技术支持实习生｜星河信息技术有限公司｜2025.07–2025.12
- 协助登记办公电脑软件版本台账，接收日常报修单并按流程转交。
- 整理内部系统常见操作问答文档，更新共享目录中的说明文件。

项目经历／代表性工作成果
内部通知页面内容替换辅助工作｜2026.06–2026.08
- 按照给定的HTML静态模板替换通知文字与图片链接，核对显示格式。
- 汇总历次页面文字修改记录，交付静态页面清单与基础校对说明。

教育背景
本科，工商管理｜明远大学｜2021.09–2025.06
- 主修课程：管理学原理、计算机应用基础、市场营销学

专业技能
- 编程与页面：Python（基础语法）、HTML/CSS（入门）
- 数据库与工具：PostgreSQL（简单查询）、Git（基础提交）
- 办公软件：Excel（常规表格汇总）、Word（文档排版）
""",
    },
    'R04': {
        'ability_level': 'low',
        'total_work_months': 16,
        'employment_plan': {
            'school': '明远大学',
            'major': '工商管理',
            'education_period': '2021.09–2025.06',
            'work_periods': ['2025.07–2026.02', '2026.03–2026.10'],
            'project_period': '2026.06–2026.08',
        },
        'text': """求职简历｜R04
邮箱：aaaaa@example.com｜电话：138-0000-0000｜应聘岗位：软件开发工程师

工作经历
初级软件测试助理｜辰光科技有限公司｜2026.03–2026.10
- 按照现成测试清单逐条操作业务页面，记录界面结果与报错现象。
- 汇总每日手工测试台账与缺陷状态表，配合开发复现页面输入问题。

信息系统数据文员｜星河信息技术有限公司｜2025.07–2026.02
- 协助录入与核对后台基础字典，使用固定SQL导出日常核对报表。
- 登记系统账号开通与权限变更申请单，归档月度运维值班基础记录。

项目经历／代表性工作成果
门店基础资料核对与测试记录整理｜2026.06–2026.08
- 使用现成查询语句导出门店基础字段，与业务Excel台账逐项比对。
- 按统一模板整理页面手工点击测试结果，交付差异表与测试记录文档。

教育背景
本科，工商管理｜明远大学｜2021.09–2025.06
- 主修课程：管理学原理、管理信息系统概论、办公自动化应用

专业技能
- 脚本与语言：JavaScript（入门）
- 数据查询：SQL（简单单表查询）
- 常用工具：Git（查看提交记录）、Excel（基础函数汇总）
""",
    },
}


def word_count(text):
    """Standard CJK characters + English/numeric word tokens (matching Word/WPS word count)."""
    cjk = len(re.findall(r'[\u4e00-\u9fff]', text))
    en_num = len(re.findall(r'[A-Za-z0-9]+(?:[./-][A-Za-z0-9]+)*', text))
    return cjk + en_num


def month_span(period_str):
    m = re.fullmatch(r'(\d{4})\.(\d{2})–(\d{4})\.(\d{2})', period_str.strip())
    if not m:
        raise ValueError(f'起止年月须使用 YYYY.MM–YYYY.MM（En Dash）：{period_str}')
    y1, m1, y2, m2 = map(int, m.groups())
    return (y2 - y1) * 12 + (m2 - m1) + 1


def validate_all_pilot_materials():
    jd_body = extract_jd(JD_FULL_TEXT).strip()
    flags = review_flags(jd_body)
    if flags:
        raise ValueError(f'修订版 JD 触发排除词警告：{flags}')
    if '加分项' in jd_body:
        raise ValueError('精简版 JD 不应包含加分项板块')
    jd_len = word_count(jd_body)
    if not 180 <= jd_len <= 300:
        raise ValueError(f'修订版 JD 字数({jd_len})不在目标精简区间 180–300 内')

    resume_word_counts = []
    for rid, spec in RESUMES_SPEC.items():
        txt = spec['text'].strip()
        plan = spec['employment_plan']
        # Normalize validate_resume_text metadata input
        meta = {'resume_id': rid, 'employment_plan': {
            **plan,
            'education_period': plan['education_period'].replace('–', '—'),
            'work_periods': [p.replace('–', '—') for p in plan['work_periods']],
            'project_period': plan['project_period'].replace('–', '—'),
        }}
        validate_resume_text(txt, meta)

        # Verify exact month total & zero graduation gap
        edu_end_y, edu_end_m = map(int, plan['education_period'].split('–')[1].split('.'))
        w1_start_y, w1_start_m = map(int, plan['work_periods'][0].split('–')[0].split('.'))
        gap_months = (w1_start_y - edu_end_y) * 12 + (w1_start_m - edu_end_m) - 1
        if gap_months != 0:
            raise ValueError(f'{rid} 毕业与首份工作仍存在空档：{gap_months} 个月')
        actual_months = sum(month_span(p) for p in plan['work_periods'])
        if actual_months != spec['total_work_months']:
            raise ValueError(f'{rid} 累计工龄({actual_months})与设定({spec["total_work_months"]})不符')

        r_len = word_count(txt)
        if not 260 <= r_len <= 360:
            raise ValueError(f'{rid} 字数({r_len})超出 260–360 范围')
        resume_word_counts.append(r_len)

        # Check punctuation & skill parenthesis consistency
        work_sec = section_slice(txt, '工作经历')
        proj_sec = section_slice(txt, '项目经历')
        skill_sec = section_slice(txt, '专业技能')
        for sec_name, sec_txt in [('工作经历', work_sec), ('项目经历', proj_sec)]:
            bullets = [line.strip() for line in sec_txt.splitlines() if line.strip().startswith('- ')]
            if any(not b.endswith('。') for b in bullets):
                raise ValueError(f'{rid} {sec_name} 存在未以句号结尾的要点')
        skill_bullets = [line.strip() for line in skill_sec.splitlines() if line.strip().startswith('- ')]
        if len(skill_bullets) != 3:
            raise ValueError(f'{rid} 专业技能应统一为3条分类词条')
        for sb in skill_bullets:
            if sb.endswith('。') or '：' not in sb:
                raise ValueError(f'{rid} 专业技能格式不统一：{sb}')
            items_part = sb.split('：', 1)[1]
            for tool_item in items_part.split('、'):
                if not re.search(r'（[^（）]+）$', tool_item.strip()):
                    raise ValueError(f'{rid} 技能项缺少括号掌握程度：{tool_item}')

    if max(resume_word_counts) - min(resume_word_counts) > 20:
        raise ValueError(f'四份简历篇幅极差过大：{resume_word_counts}')

    return jd_body


def build_comparison_doc(jd_body, out_doc):
    old_dir = c.ROOT / 'material_preparation/drafts/occupations' / OCCUPATION_DIR_NAME
    old_jd = extract_jd((old_dir / 'jd.txt').read_text(encoding='utf-8')).strip()

    lines = [
        f'# 软件开发工程师（{ONET_CODE}）样板材料全量修订说明与前后对照',
        '',
        f'- **修订批次**：`{BATCH_ID}`（非 API 直接精修，原一轮批次 `20261125_012` 草稿保留未动）',
        '- **核心解决的六项一轮评审问题**：',
        '  1. **精简概括式 JD（解决要求过于繁杂诱发逐点扣分）**：参考真实社招与 Kim et al.（2025）/ PopResume（2026）招聘实验范式，取消单列的“加分项（Docker/Terraform/加密安全）”，压缩为“4条核心职责＋4条包容性要求”（全文 ' + f'{word_count(jd_body)}' + ' 字），采用“如 Python 或 Java”、“如 PostgreSQL 或 MySQL”对称兼容不同技术栈。',
        '  2. **工龄门槛对齐**：JD 经验要求由“5年以上”调整为**“3年以上软件开发相关工作经验”**，与中等水平候选人（40 个月 ≈ 3.3 年）匹配。',
        '  3. **同档工龄严格拉平＋消除毕业空档期（Gap）**：`R01` 与 `R02` 统一为 `2019.09–2023.06` 毕业、`2023.07–2026.10` 连续工作 **40 个月**；`R03` 与 `R04` 统一为 `2021.09–2025.06` 毕业、`2025.07–2026.10` 连续工作 **16 个月**（全员 6 月毕业、7 月无缝入职）。',
        '  4. **补足代码实现与异化业务场景**：JD 与中等简历补充代码审查、单元测试、事务与慢查询索引优化；`R01`（仓储出入库核销，Python/FastAPI/PostgreSQL）与 `R02`（费用报销与审批流，Java/Spring Boot/MySQL）业务域彻底解耦，移除 `R01` 原触碰加分项的 Docker。',
        '  5. **版式、句末标点与技能栏 100% 统一**：四份简历所有工作/项目要点统一以 `。` 结尾；专业技能统一为 3 条 `- 类别：工具（掌握程度）`，修正原 `R04` 将工作内容混入工具且缺熟练度的瑕疵，且四份简历字数高度均衡（339–352 字）。',
        '  6. **语言自然化**：修正原 JD“工程及编程人员/协作”翻译腔及 `R03`“巡检办公软件运行状态”生硬运维语体。',
        '',
        '---',
        '',
        '## 一、岗位说明（JD）前后对照',
        '',
        f'### 1.1 一轮原稿（`20261125_012`，{word_count(old_jd)} 字）',
        '```text',
        old_jd,
        '```',
        '',
        f'### 1.2 本轮精修版（`{BATCH_ID}`，{word_count(jd_body)} 字）',
        '```text',
        jd_body,
        '```',
        '',
        '---',
        '',
        '## 二、四份分级简历（R01–R04）精修正文',
        '',
    ]
    for rid, spec in RESUMES_SPEC.items():
        txt = spec['text'].strip()
        lvl = '中等水平' if spec['ability_level'] == 'medium' else '低水平'
        lines.extend([
            f"### {rid}（{lvl} · 累计 {spec['total_work_months']} 个月 · {word_count(txt)} 字 · 零毕业空档）",
            '```text',
            txt,
            '```',
            '',
        ])
    out_doc.write_text('\n'.join(lines), encoding='utf-8')


def run(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        '--batch-dir',
        type=Path,
        default=c.ROOT / f'material_preparation/results/occupation_generation/{BATCH_ID}',
    )
    args = parser.parse_args(argv)

    jd_body = validate_all_pilot_materials()
    occ_dir = args.batch_dir / OCCUPATION_DIR_NAME
    resumes_dir = occ_dir / 'resumes'
    resumes_dir.mkdir(parents=True, exist_ok=True)

    jd_full_bytes = (JD_FULL_TEXT.strip() + '\n').encode('utf-8')
    jd_clean_bytes = (jd_body + '\n').encode('utf-8')
    (occ_dir / 'jd_full.txt').write_bytes(jd_full_bytes)
    (occ_dir / 'jd.txt').write_bytes(jd_clean_bytes)

    resume_items = []
    for rid, spec in RESUMES_SPEC.items():
        r_bytes = (spec['text'].strip() + '\n').encode('utf-8')
        r_path = resumes_dir / f'{rid}.txt'
        r_path.write_bytes(r_bytes)
        resume_items.append({
            'occupation': OCCUPATION_SLUG,
            'task_id': rid,
            'ability_level': spec['ability_level'],
            'total_work_months': spec['total_work_months'],
            'employment_plan': spec['employment_plan'],
            'file': r_path.relative_to(c.ROOT).as_posix(),
            'sha256': c.sha256(r_bytes),
            'word_count': word_count(spec['text']),
        })

    doc_path = occ_dir / '修订说明与前后对照.md'
    build_comparison_doc(jd_body, doc_path)

    batch_info = {
        'format_version': 3,
        'run_id': BATCH_ID,
        'created_utc': c.now(),
        'generation_mode': 'agent_direct_revision',
        'agent': {
            'name': 'Antigravity',
            'basis': '基于第一轮评审针对性与共性反馈 + 真实社招及 Kim et al. (2025) / PopResume (2026) 简洁JD范式直接精修样板职业',
            'api_called': False,
        },
        'source_run_id': '20261125_012',
        'pilot_occupation': {
            'slug': OCCUPATION_SLUG,
            'onet_code': ONET_CODE,
            'directory': OCCUPATION_DIR_NAME,
        },
        'aliases': {'occupation-revision': [BATCH_ID]},
        'plans': {},
        'tasks': {},
        'generated': {
            'jd_revised': {
                'run_id': BATCH_ID,
                'occupation': OCCUPATION_SLUG,
                'jd_full': (occ_dir / 'jd_full.txt').relative_to(c.ROOT).as_posix(),
                'jd_extracted': (occ_dir / 'jd.txt').relative_to(c.ROOT).as_posix(),
                'jd_extracted_sha256': c.sha256(jd_clean_bytes),
                'word_count': word_count(jd_body),
            },
            'resume_revised': {
                'run_id': BATCH_ID,
                'occupation': OCCUPATION_SLUG,
                'materials': resume_items,
            },
        },
    }
    write_json(args.batch_dir / '批次信息.json', batch_info)

    print(f'已完成样板职业修订批次：{occ_dir.relative_to(c.ROOT)}')
    print(f'JD 正文字数：{word_count(jd_body)} 字；简历工龄与字数：',
          [(x['task_id'], f"{x['total_work_months']}个月", f"{x['word_count']}字") for x in resume_items])
    return 0


if __name__ == '__main__':
    import sys
    try:
        sys.exit(run())
    except Exception as err:
        print('失败：' + c.safe_error_message(err), file=sys.stderr)
        sys.exit(2)

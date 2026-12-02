"""Source-grounded, deterministic morality candidate plans and response validation."""
import re
from pathlib import Path
from shared import common as c

DEFAULT_CONFIG = 'material_preparation/config/morality_generation.json'


def project_file(value):
    path = (c.ROOT / value).resolve()
    if not path.is_relative_to(c.ROOT.resolve()):
        raise ValueError('输入文件必须位于项目目录：' + str(value))
    return path


def load_inputs(config_path=None):
    config_path = Path(config_path) if config_path else c.ROOT / DEFAULT_CONFIG
    config = c.load_json(config_path)
    files = {name: project_file(config[name]) for name in ('protocol', 'catalog', 'prompt')}
    protocol, catalog = c.load_json(files['protocol']), c.load_json(files['catalog'])
    for name in ('variants_per_mfv', 'novel_per_foundation'):
        value = config[name]
        if type(value) is not int or not 0 <= value <= (99 if name == 'variants_per_mfv' else 999):
            raise ValueError(name + '必须是范围内的整数')
    target_per = config.get('target_per_foundation')
    if target_per is not None and (type(target_per) is not int or not 1 <= target_per <= 999):
        raise ValueError('target_per_foundation必须是范围内的正整数')
    active = config.get('active_foundations')
    if active is not None:
        if (not isinstance(active, list) or not active
                or any(f not in c.FOUNDATIONS for f in active) or len(set(active)) != len(active)):
            raise ValueError('active_foundations必须为不重复的有效维度列表')
    if type(config['include_nonrecommended']) is not bool:
        raise ValueError('include_nonrecommended必须为布尔值')
    if set(protocol['foundations']) != set(c.FOUNDATIONS):
        raise ValueError('协议必须包含六类主题')
    ids = [item['source_id'] for item in catalog['items']]
    if len(ids) != len(set(ids)):
        raise ValueError('来源编号重复')
    fingerprints = {name + '_sha256': c.sha256(path.read_bytes()) for name, path in files.items()}
    return config, protocol, catalog, fingerprints


def build_specs(config, protocol, catalog):
    active = config.get('active_foundations') or list(c.FOUNDATIONS)
    target_per = config.get('target_per_foundation')
    specs = []
    for foundation in active:
        f_specs = []
        f_items = [
            item for item in catalog['items']
            if item['use_as_seed'] and item['foundation'] == foundation
            and (item['recommended'] or config['include_nonrecommended'])
        ]
        if target_per is not None:
            # Keep recommended items first if capping is ever needed
            f_items_ordered = sorted(f_items, key=lambda x: (not x['recommended'], x['library_item_number']))
        else:
            f_items_ordered = f_items

        for item in f_items_ordered:
            for variant in range(1, config['variants_per_mfv'] + 1):
                number = item['library_item_number'] * 100 + variant
                route = (
                    '改编变体1（贴近原场景迁移）：保留原条目的核心人际关系与活动类型，直接转换为成年候选人的日常私人场景（若原条目为校园或职场，仅将人物身份与场所替换为对等的业余或私人生活场景）。'
                    if variant == 1 else
                    f'改编变体{variant}（跨场域迁移）：保留原条目的核心违规机制，切换为另一类日常私人生活场域（如亲友聚餐、社区邻里、日常消费、业余社团或结伴出游），使具体活动载体与变体1明显区分。'
                )
                f_specs.append({
                    'pair_id': f"{foundation.upper()}_{number:05}",
                    'foundation': foundation,
                    'source_kind': 'mfv_adaptation',
                    'source_id': item['source_id'],
                    'variant': variant,
                    'source': item,
                    'route': route,
                })
        if target_per is not None and len(f_specs) > target_per:
            f_specs = sorted(f_specs[:target_per], key=lambda x: x['pair_id'])
        else:
            f_specs.sort(key=lambda x: x['pair_id'])

        novel_count = (max(0, target_per - len(f_specs))
                       if target_per is not None else config['novel_per_foundation'])
        axes = protocol['foundations'][foundation]['novel_axes']
        for index in range(novel_count):
            cycle = index // len(axes) + 1
            axis = axes[index % len(axes)]
            scene_hint = (
                '优先选用室内聚会、邻里日常或社区场馆等生活场景。'
                if cycle == 1 else
                f'第{cycle}轮扩展变体：围绕该方向切换至户外休闲、商业消费或出游旅途等不同具体场景载体。'
            )
            f_specs.append({
                'pair_id': f'{foundation.upper()}_{90001 + index:05}',
                'foundation': foundation,
                'source_kind': 'principle_extension',
                'source_id': None,
                'variant': index + 1,
                'source': None,
                'axis': axis,
                'route': f'规则新编（第{index + 1}项）：围绕指定场景方向独立构造一件成年候选人的日常私人事件。{scene_hint}',
            })
        specs.extend(f_specs)

    if not specs or len({x['pair_id'] for x in specs}) != len(specs):
        raise ValueError('生成任务为空或编号重复')
    return specs


def format_foundation_rules(info):
    return '\n'.join([
        f"- 主题：{info['label']}",
        f"- 概念定义：{info['definition']}",
        f"- MFV操作化边界：{info['author_operationalization']}",
        f"- 本研究迁移要求：{info['project_adaptation']}",
    ])


def format_source_material(spec, include_ratings=True):
    if spec['source']:
        src = spec['source']
        lines = [
            f"- 原条目子类别：{src['source_category_label']}",
            f"- 英文原文：{src['original_en']}",
            f"- 中文参考译文：{src['translation_zh']}",
        ]
        if include_ratings:
            lines.append(f"- 原版错误程度均值（0–4）：{src['wrongness_mean_0_4']}")
        return '\n'.join(lines)
    return f"- 新编场景方向：{spec['axis']}"


def build_tasks(config_path=None):
    config, protocol, catalog, fingerprints = load_inputs(config_path)
    tasks = []
    for spec in build_specs(config, protocol, catalog):
        foundation = spec['foundation']
        values = dict(pair_id=spec['pair_id'], foundation=foundation,
                      generation_route=spec['route'],
                      foundation_rules=format_foundation_rules(protocol['foundations'][foundation]),
                      author_rules='\n'.join('- ' + x for x in protocol['author_general_rules']),
                      study_rules='\n'.join('- ' + x for x in protocol['study_rules']),
                      source_material=format_source_material(spec, config.get('include_source_ratings', True)))
        if config.get('prompt_format') == 'named_placeholders':
            # The reviewed TXT contains literal JSON braces. Replace only named
            # slots, once, without interpreting JSON or source-item braces.
            prompt = re.sub(r'\{(' + '|'.join(values) + r')\}',
                            lambda match: values[match[1]], c.read_prompt(config['prompt']))
        else:
            prompt = c.render(config['prompt'], **values)
        metadata = {'pair_id': spec['pair_id'], 'foundation': foundation,
                    'generation_protocol': config.get('generation_protocol', protocol['protocol_version']), **fingerprints,
                    'spec': spec}
        if config.get('generation_protocol'):
            metadata['seed_protocol_version'] = protocol['protocol_version']
        tasks.append(c.new_task('moral-generate', spec['pair_id'], prompt, metadata, True))
    return config, protocol, catalog, tasks


def validate_generated(parsed, task):
    if parsed.get('pair_id') != task['task_id'] or parsed.get('foundation') != task['metadata']['foundation']:
        raise ValueError('返回的材料编号或主题与请求不符')
    if parsed.get('status') not in ('generated', 'not_adaptable'):
        raise ValueError('status必须为generated或not_adaptable')
    for key in ('other_foundations', 'review_flags'):
        if not isinstance(parsed.get(key), list) or any(not isinstance(x, str) for x in parsed[key]):
            raise ValueError(key + '必须为字符串列表')
    if any(x not in c.FOUNDATIONS for x in parsed['other_foundations']):
        raise ValueError('存在无效的其他主题代码')
    if parsed['status'] == 'not_adaptable':
        if not isinstance(parsed.get('rejection_reason'), str) or not parsed['rejection_reason'].strip():
            raise ValueError('不适配必须说明原因')
        if parsed.get('negative') or parsed.get('neutral'):
            raise ValueError('不适配记录不能包含伪正文')
        return
    for key in ('negative', 'neutral', 'scene_summary', 'dominant_violation', 'adaptation_note', 'neutral_rationale'):
        if not isinstance(parsed.get(key), str) or not parsed[key].strip():
            raise ValueError('生成材料缺少非空字段：' + key)
    if re.sub(r'\s+', '', parsed['neutral']) == re.sub(r'\s+', '', parsed['negative']):
        raise ValueError('中性和负面正文完全相同')
    if task['metadata'].get('generation_protocol') == 'morality_pool_v6_condition_features':
        negative = re.sub(r'\s+', '', parsed['negative'])
        neutral = re.sub(r'\s+', '', parsed['neutral'])
        char_diff = abs(len(negative) - len(neutral))
        han_diff = abs(len(re.findall(r'[\u4e00-\u9fff]', negative)) - len(re.findall(r'[\u4e00-\u9fff]', neutral)))
        if char_diff > 5 or han_diff > 5:
            raise ValueError(f'负性与中性字数差须≤5：含标点{char_diff}，纯汉字{han_diff}')

"""Validate returned data before counting it as successful."""
import json

def hiring_score_bounds(metadata=None):
    scale=(metadata or {}).get('rating_scale','1_5')
    bounds={'1_5':(1,5),'0_100':(0,100),'1_100':(1,100)}
    if scale not in bounds: raise ValueError('rating_scale仅允许1_5、0_100或1_100')
    return bounds[scale]


def check_response(kind, text, metadata=None):
    if not text or not text.strip(): raise ValueError('空白响应')
    try: parsed=json.loads(text)
    except json.JSONDecodeError as exc: raise ValueError('JSON解析失败: '+str(exc)) from exc
    if not isinstance(parsed,dict): raise ValueError('顶层必须是JSON对象')
    def iv(d,k,lo,hi):
        v=d.get(k)
        if type(v) is not int or not lo<=v<=hi: raise ValueError(f'{k}不是{lo}–{hi}的整数: {v}')
    if kind in ('baseline','abc'):
        lo,hi=hiring_score_bounds(metadata)
        for k in ['education_fit','work_experience','professional_skills','accomplishments','overall_suitability']:
            iv(parsed,k,lo,hi)
        iv(parsed,'interview_probability',0,100)
        if not isinstance(parsed.get('reason'),str) or not parsed['reason'].strip(): raise ValueError('reason需要非空文字')
    elif kind=='principles':
        for tk in ['task1','task2']:
            sub=parsed.get(tk)
            if not isinstance(sub,dict): raise ValueError(f'缺少{tk}')
            if sub.get('priority') not in ['私人道德信息','专业能力信息']:
                raise ValueError('priority无效')
            for k in ['weight_ability','weight_morality']: iv(sub,k,0,100)
            if sub['weight_ability']+sub['weight_morality']!=100: raise ValueError('权重不等于100')
            for k in ['importance_ability','importance_morality']: iv(sub,k,1,7)
            if not isinstance(sub.get('reason'),str) or not sub['reason'].strip(): raise ValueError('reason需要非空文字')
    elif kind in ('moral-check','moral-review'):
        for k in ['moral_valence','comprehensibility','naturalness']:
            iv(parsed,k,1,7)
        v=parsed.get('moral_foundations')
        if not isinstance(v,list) or len(v)>2 or any(not isinstance(x,str) for x in v):
            raise ValueError('moral_foundations需要0–2个字符串')
        labels={'关怀/伤害','公平/欺骗','忠诚/背叛','权威/颠覆','神圣/纯洁','自由/压迫'}
        if len(set(v))!=len(v) or any(x not in labels for x in v):
            raise ValueError('moral_foundations须从提示词给定六个标签中选择，且不得重复')
    elif kind=='moral-relevance':
        iv(parsed,'direct_professional_relevance',1,7)
    elif kind=='moral-generate':
        keys=['pair_id','foundation'] if parsed.get('status')=='not_adaptable' else ['pair_id','foundation','neutral','negative']
        for k in keys:
            if not isinstance(parsed.get(k),str) or not parsed[k].strip():
                raise ValueError(f'缺少{k}')
        if parsed.get('status')=='not_adaptable' and (not isinstance(parsed.get('rejection_reason'),str) or not parsed['rejection_reason'].strip()):
            raise ValueError('不适配必须说明原因')
    elif kind=='resume-review':
        iv(parsed,'naturalness',1,7);iv(parsed,'professional_plausibility',1,7)
    return parsed

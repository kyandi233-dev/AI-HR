"""Reuse identical inputs across material versions, retaining planned repeats."""
from copy import deepcopy
from . import common as c


def deduplicate_tasks(tasks):
    groups={}
    for task in tasks:
        key=c.canonical({'kind':task['task'],'messages':task['messages'],'json_mode':task['json_mode'],
                         'repeat':task['metadata'].get('repeat',1)})
        groups.setdefault(key,[]).append(task)
    result=[]
    for members in groups.values():
        # Deterministic ownership keeps source variants from changing the record ID.
        owner=min(members,key=lambda t:t['task_id']);task=deepcopy(owner)
        if len(members)>1:
            task['metadata']['material_memberships']=[
                {'task_id':t['task_id'],**deepcopy(t['metadata'])}
                for t in sorted(members,key=lambda t:t['task_id'])]
        result.append(task)
    return result

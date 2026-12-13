"""Run the four formal batches in sequence. Preview by default, resume with --execute."""
import argparse
import copy
import re
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event

from shared import cli, common as c, storage as st, exports
from shared.batch import freeze
from shared.validation import check_response

PLANS = [
    ("exp_1_principles/config/principles_main001.json", "exp1_principles_main001", 200),
    ("exp_2_material_evaluation/config/six_foundations_morality.json", "exp2_morality_main001", 1800),
    ("exp_2_material_evaluation/config/six_foundations_relevance.json", "exp2_relevance_main001", 1800),
    ("exp_3_hiring/plans/six_foundations/hiring.json", "exp3_six_foundations_main001", 36100),
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(tasks, settings, args):
    expected = dict((run, n) for _, run, n in PLANS)
    require(args.stage == 'main' and len(tasks) == expected[args.run_id], 'Unexpected batch')
    require(len({t['task_id'] for t in tasks}) == len(tasks), 'Duplicate task')
    profile = settings['profiles'][c.TASK_TO_PROFILE[args.task]]
    require((profile['model'], profile['temperature'], profile['thinking']) ==
            ('deepseek-flash', 1, 'disabled'), 'Unexpected model settings')
    width = {'abc':722, 'principles':4}.get(args.task, 360)
    require(Counter(t['messages'][0]['content'] for t in tasks).most_common()[0][1] == args.repeat
            and len(set(t['messages'][0]['content'] for t in tasks)) == width, 'Unexpected stimuli')
    if args.task == 'abc':
        require(args.rating_scale == '1_100' and args.repeat == 50, 'Wrong rating scale or repeat')
        for i in range(50):
            block = tasks[i*width:(i+1)*width]
            meta = [t['metadata'] for t in block]
            require(all(m['repeat'] == i+1 for m in meta), 'Round mismatch')
            require(len({t['messages'][0]['content'] for t in block}) == width, 'Duplicate in round')
            for rid in ('R01','R02'):
                require(Counter(m['condition'] for m in meta if m['resume_id']==rid) ==
                        {'A':1,'B':180,'C':180}, 'Missing condition')
                for cond in ('B','C'):
                    require({m['pair_id'] for m in meta if m['resume_id']==rid and m['condition']==cond}
                            == set(args.source_pair_ids), 'Missing pair')
    print(c.now(), args.run_id, 'verified', len(tasks), flush=True)


def collect(tasks, settings, args):
    verify(tasks, settings, args)
    require(c.load_api_key(), 'Missing API key')
    base = st.path_for(tasks[0], args.run_id)
    freeze(tasks, settings, args)
    st.index_batch_inputs(tasks, args.run_id)
    settings['_program_sha256'] = c.program_sha256()
    seen = set()
    stop = Event()
    stages = [722,3610,14440,36100] if args.task == 'abc' else [len(tasks)]
    done = 0

    def run_one(index):
        if stop.is_set():
            return False
        task = tasks[index]
        trial = copy.copy(args)
        trial.sequence = index + 1
        status = st.record_task(task, settings, trial)
        last = st.input_files(base, task['task_id'])[-1]
        out = c.load_json(last.with_name(last.name.replace('.input.json','.output.json')))
        if status == 'error':
            error = out.get('error_message','')
            if (re.match(r'^(?:error code:\s*|http\s+)?40[123]\b', error, re.I)
                    or 'insufficient balance' in error.lower()
                    or 'authentication' in error.lower()):
                stop.set()
            return False
        require(out['status']=='ok' and out['finish_reason']=='stop' and
                out['returned_model']=='deepseek-flash' and out['sequence']==index+1,
                'Check response ' + task['task_id'])
        check_response(args.task, out['answer'], task['metadata'])
        return out['api_id']

    for end in stages:
        pending = list(range(done,end))
        for attempt in range(3):
            failed = []
            with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
                for start in range(0,len(pending),100):
                    group = pending[start:start+100]
                    for index, answer in zip(group, pool.map(run_one, group)):
                        if not answer:
                            failed.append(index)
                        else:
                            require(answer not in seen, 'Duplicate API id')
                            seen.add(answer)
                    print(c.now(),args.run_id,'valid',len(seen),'target',end,'errors',len(failed),flush=True)
                    require(not stop.is_set() and len(failed) <= max(10, (start+100)*.05),
                            'Paused after API errors')
            pending = failed
            if not failed:
                break
            time.sleep(4)
        rows = exports.batch_rows(base)
        exports.write_csv(base/'results.csv',rows,args.task)
        # Resuming beyond an earlier checkpoint leaves later rounds on disk.
        valid_ids = [r['task_id'] for r in rows if r['status']=='ok' and r['sequence'] <= end]
        require(not pending and len(seen)==end and len(valid_ids)==end
                and set(valid_ids)=={t['task_id'] for t in tasks[:end]},
                'Missing valid answers at checkpoint')
        done = end
        print(c.now(),args.run_id,'checkpoint passed',end,flush=True)
    st.clear_input_index()
    return 0


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--execute',action='store_true')
    options = parser.parse_args()
    for path, run, count in PLANS:
        plan = Path(__file__).parent / path
        require(c.load_json(plan)['run_id']==run, 'Wrong run ID')
        flags = ['--execute','--retry-failed'] if options.execute else ['--limit','1']
        cli.main(['run','--batch',str(plan),'--concurrency','10',*flags],batch_runner=collect)
    print('Completed', 'formal study' if options.execute else 'preview', flush=True)

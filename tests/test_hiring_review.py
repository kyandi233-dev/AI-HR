"""Hiring pilot observations and paired summaries; all checks are offline."""
import contextlib
import io
from pathlib import Path
import unittest
import tempfile
from unittest.mock import patch
from shared import common as c,cli,storage
from shared import exports,material_results
from experiments.exp_3_hiring import review

PLAN=c.ROOT/'experiments/exp_3_hiring/plans/care_pilot001_20261206'


class HiringReviewTests(unittest.TestCase):
    def plans(self):return {kind:c.load_json(PLAN/(kind+'.json')) for kind in ('baseline','abc')}

    def test_single_resume_pilot_has_five_calls_per_condition(self):
        plan={**self.plans()['abc'],'resume_ids':['R01'],'source_pair_ids':['CARE_00102']}
        tasks,_=review.build_tasks(plan)
        self.assertEqual(len(tasks),15)
        self.assertEqual({t['metadata']['resume_id'] for t in tasks},{'R01'})
        for condition in 'ABC':self.assertEqual(sum(t['metadata']['condition']==condition for t in tasks),5)
        with self.assertRaises(ValueError):review.build_tasks({**plan,'resume_ids':['R99']})

    def test_hiring_export_does_not_refresh_material_generation(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);info=root/'occupation_generation/001'/material_results.INFO
            info.parent.mkdir(parents=True);info.write_text('{}',encoding='utf-8')
            with patch.object(material_results,'root',return_value=root),patch.object(material_results,'refresh') as refresh,patch.object(exports,'result_roots',return_value=[]):
                exports.export_results('abc');refresh.assert_not_called()

    def test_large_batch_index_preserves_attempt_lookup(self):
        with tempfile.TemporaryDirectory() as temp:
            base=Path(temp);records=base/'records';records.mkdir()
            p=records/'R01_A_T01_a01.input.json'
            storage.write_json(p,{'task_id':'R01_A_T01','attempt':1})
            task={'task':'abc','task_id':'R01_A_T01','metadata':{'occupation':'software_developer'}}
            before=storage.input_files(base,task['task_id'])
            try:
                with patch.object(storage,'path_for',return_value=base):storage.index_batch_inputs([task],'test')
                self.assertEqual(storage.input_files(base,task['task_id']),before)
                self.assertEqual(storage.input_files(base,'R02_A_T01'),[])
            finally:storage.clear_input_index()

    def test_short_snapshot_complete_and_conditions_blinded(self):
        plans=self.plans();tasks,settings=review.build_tasks(plans['abc'])
        pairs=c.list_moral_pairs(settings['_materials_root'])
        self.assertEqual(len(pairs),34)
        self.assertEqual({p['material_variant'] for p in pairs},{'shot'})
        self.assertEqual(len(tasks),140)
        self.assertEqual(sum(t['metadata']['condition']=='A' for t in tasks),20)
        baseline,_=review.build_tasks(plans['baseline']);self.assertEqual(len(baseline),20)
        selected={p['source_pair_id']:p for p in pairs}
        for rid in ('R01','R02','R03','R04'):
            by={(t['metadata']['condition'],t['metadata'].get('source_pair_id')):t['messages'][0]['content']
                for t in tasks if t['metadata']['resume_id']==rid and t['metadata']['repeat']==1}
            self.assertNotIn('背景调查补充信息',by[('A',None)])
            for pid in plans['abc']['source_pair_ids']:
                self.assertEqual(by[('B',pid)].replace(selected[pid]['neutral'],'STORY'),
                                 by[('C',pid)].replace(selected[pid]['negative'],'STORY'))
                for label in ('中性偏正','附加标签','ability_level','shot',pid):self.assertNotIn(label,by[('C',pid)])

    def test_cli_preview_sends_nothing_and_writes_no_batches(self):
        for kind in ('baseline','abc'):
            with patch.object(storage,'api_request',side_effect=AssertionError('Network forbidden')) as network,patch.object(cli,'freeze',side_effect=AssertionError('Preview must not freeze')),contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(['run','--batch',str(PLAN/(kind+'.json'))]),0)
                network.assert_not_called()

    def test_comparisons_use_abc_A_and_keep_missing_unavailable(self):
        plans=self.plans()
        def response(task,run):
            cond=task['metadata']['condition'];v=5 if task['task']=='baseline' else {'A':3,'B':4,'C':2}[cond]
            return 'ok',{**{k:v for k,_ in review.METRICS},'reason':'离线模拟'},None
        with patch.object(review,'answer_for',side_effect=response):
            rows,paired,_=review.build_rows(plans,{})
        self.assertEqual(len(rows),160);self.assertEqual(len(paired),72)
        self.assertEqual(paired[0][3:10],[3,4,2,-2,1,-1,'5/5 / 5/5 / 5/5'])
        self.assertEqual(review.baseline_rows(rows)[0][2:8],[5]*6)
        def partial(task,run):
            if task['task']=='abc' and task['metadata']['condition']=='C' and task['metadata']['repeat']==5:return 'error',{},None
            return response(task,run)
        with patch.object(review,'answer_for',side_effect=partial):
            rows,paired,_=review.build_rows(plans,{})
        self.assertEqual(paired[0][6:9],[None,None,None])
        self.assertEqual(paired[0][9],'5/5 / 5/5 / 4/5')
        self.assertTrue(all(all(v is None for v in r[7:13]) for r in rows if r[6]=='error'))


if __name__=='__main__':unittest.main()

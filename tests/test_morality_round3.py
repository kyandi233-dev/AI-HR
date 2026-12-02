"""The current reviewed prompt must drive real requests without old length gates."""
import copy
import unittest
import tempfile
from pathlib import Path
from shared import common as c
from shared.api import request_kwargs
from unittest.mock import patch
from material_preparation.scripts.morality_inputs import build_tasks,validate_generated

CONFIG=Path(__file__).resolve().parents[1]/'material_preparation/config/morality_round3.json'

class MoralityRound3Tests(unittest.TestCase):
    def test_round3_renders_current_literal_json_template_and_thinking_profile(self):
        config,_,_,tasks=build_tasks(CONFIG)
        self.assertEqual(len(tasks),50)
        self.assertEqual({t['metadata']['foundation'] for t in tasks},{'fairness'})
        self.assertEqual(config['review_layout'],'single_master')
        for task in tasks:
            text=task['messages'][0]['content']
            self.assertIn('小于10为参考目标',text)
            self.assertNotIn('原版错误程度均值',text)
            self.assertNotIn('字数差须≤5',text)
            self.assertIn('"pair_id":"'+task['task_id']+'"',text)
            self.assertNotIn('{source_material}',text)
            self.assertEqual(task['metadata']['generation_protocol'],'morality_v3_fluent_reference')
        kwargs=request_kwargs(c.load_settings('moral-generate'),tasks[0])
        self.assertEqual(kwargs['model'],'deepseek-flash')
        self.assertEqual(kwargs['extra_body'],{'thinking':{'type':'enabled'}})
        self.assertNotIn('temperature',kwargs)

    def test_length_above_reference_is_not_a_generation_failure(self):
        *_,tasks=build_tasks(CONFIG)
        task=tasks[0]
        parsed={'pair_id':task['task_id'],'foundation':'fairness','status':'generated',
                'negative':'候选人在朋友的桌游聚会上，趁朋友不注意偷拿计分筹码，并把它藏进了自己的筹码堆里。',
                'neutral':'候选人与朋友一起玩桌游。',
                'scene_summary':'朋友桌游聚会','dominant_violation':'偷取筹码作弊',
                'adaptation_note':'转为私人场景','neutral_rationale':'同一活动',
                'other_foundations':[],'review_flags':[],'rejection_reason':''}
        validate_generated(parsed,task)
        old=copy.deepcopy(task);old['metadata']['generation_protocol']='morality_pool_v6_condition_features'
        with self.assertRaisesRegex(ValueError,'字数差须≤5'):validate_generated(parsed,old)

    def test_master_export_refuses_to_overwrite_any_existing_review(self):
        from material_preparation.scripts.review_support.morality_master import export_master
        with tempfile.TemporaryDirectory() as temp,patch.object(c,'ROOT',Path(temp)):
            folder=Path(temp)/'review/round3';folder.mkdir(parents=True)
            target=folder/'moral_master.xlsx';target.write_bytes(b'user edited workbook')
            with self.assertRaisesRegex(ValueError,'停止重导出'):
                export_master({'review_dir':'review/round3'},[],{},Path(temp),'test',[],None,None)
            self.assertEqual(target.read_bytes(),b'user edited workbook')

    def test_master_retains_full_numeric_scoring_and_prompt_notes(self):
        from material_preparation.scripts.review_support.morality_master import HEADERS,SCORES,note_specs
        self.assertEqual(len(SCORES),7)
        self.assertEqual(HEADERS[6:13],SCORES)
        self.assertEqual(HEADERS[13:15],['结论','问题'])
        config=c.load_json(CONFIG)
        root=c.ROOT/'material_preparation/results/morality_generation/20261202_012'
        specs=note_specs(config,root,'20261202_012')
        self.assertEqual([s['name'] for s in specs],['ScoringRules','PromptNotes'])
        self.assertEqual([r[0] for r in specs[0]['rows'][:7]],SCORES)
        self.assertIn('小于10',str(specs[1]['rows']))

if __name__=='__main__':unittest.main()

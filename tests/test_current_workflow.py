"""Current ordinary-qualified resumes and isolated team generation, offline."""
import copy
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from types import SimpleNamespace
from material_preparation.scripts.generate_resumes import neutral_tasks
from material_preparation.scripts.resume_inputs import validate_resume_text
from material_preparation.scripts.morality_inputs import build_tasks
from shared import common as c


class CurrentWorkflowTests(unittest.TestCase):
    def profile(self):
        return dict(education_level='本科',major='软件工程',school='明远大学',
            education_period='2019.09—2023.06',work_periods=['2023.07—2024.12','2025.01—2026.10'],
            companies=['星河信息技术有限公司','辰光科技有限公司'],roles=['开发工程师','开发工程师'],
            project_period='2026.06—2026.08',total_work_months=40,skill_focus='Python（熟练）',
            qualification_evidence='教育专业及常规开发经验满足给定JD要求')

    def make(self,profile=None,occupation='software_developer'):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'profile.json'
            path.write_text(json.dumps({'occupations':{'software_developer':[profile or self.profile()]}}),encoding='utf-8')
            args=SimpleNamespace(occupation=occupation,count=1,start_index=1,resume_profile=path)
            return neutral_tasks('resume',args,'岗位说明',{},'{"sections":[]}',{})

    def test_explicit_occupation_profile_and_response_contract(self):
        task=self.make()[0]
        self.assertEqual(task['metadata']['ability_level'],'neutral')
        self.assertIn('total_work_months',task['messages'][0]['content'])
        meta=task['metadata'];p=meta['employment_plan']
        body='求职简历｜R01\n教育背景\n本科，软件工程｜明远大学\n工作经历\n'+'\n'.join(p['work_periods'])+'\n项目经历\n'+p['project_period']+'\n专业技能\nPython（熟练）'
        validate_resume_text(body,meta)
        with self.assertRaises(ValueError):validate_resume_text(body.replace('本科，','2023年毕业，本科，'),meta)
        with self.assertRaisesRegex(ValueError,'未覆盖职业'):self.make(occupation='registered_nurses')

    def test_date_and_role_consistency_before_generation(self):
        for change in ({'total_work_months':41},{'roles':['开发工程师']},
                       {'work_periods':['2023.07—2025.01','2025.01—2026.10']},
                       {'project_period':'2027.01—2027.02'}):
            with self.subTest(change=change),self.assertRaises(ValueError):
                self.make({**self.profile(),**change})
        args=SimpleNamespace(resume_profile=None)
        with self.assertRaisesRegex(ValueError,'resume-profile'):neutral_tasks('resume',args,'',{},'',{})

    def test_four_team_plans_have_distinct_ownership_and_same_prompt(self):
        runs=set();reviews=set();ids=set();prompts=set()
        for foundation in ['loyalty','authority','sanctity','liberty']:
            config,_,_,tasks=build_tasks(c.ROOT/f'material_preparation/config/team/{foundation}.json')
            self.assertEqual(len(tasks),50)
            self.assertEqual({t['metadata']['foundation'] for t in tasks},{foundation})
            self.assertFalse(ids & {t['task_id'] for t in tasks})
            ids.update(t['task_id'] for t in tasks)
            runs.add(config['run_id']);reviews.add(config['review_dir'])
            prompts.update(t['metadata']['prompt_sha256'] for t in tasks)
            self.assertTrue(all('{source_material}' not in t['messages'][0]['content'] for t in tasks))
        self.assertEqual((len(runs),len(reviews),len(prompts)),(4,4,1))

    def test_generation_without_explicit_config_cannot_send_requests(self):
        from material_preparation.scripts.run_morality_generation import run
        with patch('material_preparation.scripts.run_morality_generation.preview') as preview:
            with self.assertRaisesRegex(ValueError,'显式指定'):run(['--execute'])
            preview.assert_not_called()

    def test_team_review_notes_use_actual_foundation_composition_and_flags(self):
        from material_preparation.scripts.review_support.morality_master import note_specs
        for foundation in ['loyalty','authority','sanctity','liberty']:
            config,_,_,tasks=build_tasks(c.ROOT/f'material_preparation/config/team/{foundation}.json')
            row=[None]*17;row[0]=tasks[0]['task_id'];row[15]='本条待核对'
            specs=note_specs(config,c.ROOT/'material_preparation/results/morality_generation'/config['run_id'],config['run_id'],[row])
            text=str(specs)
            self.assertIn(c.FOUNDATION_CN[foundation],text)
            self.assertIn(row[0]+'：本条待核对',text)
            self.assertNotIn('FAIRNESS_',text)
            self.assertNotIn('公平／欺骗50对',text)


if __name__=='__main__':unittest.main()

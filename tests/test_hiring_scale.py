"""Rating-scale routing and stored observations; no API calls."""
import copy,json,tempfile,unittest,contextlib,io
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from shared import common as c,storage,exports
from shared.validation import check_response
from experiments.exp_3_hiring import review

class HiringScaleTests(unittest.TestCase):
    def answer(self,value):
        return {**{k:value for k in ['education_fit','work_experience','professional_skills','accomplishments','overall_suitability']},'interview_probability':70,'reason':'依据岗位与专业经历评价。'}

    def test_boundaries_and_default_scale(self):
        for value in [0,63,100]:
            check_response('abc',json.dumps(self.answer(value)),{'rating_scale':'0_100'})
        for value in [-1,101,2.5,True]:
            with self.assertRaises(ValueError):check_response('abc',json.dumps(self.answer(value)),{'rating_scale':'0_100'})
        for value in [0,6,63]:
            with self.assertRaises(ValueError):check_response('abc',json.dumps(self.answer(value)))
        check_response('abc',json.dumps(self.answer(3)))
        with self.assertRaises(ValueError):check_response('abc',json.dumps(self.answer(3)),{'rating_scale':'unknown'})

    def test_prompt_changes_scale_but_not_stimuli(self):
        old={**c.load_json(c.ROOT/'experiments/exp_3_hiring/plans/care_pilot001_20261206/abc.json'),
             'source_pair_ids':['CARE_00102'],'resume_ids':['R01']}
        newer={**old,'run_id':'offline_scale100','rating_scale':'0_100'}
        old_tasks,_=review.build_tasks(old);new_tasks,_=review.build_tasks(newer)
        self.assertEqual(len(new_tasks),15)
        before={t['task_id']:t for t in old_tasks}
        for t in new_tasks:
            self.assertEqual(t['metadata']['rating_scale'],'0_100')
            self.assertIn('均为0–100整数的匹配程度评分',t['messages'][0]['content'])
            self.assertNotIn('均为1–5的整数',t['messages'][0]['content'])
            # Sections containing JD, resume and background are identical.
            def stimuli(task):return task['messages'][0]['content'].split('【招聘评价任务】')[0]
            self.assertEqual(stimuli(t),stimuli(before[t['task_id']]))
        # Default tasks retain their legacy metadata contract. This test does not
        # depend on collected API outputs, which are outside the test fixtures.
        for t in old_tasks:
            self.assertNotIn('rating_scale',t['metadata'])
            self.assertIn('均为1–5的整数',t['messages'][0]['content'])

    def test_storage_validates_scale_and_exports_label(self):
        for scale,value,expected in [('0_100',63,'ok'),('1_5',63,'error')]:
            with self.subTest(scale=scale),tempfile.TemporaryDirectory() as temp:
                base=Path(temp);settings=copy.deepcopy(c.load_settings('abc'))
                settings['_program_sha256']='offline-test'
                task=c.new_task('abc','R03_A_T01','offline',{'resume_id':'R03','condition':'A','repeat':1,'rating_scale':scale},True)
                raw={'choices':[{'finish_reason':'stop','message':{'content':json.dumps(self.answer(value))}}]}
                response=SimpleNamespace(choices=[SimpleNamespace(finish_reason='stop',message=SimpleNamespace(content=raw['choices'][0]['message']['content']))],model_dump=lambda **kw:raw)
                args=SimpleNamespace(run_id='offline',stage='pilot',concurrency=1,sequence=1,retry_failed=False)
                with patch.object(storage,'path_for',return_value=base),patch.object(storage,'api_request',return_value=(response,{})),contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(storage.record_task(task,settings,args),expected)
                storage.write_json(base/'batch.json',{'run_id':'offline','stage':'pilot'})
                rows=exports.batch_rows(base);self.assertEqual(rows[0]['rating_scale'],scale)
                self.assertEqual(rows[0]['status'],expected)
                self.assertEqual(rows[0].get('overall_suitability'),value if expected=='ok' else None)

if __name__=='__main__':unittest.main()

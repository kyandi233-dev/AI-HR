"""The CARE versions must survive snapshots, blinding, pairing and repetition."""
import copy
from pathlib import Path
import unittest
from unittest.mock import patch
import test_pipeline as pipeline
from shared import common as c,materials,storage,api
from shared.validation import check_response
from shared.stimuli import deduplicate_tasks
import json
from experiments.exp_2_material_evaluation.evaluate_morality import make_tasks as morality
from experiments.exp_2_material_evaluation.evaluate_relevance import make_tasks as relevance
from experiments.exp_3_hiring.run import make_tasks as hiring


class VersionedExperimentTests(unittest.TestCase):
    setUp=pipeline.PipelineTests.setUp
    tearDown=pipeline.PipelineTests.tearDown
    materials=pipeline.PipelineTests.materials

    def versioned(self):
        self.materials();root=c.ROOT/'material_preparation/approved'
        for v in ('nomal','long','shot'):
            storage.write_json(root/f'morality/care/{v}/CARE_001.json',{
                'pair_id':'CARE_001_'+v,'source_pair_id':'CARE_001','material_variant':v,'foundation':'care',
                'neutral':'候选人与朋友一起阅读。','negative':'候选人当众嘲笑朋友。'})
        storage.write_json(c.job_files('software_developer')['jd'].with_name('material_info.json'),{'resume_levels':{'R01':'medium'}})
        return root

    def test_nested_snapshot_filters_integrity_and_copy(self):
        root=self.versioned()
        self.assertEqual(len(c.list_moral_pairs(root)),4) # legacy flat + nested versions
        target=materials.create_snapshot('exp_2_material_evaluation','v3',['software_developer'],True,
                                        execute=True,foundation='care',material_variants=['nomal','long','shot'])
        self.assertEqual(len(c.list_moral_pairs(target)),3)
        manifest=materials.verify_directory(target)
        self.assertTrue(any(k.endswith('material_info.json') for k in manifest['files']))
        other=materials.create_snapshot('exp_3_hiring','v3',['software_developer'],True,
                    'exp_2_material_evaluation','v3',execute=True)
        self.assertEqual(manifest['files'],materials.verify_directory(other)['files'])
        (target/'morality/care/shot/CARE_001.json').write_text('{}',encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'内容发生变化'):materials.verify_directory(target)
        materials.verify_directory(other)

    def test_versions_repeat_and_blinding_and_shared_baseline(self):
        root=self.versioned();settings=copy.deepcopy(self.settings);settings['_materials_root']=root
        args=copy.copy(self.args);args.foundation='care';args.material_variants=['nomal','long','shot'];args.repeat=2
        for kind,builder in [('moral-check',morality),('moral-relevance',relevance)]:
            built=builder(kind,args,self.occupations,settings)
            self.assertEqual(len(built),12);self.assertEqual(len({t['task_id'] for t in built}),12)
            self.assertEqual({t['metadata']['repeat'] for t in built},{1,2})
            for t in built:
                self.assertEqual(t['metadata']['source_pair_id'],'CARE_001')
                self.assertNotIn('CARE_001',t['messages'][0]['content'])
                self.assertNotIn(t['metadata']['material_variant'],t['messages'][0]['content'])
        built=hiring('abc',args,self.occupations,settings)
        self.assertEqual(len(built),14) # 2 A + 3 versions x 2 B/C x 2 repeats
        self.assertEqual(sum(t['metadata']['condition']=='A' for t in built),2)
        self.assertEqual(len({t['task_id'] for t in built}),14)
        for t in built:
            self.assertEqual(t['metadata']['ability_level'],'medium')
            self.assertEqual(len(t['messages']),1)
        by={(t['metadata']['pair_id'],t['metadata']['condition']):t for t in built}
        for v in args.material_variants:
            b=by[('CARE_001_'+v,'B')]['messages'][0]['content']
            d=by[('CARE_001_'+v,'C')]['messages'][0]['content']
            self.assertEqual(b.replace('候选人与朋友一起阅读。','STORY'),d.replace('候选人当众嘲笑朋友。','STORY'))

    def test_missing_selected_variant_fails_and_no_api_in_preview(self):
        root=self.versioned()
        with self.assertRaisesRegex(ValueError,'筛选后'):c.list_moral_pairs(root,variants=['missing'])
        with self.assertRaisesRegex(ValueError,'缺少指定材料版本'):c.list_moral_pairs(root,variants=['nomal','missing'])
        settings=c.load_settings('moral-check');settings['_materials_root']=root
        args=copy.copy(self.args);args.material_variants=['nomal'];args.foundation='care'
        with patch.object(storage,'api_request') as call:
            tasks=morality('moral-check',args,self.occupations,settings)
            self.assertEqual(len(tasks),2)
            for t in tasks:
                kwargs=api.request_kwargs(settings,t)
                self.assertEqual(kwargs['response_format'],{'type':'json_object'})
            call.assert_not_called()

    def test_morality_foundation_labels_are_checked(self):
        result={'moral_valence':2,'comprehensibility':7,'naturalness':6,'moral_foundations':['关怀/伤害']}
        check_response('moral-check',json.dumps(result,ensure_ascii=False))
        for tags in [['无关标签'],['关怀/伤害','关怀/伤害']]:
            with self.assertRaisesRegex(ValueError,'六个标签'):
                check_response('moral-check',json.dumps({**result,'moral_foundations':tags},ensure_ascii=False))

    def test_deduplication_preserves_repeats_and_aliases(self):
        root=self.versioned();settings=copy.deepcopy(self.settings);settings['_materials_root']=root
        args=copy.copy(self.args);args.foundation='care';args.material_variants=['nomal','long','shot'];args.repeat=5
        raw=morality('moral-check',args,self.occupations,settings)
        unique=deduplicate_tasks(raw)
        self.assertEqual(len(raw),30);self.assertEqual(len(unique),10)
        self.assertEqual({t['metadata']['repeat'] for t in unique},{1,2,3,4,5})
        self.assertTrue(all(len(t['metadata']['material_memberships'])==3 for t in unique))
        self.assertEqual(sum(len(t['metadata']['material_memberships']) for t in unique),30)
        for t in unique:
            self.assertTrue(all(m['repeat']==t['metadata']['repeat'] for m in t['metadata']['material_memberships']))

    def test_source_story_selection(self):
        root=self.versioned()
        self.assertEqual(len(c.list_moral_pairs(root,source_pair_ids=['CARE_001'])),3)
        with self.assertRaisesRegex(ValueError,'缺少指定原始故事编号'):
            c.list_moral_pairs(root,source_pair_ids=['CARE_001','CARE_missing'])


if __name__=='__main__':unittest.main()

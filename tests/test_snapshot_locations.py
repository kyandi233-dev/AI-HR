import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from shared import common as c
from shared.materials import snapshot_path,verified_snapshot


class SnapshotLocationTests(unittest.TestCase):
    def test_renaming_keeps_frozen_identity_and_content_verification(self):
        with tempfile.TemporaryDirectory() as temp,patch.object(c,'ROOT',Path(temp)):
            root=c.ROOT/'experiments/exp_2_material_evaluation'
            folder=root/'materials/care_pilot001_20261202';(folder/'morality').mkdir(parents=True)
            material=folder/'morality/a.json';material.write_bytes(b'fixed original content')
            files={'morality/a.json':c.sha256(material.read_bytes())}
            (folder/'manifest.json').write_text(json.dumps({'version':'old_version','experiment':root.name,'files':files}))
            (root/'materials/locations.json').write_text(json.dumps({'old_version':'materials/care_pilot001_20261202'}))
            location,identity=verified_snapshot('moral-check','old_version')
            self.assertEqual(location,folder.resolve())
            self.assertEqual(identity,{'version':'old_version','experiment':root.name,'sha256':c.sha256(c.canonical(files))})
            self.assertEqual(snapshot_path(root.name,'new_pilot'),root.resolve()/'materials/new_pilot')
            material.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError,'内容发生变化'):verified_snapshot('moral-check','old_version')

    def test_archived_snapshot_is_resolvable_but_cannot_escape_experiment(self):
        with tempfile.TemporaryDirectory() as temp,patch.object(c,'ROOT',Path(temp)):
            root=c.ROOT/'experiments/exp_2_material_evaluation';(root/'materials').mkdir(parents=True)
            index=root/'materials/locations.json'
            index.write_text(json.dumps({'old':'archive/unused_care_plan/materials'}))
            self.assertEqual(snapshot_path(root.name,'old'),root.resolve()/'archive/unused_care_plan/materials')
            index.write_text(json.dumps({'old':'../../outside'}))
            with self.assertRaisesRegex(ValueError,'超出'):snapshot_path(root.name,'old')

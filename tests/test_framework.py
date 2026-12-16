"""Negative controls use temporary copies, never the delivered cases."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from c2a import __main__ as cli


class IntegrityTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.path = Path(scratch.name)/'arcade'
        shutil.copytree(cli.DEFAULT/'arcade',self.path)
        self.job = json.loads((cli.CASES/'arcade.json').read_text())

    def test_changed_native_file(self):
        with (self.path/'arcade.dxf').open('ab') as fp:
            fp.write(b'bad')
        with self.assertRaisesRegex(ValueError,'deliverable'):
            cli.verify(self.job,self.path)

    def test_missing_preview(self):
        (self.path/'arcade.svg').unlink()
        with self.assertRaisesRegex(ValueError,'deliverable'):
            cli.verify(self.job,self.path)

    def test_wrong_input(self):
        with self.assertRaisesRegex(ValueError,'specification'):
            cli.verify(dict(self.job,axes=5),self.path)

    def test_protect_existing_case(self):
        with self.assertRaises(FileExistsError):
            cli.build(self.job,self.path)
        cli.check_files(self.job,self.path)

    def test_failed_verification_never_publishes(self):
        target = self.path.parent/'candidate'
        with patch.object(cli,'invoke',side_effect=[None,ValueError('bad dimensions')]):
            with self.assertRaisesRegex(ValueError,'dimensions'):
                cli.build(self.job,target)
        self.assertFalse(target.exists())

    def test_native_measurement_rejects_wrong_span(self):
        # Simulate a fresh delivery whose checksums match, but whose geometry is wrong.
        mismatch = dict(self.job,span=self.job['span']+50)
        run = subprocess.run
        with patch.object(cli.subprocess,'run',side_effect=lambda *a,**kw: run(*a,**kw,capture_output=True)):
            self.reject_dimensions(mismatch)

    def reject_dimensions(self,mismatch):
        with self.assertRaises(subprocess.CalledProcessError) as caught:
            cli.invoke(mismatch,'verify',self.path)
        self.assertIn('dimension mismatch',caught.exception.stderr)

    def test_dependency_order(self):
        jobs = {'slides':{'depends':['camera']},'camera':{}}
        self.assertEqual(cli.ordered(jobs),['camera','slides'])
        with self.assertRaisesRegex(ValueError,'Unknown'):
            cli.ordered({'slides':jobs['slides']})
        jobs['camera'] = {'depends':['slides']}
        with self.assertRaises(ValueError):
            cli.ordered(jobs)

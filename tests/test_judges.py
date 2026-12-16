"""Adversarial examples and review freshness against an independent reference."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
from PIL import Image

from c2a import __main__ as cli
from c2a.judges import core,visual


class AcceptanceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.specs = json.loads(core.BASELINE.read_text())['cases']

    def copy(self,name):
        path = self.root/name
        shutil.copytree(cli.DEFAULT/name,path)
        return path

    def test_numbers_preserve_order_types_and_length(self):
        self.assertTrue(core.same([3,1.5],[3.0,1.5]))
        for invalid in ([3,True],[1.5,3],[3],['3',1.5]):
            self.assertFalse(core.same([3,1.5],invalid))
        self.assertFalse(core.same(1,True))

    def test_wrong_spec_passes_local_check_but_fails_baseline(self):
        job = json.loads((cli.CASES/'arcade.json').read_text())
        job['span'] += 50
        folder = self.root/'arcade'
        with self.assertRaisesRegex(ValueError,'span_mm'):
            cli.build(job,folder,judge=True)
        self.assertFalse(folder.exists())
        cli.build(job,folder)
        self.assertEqual(cli.verify(job,folder)['dimensions_mm'][0],7310)
        result = core.evaluate('arcade',folder,self.specs['arcade'],automatic=True)
        self.assertFalse(result['passed'])
        self.assertEqual(result['layers']['requirements']['status'],'fail')

    def test_blank_preview_even_with_fresh_receipt(self):
        path = self.copy('showcase')
        Image.new('RGB',(960,540),'white').save(path/'page-2.png')
        receipt = path/'receipt.json'
        receipt.write_text(json.dumps(dict(adapter='slides',sha256=cli.inventory(path))))
        cli.verify(json.loads((path/'spec.json').read_text()),path)
        result = core.evaluate('showcase',path,self.specs['showcase'],automatic=True)
        self.assertFalse(result['passed'])
        self.assertIn('page-2.png',result['layers']['visual']['issues'])

    def test_display_scale_error_is_not_a_geometry_error(self):
        path = self.copy('arcade')
        dxf = path/'arcade.dxf'
        original = dxf.read_bytes()
        wrong = original.replace(b'\n7260\n  7\nOpenSans',b'\n726000\n  7\nOpenSans')
        self.assertNotEqual(original,wrong)
        dxf.write_bytes(wrong)
        result = core.evaluate('arcade',path,self.specs['arcade'],automatic=True)
        self.assertEqual(result['layers']['geometry']['status'],'pass')
        check = result['layers']['requirements']['checks']['displayed_mm']
        self.assertEqual(check['observed'][0],'726000')
        self.assertFalse(check['passed'])

    def test_repeated_slides(self):
        path = self.copy('showcase')
        shutil.copyfile(path/'page-1.png',path/'page-3.png')
        self.assertIn('Duplicate pages',visual.screen('showcase',path)['issues'])

    def test_no_reuse_after_requirement_or_content_change(self):
        path = self.copy('showcase')
        spec = self.specs['showcase']
        self.assertEqual(visual.visual('showcase',path,spec)['status'],'pass')
        changed = dict(spec,visual='New framing')
        self.assertEqual(visual.visual('showcase',path,changed)['status'],'pending')
        with (path/'showcase.pdf').open('ab') as fp:
            fp.write(b'\n')
        self.assertEqual(visual.visual('showcase',path,spec)['status'],'pending')

    def test_pending_is_not_approval(self):
        with patch.object(visual,'REVIEW',self.root/'absent.json'):
            self.assertEqual(core.run(['showcase']),2)
            self.assertEqual(core.run(['showcase','--automatic']),0)

    def test_explicit_rejection_cannot_be_bypassed(self):
        data = json.loads(visual.REVIEW.read_text())
        data['showcase']['verdict'] = 'reject'
        file = self.root/'rejected.json'
        file.write_text(json.dumps(data))
        with patch.object(visual,'REVIEW',file):
            self.assertEqual(core.run(['showcase','--automatic']),1)

    def test_unreadable_native_file_blocks_later_checks(self):
        path = self.copy('showcase')
        (path/'showcase.pptx').write_bytes(b'broken')
        result = core.evaluate('showcase',path,self.specs['showcase'])
        self.assertFalse(result['passed'])
        self.assertEqual(result['layers']['format']['status'],'error')
        self.assertEqual(result['layers']['geometry']['status'],'blocked')

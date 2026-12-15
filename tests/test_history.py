import io
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from PIL import Image

from src.history import HistoryStore


class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/'history'/'records.sqlite3'
        self.store=HistoryStore(self.path)
        self.images={'input':Image.new('RGB',(13,17),'white'),
                     'overlay':Image.new('RGB',(13,17),'green'),
                     'labels':Image.new('L',(13,17),4)}
        self.record={'threshold':.7,'alpha':.45,'display_classes':[4,7]}

    def test_persists_exact_images_parameters_and_export_after_reopening(self):
        identifier=self.store.save(self.images,self.record,'01_street_bag')
        reopened=HistoryStore(self.path)
        records=reopened.list_records()
        self.assertEqual(records[0]['id'],identifier)
        self.assertEqual(records[0]['metadata']['threshold'],.7)
        self.assertNotIn('history',self.record)
        with zipfile.ZipFile(io.BytesIO(reopened.get(identifier))) as z:
            metadata=json.loads(z.read('metadata.json'))
            self.assertEqual(metadata['history']['id'],identifier)
            self.assertEqual(metadata['display_classes'],[4,7])
            self.assertEqual(Image.open(io.BytesIO(z.read('overlay.png'))).size,(13,17))
            self.assertEqual(Image.open(io.BytesIO(z.read('labels.png'))).getpixel((0,0)),4)
            self.assertIsNone(z.testzip())

    def test_newest_first_and_deleting_one_preserves_others(self):
        first=self.store.save(self.images,self.record,'upload')
        second=self.store.save(self.images,self.record,'02_dress')
        self.assertEqual([r['id'] for r in self.store.list_records()],[second,first])
        self.assertTrue(self.store.delete(second))
        self.assertEqual([r['id'] for r in self.store.list_records()],[first])
        self.assertIsNone(self.store.get(second))
        self.assertIsNotNone(self.store.get(first))
        self.assertFalse(self.store.delete("' OR 1=1 --"))
        self.assertEqual(len(self.store.list_records()),1)

    def test_empty_history(self):
        self.assertEqual(self.store.list_records(),[])
        self.assertIsNone(self.store.get('missing'))
        self.assertFalse(self.store.delete('missing'))


if __name__=='__main__':unittest.main()

import io,unittest,zipfile
import numpy as np
from PIL import Image
from src.core import Prediction,render,quality,read_image,detections,export_zip

class CoreTests(unittest.TestCase):
    def setUp(self):
        self.im=Image.new('RGB',(80,120),(200,190,180))
        mask=np.zeros((120,80),np.uint8);mask[20:80,20:60]=4;mask[:20]=11
        self.pred=Prediction(np.array([[10,10,70,110],[1,1,3,3]],float),np.array([.8,.3]),np.array([1,1]),mask,['background','person'],{})
    def test_clothes_excludes_face_and_keeps_dimensions(self):
        im=np.array(render(self.im,self.pred)['clothing_mask'])
        self.assertTrue((im[:20]==248).all());self.assertEqual(im.shape,(120,80,3))
        self.assertFalse((im[40,40]==248).all())
    def test_alpha_zero_preserves_pixels_outside_boxes(self):
        original=self.pred.parsing.copy()
        a=np.array(render(self.im,self.pred,alpha=0)['overlay'])
        self.assertTrue((a[50,40]==[200,190,180]).all())
        np.testing.assert_array_equal(original,self.pred.parsing)
    def test_threshold_and_empty_detection(self):
        self.assertEqual(len(detections(self.pred,.5)),1)
        self.assertEqual(len(detections(self.pred,.9)),0)
    def test_quality_no_accumulation(self):
        np.testing.assert_array_equal(np.array(quality(self.im,1,0)),np.array(self.im))
        self.assertLess(np.array(quality(self.im,.4,0)).mean(),np.array(self.im).mean())
    def test_invalid_input_and_misaligned_mask(self):
        with self.assertRaises(ValueError):read_image(b'not image')
        with self.assertRaises(ValueError):render(Image.new('RGB',(30,30)),self.pred)
    def test_zip_has_raw_labels_and_metadata(self):
        z=zipfile.ZipFile(io.BytesIO(export_zip(render(self.im,self.pred),{'threshold':.5})))
        self.assertIn('labels.png',z.namelist());self.assertIn('metadata.json',z.namelist())
        self.assertEqual(Image.open(z.open('labels.png')).getpixel((40,40)),4)

if __name__=='__main__':unittest.main()

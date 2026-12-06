import unittest,tempfile
from pathlib import Path
from review_html import page
from demo_review import demo
class ReviewTests(unittest.TestCase):
    def test_untrusted_values_are_literal(self):
        out=page('<script>x</script>','text',{},[('Rows',[{'value':'<img src=x onerror=alert(1)>'}])])
        self.assertNotIn('<script>',out);self.assertNotIn('<img',out);self.assertIn('&lt;img',out)
    def test_real_demo_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            target=Path(directory)/'result';demo(target);before=(target/'review.html').read_bytes()
            with self.assertRaises(FileExistsError):demo(target)
            self.assertEqual(before,(target/'review.html').read_bytes())

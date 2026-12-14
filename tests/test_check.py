from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import unittest
import check


class Checks(unittest.TestCase):
    def test_urls(self):
        self.assertEqual(check.origin("http://127.0.0.1:1234/cart?test"), "http://127.0.0.1:1234")
        for u in ["https://example.org", "http://127.0.0.1:8000@external.test",
                  "http://127.0.0.1:90000/", "file:///app", "http://localhost:45/"]:
            with self.assertRaises(ValueError):
                check.origin(u)

    def test_invalid_plans(self):
        for steps in [[], [["click","#book"]], [["expect","#x"]], [["visible",""]],
                      [["select","#qty",1],["visible","main"]]]:
            with self.assertRaises(ValueError):
                check.validate(dict(title="x",flows=[dict(name="main",steps=steps)]))

    def test_escape(self):
        row = dict(device="Phone", width=390,height=844,passed=False,flow="<script>",
                   issues=["<img>"],steps=["<div>"],image="")
        html = check.report("<h1>", [row], 'today')
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;img&gt;",html)
        self.assertIn("0 of 1",html)

    def test_existing_output_untouched(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'report.html'
            p.write_text("kept")
            plan=dict(title='x',flows=[dict(name='x',steps=[['visible','main']])])
            with self.assertRaises(FileExistsError):
                check.run("http://127.0.0.1:9090/",plan,Path(d))
            self.assertEqual(p.read_text(),"kept")

    @unittest.skipUnless(os.getenv("CHECK_BROWSER"),"Set CHECK_BROWSER=1 for Chromium")
    def test_real_examples(self):
        with tempfile.TemporaryDirectory() as d:
            for mode,code,score in [('broken',1,2),('fixed',0,6)]:
                out=Path(d)/mode
                res=subprocess.run([sys.executable,"check.py","--demo",mode,"--out",str(out)],timeout=120)
                self.assertEqual(res.returncode,code)
                rows=json.loads((out/'results.json').read_text(encoding='utf8'))['results']
                self.assertEqual(sum(r['passed'] for r in rows),score)
                self.assertEqual(len(rows),6)
                self.assertTrue(all((out/r['screenshot']).stat().st_size>100 for r in rows))
                if mode=='broken':
                    self.assertIn("Horizontal overflow",rows[1]['issues'][0])
                    self.assertIn("Expected",rows[4]['issues'][0])
                    self.assertTrue(rows[2]['passed'])

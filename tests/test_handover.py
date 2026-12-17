import hashlib,json,tempfile,unittest
from pathlib import Path
from handoverproof.core import build_handover,verify_repo,HandoverError,EXPECTED
def make_repo(root,name="SyntheticRepo"):
 p=Path(root)/name; p.mkdir()
 (p/"README.md").write_text("# synthetic\n")
 (p/"TESTS.txt").write_text("Result: PASS — 2/2 tests\n")
 files=["README.md","TESTS.txt"]
 (p/"MANIFEST.sha256").write_text("".join(hashlib.sha256((p/x).read_bytes()).hexdigest()+"  "+x+"\n" for x in files))
 return p
class HandoverTests(unittest.TestCase):
 def test_build_requires_all_four(self):
  with tempfile.TemporaryDirectory() as t:
   for n in EXPECTED: make_repo(t,n)
   x=build_handover(t); self.assertTrue(x["evidence_complete"]); self.assertEqual(len(x["upstream"]),4)
 def test_missing_upstream_blocks(self):
  with tempfile.TemporaryDirectory() as t:
   for n in EXPECTED[:-1]: make_repo(t,n)
   with self.assertRaises(HandoverError): build_handover(t)
 def test_altered_file_blocks(self):
  with tempfile.TemporaryDirectory() as t:
   p=make_repo(t,EXPECTED[0]); (p/"README.md").write_text("tampered")
   with self.assertRaises(HandoverError): verify_repo(p)
 def test_missing_manifest_blocks(self):
  with tempfile.TemporaryDirectory() as t:
   p=make_repo(t); (p/"MANIFEST.sha256").unlink()
   with self.assertRaises(HandoverError): verify_repo(p)
 def test_missing_test_evidence_blocks(self):
  with tempfile.TemporaryDirectory() as t:
   p=make_repo(t); (p/"TESTS.txt").unlink()
   with self.assertRaises(HandoverError): verify_repo(p)
 def test_failed_test_evidence_blocks(self):
  with tempfile.TemporaryDirectory() as t:
   p=make_repo(t); (p/"TESTS.txt").write_text("Result: FAIL — 1/2 tests\n")
   with self.assertRaises(HandoverError): verify_repo(p)
 def test_manifest_mismatch_blocks(self):
  with tempfile.TemporaryDirectory() as t:
   p=make_repo(t); (p/"MANIFEST.sha256").write_text("0"*64+"  README.md\n")
   with self.assertRaises(HandoverError): verify_repo(p)
 def test_david_acceptance_never_inferred(self):
  with tempfile.TemporaryDirectory() as t:
   for n in EXPECTED: make_repo(t,n)
   x=build_handover(t); self.assertEqual(x["human_acceptance"],"NOT_PROVIDED"); self.assertFalse(x["david_acceptance"]); self.assertFalse(x["acceptance_claimed"])
 def test_synthetic_labels_are_not_real_signatures(self):
  with tempfile.TemporaryDirectory() as t:
   for n in EXPECTED: make_repo(t,n)
   self.assertFalse(build_handover(t)["real_keys_or_signatures_used"])
 def test_test_counts_reported(self):
  with tempfile.TemporaryDirectory() as t:
   for n in EXPECTED: make_repo(t,n)
   self.assertEqual([x["tests"] for x in build_handover(t)["upstream"]],[2]*4)
if __name__=="__main__": unittest.main()

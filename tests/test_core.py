import io, json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "app"))
import core

class T(unittest.TestCase):
    def test_retrieval_bangla_and_code(self):
        items = core.parse_jsonl((Path(__file__).parent.parent/"app"/"seed_training.jsonl").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(items), 40)
        hits = core.retrieve("Python দিয়ে ফাইল পড়বো কিভাবে", items)
        self.assertTrue(hits and "Python" in hits[0]["question"]+hits[0]["answer"])
        hits2 = core.retrieve("SQL JOIN two tables", items)
        self.assertTrue(any("JOIN" in h["answer"] for h in hits2))
    def test_jsonl_roundtrip_and_bad_lines(self):
        items=[{"question":"ক?","answer":"উত্তর ```python\nprint(1)\n```"}]
        self.assertEqual(core.parse_jsonl(core.to_jsonl(items)+"not json\n"), items)
    def test_code_blocks(self):
        b=core.parse_code_blocks("hi\n```python\nprint(1)\n```\n```c++\nint main(){}\n```")
        self.assertEqual([(x["language"],x["extension"]) for x in b],[("python","py"),("c++","cpp")])
    def test_prompt_build(self):
        m=core.build_messages([{"role":"user","content":"hi"}],"প্রশ্ন",[{"question":"q","answer":"a"}])
        self.assertIn("WTF", m[0]["content"]); self.assertIn("Bangla", m[0]["content"])
        self.assertEqual(m[-1]["content"],"প্রশ্ন"); self.assertTrue(any("Example Q" in x["content"] for x in m))
    def test_store_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            s=core.Store(d); s.save_settings({**core.DEFAULT_SETTINGS,"temperature":0.7})
            s.save_chats([{"id":"1","title":"t","messages":[]}]); s.save_memory([{"question":"q","answer":"a"}])
            s2=core.Store(d)
            self.assertEqual(s2.load_settings()["temperature"],0.7)
            self.assertEqual(s2.load_chats()[0]["title"],"t")
            self.assertEqual(s2.load_memory()[0]["question"],"q")
    def test_mock_streaming(self):
        lines=b'{"message":{"content":"\xe0\xa6\xb9\xe0\xa7\x8d\xe0\xa6\xaf\xe0\xa6\xbe\xe0\xa6\xb2\xe0\xa7\x8b "},"done":false}\n{"message":{"content":"world"},"done":true}\n'
        seen={}
        def opener(req, timeout=0):
            seen["payload"]=json.loads(req.data.decode()); return io.BytesIO(lines)
        out="".join(core.stream_chat([{"role":"user","content":"hi"}], core.DEFAULT_SETTINGS, opener=opener))
        self.assertEqual(out,"হ্যালো world"); self.assertEqual(seen["payload"]["model"],"wtf")
        self.assertEqual(seen["payload"]["options"]["num_ctx"],4096)
    def test_status_offline(self):
        s=core.ollama_status("http://127.0.0.1:9", timeout=1)
        self.assertFalse(s["running"])
if __name__=="__main__": unittest.main()

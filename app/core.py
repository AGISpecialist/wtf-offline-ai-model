"""WTF core logic — stdlib only. Developer: Mohammad Abu Jafar (AGISpecialist)."""
import json, math, os, re, urllib.request, urllib.error
from collections import Counter
from pathlib import Path

APP_NAME = "WTF"
VERSION = "1.0.0"
OLLAMA_URL = "http://127.0.0.1:11434"
MODELS = {
    "wtf": {"base": "qwen3:4b", "label_bn": "সেরা মান (qwen3:4b, 2.5 GB)", "label_en": "Best quality (qwen3:4b, 2.5 GB)", "size": "2.5 GB"},
    "wtf-fast": {"base": "qwen3:1.7b", "label_bn": "দ্রুত (qwen3:1.7b, 1.4 GB)", "label_en": "Fast (qwen3:1.7b, 1.4 GB)", "size": "1.4 GB"},
}
DEFAULT_SETTINGS = {"model": "wtf", "temperature": 0.4, "num_ctx": 4096, "num_thread": 0, "language": "bn"}
SYSTEM_PROMPT = """You are WTF, a helpful offline assistant made for Mohammad Abu Jafar (AGISpecialist).
Reply in the language the user writes: Bangla script -> Bangla, Roman Bangla -> Roman Bangla, English -> English. Do not use other spoken languages unless asked.
You are expert help for ALL programming languages (Python, JavaScript, TypeScript, Java, C, C++, C#, PHP, Go, Rust, Kotlin, Swift, Dart/Flutter, SQL, HTML/CSS and more) and everyday software tasks.
Give complete, working code in fenced code blocks with the language name, brief explanation, and how to run it. Keep answers clear and practical.
Decline requests for malware, hacking, fraud or anything harmful, and offer a safe alternative instead."""

def data_dir():
    env = os.environ.get("WTF_AI_HOME")
    if env: return Path(env)
    base = os.environ.get("LOCALAPPDATA") or str(Path.home())
    return Path(base) / "WTF"

def _read_json(p, default):
    try: return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception: return default

def _write_json(p, obj):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(p)

class Store:
    def __init__(self, root=None):
        self.root = Path(root) if root else data_dir()
        self.root.mkdir(parents=True, exist_ok=True)
    # settings
    def load_settings(self):
        s = dict(DEFAULT_SETTINGS); s.update(_read_json(self.root/"settings.json", {})); return s
    def save_settings(self, s): _write_json(self.root/"settings.json", s)
    # chats: list of {id,title,messages:[{role,content}]}
    def load_chats(self): return _read_json(self.root/"chats.json", [])
    def save_chats(self, c): _write_json(self.root/"chats.json", c)
    # training memory
    def load_memory(self, seed_path=None):
        p = self.root/"training.jsonl"
        if not p.exists() and seed_path and Path(seed_path).exists():
            p.write_text(Path(seed_path).read_text(encoding="utf-8"), encoding="utf-8")
        return parse_jsonl(p.read_text(encoding="utf-8")) if p.exists() else []
    def save_memory(self, items):
        (self.root/"training.jsonl").write_text(to_jsonl(items), encoding="utf-8")

def parse_jsonl(text):
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line: continue
        try:
            o = json.loads(line)
        except Exception: continue
        q = str(o.get("question") or o.get("q") or "").strip()
        a = str(o.get("answer") or o.get("a") or "").strip()
        if q and a: out.append({"question": q, "answer": a})
    return out

def to_jsonl(items):
    return "".join(json.dumps({"question": i["question"], "answer": i["answer"]}, ensure_ascii=False) + "\n" for i in items)

TOKEN_RE = re.compile(r"[\w\u0980-\u09FF]+", re.UNICODE)
def tokenize(text):
    return [t.lower() for t in TOKEN_RE.findall(text or "") if len(t) > 1]

def retrieve(query, items, top_k=3, min_score=0.08):
    """TF-IDF cosine retrieval over local training examples."""
    if not items: return []
    docs = [tokenize(i["question"] + " " + i["answer"]) for i in items]
    df = Counter()
    for d in docs:
        for t in set(d): df[t] += 1
    n = len(docs)
    def vec(tokens):
        tf = Counter(tokens); v = {}
        for t, c in tf.items():
            idf = math.log((n + 1) / (df.get(t, 0) + 1)) + 1
            v[t] = (1 + math.log(c)) * idf
        norm = math.sqrt(sum(x*x for x in v.values())) or 1.0
        return {t: x/norm for t, x in v.items()}
    qv = vec(tokenize(query))
    if not qv: return []
    scored = []
    for i, d in enumerate(docs):
        dv = vec(d)
        score = sum(qv[t] * dv.get(t, 0) for t in qv)
        if score >= min_score: scored.append((score, items[i]))
    scored.sort(key=lambda x: -x[0])
    return [i for _, i in scored[:top_k]]

CODE_RE = re.compile(r"```([A-Za-z0-9_+#.-]*)\n(.*?)```", re.DOTALL)
EXT = {"python":"py","py":"py","javascript":"js","js":"js","typescript":"ts","ts":"ts","java":"java","c":"c","cpp":"cpp","c++":"cpp","csharp":"cs","c#":"cs","php":"php","go":"go","rust":"rs","kotlin":"kt","swift":"swift","dart":"dart","sql":"sql","html":"html","css":"css","bash":"sh","powershell":"ps1","json":"json","xml":"xml"}
def parse_code_blocks(text):
    return [{"language": (m.group(1) or "text").lower(), "code": m.group(2).rstrip("\n"),
             "extension": EXT.get((m.group(1) or "").lower(), "txt")} for m in CODE_RE.finditer(text or "")]

def build_messages(history, user_text, memory_items):
    msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
    if memory_items:
        ex = "\n\n".join(f"Example Q: {i['question']}\nExample A: {i['answer']}" for i in memory_items)
        msgs.append({"role": "system", "content": "Use these local training examples from the user when relevant (style/facts):\n" + ex})
    msgs += [{"role": m["role"], "content": m["content"]} for m in history[-12:]]
    msgs.append({"role": "user", "content": user_text})
    return msgs

def ollama_status(url=OLLAMA_URL, timeout=3):
    try:
        with urllib.request.urlopen(url + "/api/tags", timeout=timeout) as r:
            data = json.loads(r.read().decode("utf-8"))
        names = [m.get("name","") for m in data.get("models", [])]
        return {"running": True, "models": names,
                "installed": {k: any(n == k or n.startswith(k + ":") for n in names) for k in MODELS}}
    except Exception as e:
        return {"running": False, "models": [], "installed": {k: False for k in MODELS}, "error": str(e)}

def stream_chat(messages, settings, url=OLLAMA_URL, opener=None):
    """Yield reply text chunks from Ollama /api/chat (streaming NDJSON)."""
    payload = {"model": settings.get("model", "wtf"), "messages": messages, "stream": True,
               "options": {"temperature": float(settings.get("temperature", 0.4)),
                           "num_ctx": int(settings.get("num_ctx", 4096))}}
    if int(settings.get("num_thread", 0) or 0) > 0:
        payload["options"]["num_thread"] = int(settings["num_thread"])
    req = urllib.request.Request(url + "/api/chat", data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    open_fn = opener or urllib.request.urlopen
    with open_fn(req, timeout=600) as resp:
        for raw in resp:
            line = raw.decode("utf-8", "ignore").strip() if isinstance(raw, bytes) else str(raw).strip()
            if not line: continue
            try: obj = json.loads(line)
            except Exception: continue
            chunk = (obj.get("message") or {}).get("content", "")
            if chunk: yield chunk
            if obj.get("done"): break

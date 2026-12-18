"""WTF — Windows offline Bangla/English coding assistant.
Developer: Mohammad Abu Jafar (AGISpecialist). Stdlib only (tkinter)."""
import json, os, subprocess, sys, threading, time, tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
sys.path.insert(0, str(Path(__file__).parent))
import core

I18N = {
 "bn": {"title":"WTF — অফলাইন বাংলা/English কোডিং সহকারী","new":"＋ নতুন চ্যাট","send":"পাঠান","chat":"চ্যাট","train":"শেখানো (Training Memory)","settings":"সেটিংস","copy":"কোড কপি","save":"কোড সেভ","run":"কোড চালান","export":"চ্যাট Export","delete":"চ্যাট মুছুন","add":"যোগ করুন","edit":"সম্পাদনা","del":"মুছুন","import":"Import JSONL","exportj":"Export JSONL","q":"প্রশ্ন","a":"উত্তর","model":"মডেল","temp":"Temperature (0–1)","ctx":"Context length","threads":"CPU threads (0 = auto)","save_set":"সেটিংস সেভ","used":"শেখানো উদাহরণ ব্যবহার হয়েছে","thinking":"ভাবছে… (CPU-তে ধীর হতে পারে)","ready":"প্রস্তুত","credit":"Developer: Mohammad Abu Jafar (AGISpecialist) • সম্পূর্ণ অফলাইন (একবার মডেল ডাউনলোডের পর)"},
 "en": {"title":"WTF — Offline Bangla/English Coding Assistant","new":"+ New chat","send":"Send","chat":"Chat","train":"Training Memory","settings":"Settings","copy":"Copy code","save":"Save code","run":"Run code","export":"Export chat","delete":"Delete chat","add":"Add","edit":"Edit","del":"Delete","import":"Import JSONL","exportj":"Export JSONL","q":"Question","a":"Answer","model":"Model","temp":"Temperature (0–1)","ctx":"Context length","threads":"CPU threads (0 = auto)","save_set":"Save settings","used":"training examples used","thinking":"Thinking… (CPU can be slow)","ready":"Ready","credit":"Developer: Mohammad Abu Jafar (AGISpecialist) • Fully offline after one-time model download"},
}

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.store = core.Store()
        self.settings = self.store.load_settings()
        self.lang = self.settings.get("language","bn")
        self.chats = self.store.load_chats()
        self.memory = self.store.load_memory(Path(__file__).parent/"seed_training.jsonl")
        self.current = self.chats[0]["id"] if self.chats else None
        if not self.chats: self.new_chat(save=False)
        self.geometry("1100x720"); self.minsize(860,560)
        self._build(); self.refresh_all(); self.check_status()

    @property
    def t(self): return I18N[self.lang]
    def chat(self): return next((c for c in self.chats if c["id"]==self.current), self.chats[0])

    def _build(self):
        self.title(self.t["title"])
        top = ttk.Frame(self); top.pack(fill="x", padx=8, pady=6)
        ttk.Label(top, text="WTF", font=("Segoe UI",16,"bold")).pack(side="left")
        self.status = ttk.Label(top, text="…"); self.status.pack(side="left", padx=12)
        ttk.Button(top, text="EN / বাংলা", command=self.toggle_lang).pack(side="right")
        ttk.Label(self, text=self.t["credit"]).pack(fill="x", padx=8)
        self.nb = ttk.Notebook(self); self.nb.pack(fill="both", expand=True, padx=8, pady=6)
        # Chat tab
        tab = ttk.Frame(self.nb); self.nb.add(tab, text=self.t["chat"])
        left = ttk.Frame(tab); left.pack(side="left", fill="y", padx=4, pady=4)
        ttk.Button(left, text=self.t["new"], command=lambda:self.new_chat()).pack(fill="x")
        self.chat_list = tk.Listbox(left, width=28); self.chat_list.pack(fill="both", expand=True, pady=4)
        self.chat_list.bind("<<ListboxSelect>>", self.select_chat)
        ttk.Button(left, text=self.t["export"], command=self.export_chat).pack(fill="x")
        ttk.Button(left, text=self.t["delete"], command=self.delete_chat).pack(fill="x", pady=2)
        right = ttk.Frame(tab); right.pack(side="left", fill="both", expand=True)
        self.view = tk.Text(right, wrap="word", font=("Segoe UI",11), state="disabled")
        self.view.pack(fill="both", expand=True)
        bar = ttk.Frame(right); bar.pack(fill="x", pady=4)
        for key, cmd in [("copy",self.copy_code),("save",self.save_code),("run",self.run_code)]:
            ttk.Button(bar, text=self.t[key], command=cmd).pack(side="left", padx=2)
        self.used_label = ttk.Label(bar, text=""); self.used_label.pack(side="left", padx=8)
        inp = ttk.Frame(right); inp.pack(fill="x")
        self.entry = tk.Text(inp, height=3, font=("Segoe UI",11)); self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Control-Return>", lambda e: self.send())
        ttk.Button(inp, text=self.t["send"]+" (Ctrl+Enter)", command=self.send).pack(side="right", padx=4)
        # Training tab
        tr = ttk.Frame(self.nb); self.nb.add(tr, text=self.t["train"])
        self.mem_list = tk.Listbox(tr); self.mem_list.pack(fill="both", expand=True, padx=6, pady=6)
        self.mem_list.bind("<<ListboxSelect>>", self.mem_select)
        ttk.Label(tr, text=self.t["q"]).pack(anchor="w", padx=6)
        self.q_entry = tk.Text(tr, height=2); self.q_entry.pack(fill="x", padx=6)
        ttk.Label(tr, text=self.t["a"]).pack(anchor="w", padx=6)
        self.a_entry = tk.Text(tr, height=5); self.a_entry.pack(fill="x", padx=6)
        b = ttk.Frame(tr); b.pack(fill="x", padx=6, pady=6)
        for key, cmd in [("add",self.mem_add),("edit",self.mem_edit),("del",self.mem_delete),("import",self.mem_import),("exportj",self.mem_export)]:
            ttk.Button(b, text=self.t[key], command=cmd).pack(side="left", padx=2)
        # Settings tab
        st = ttk.Frame(self.nb); self.nb.add(st, text=self.t["settings"])
        ttk.Label(st, text=self.t["model"]).grid(row=0,column=0,sticky="w",padx=8,pady=6)
        self.model_var = tk.StringVar(value=self.settings["model"])
        ttk.Combobox(st, textvariable=self.model_var, values=list(core.MODELS), state="readonly", width=30).grid(row=0,column=1)
        ttk.Label(st, text="wtf = qwen3:4b (2.5 GB) • wtf-fast = qwen3:1.7b (1.4 GB)").grid(row=0,column=2,sticky="w")
        self.vars = {}
        for i,(key,label) in enumerate([("temperature","temp"),("num_ctx","ctx"),("num_thread","threads")], start=1):
            ttk.Label(st, text=self.t[label]).grid(row=i,column=0,sticky="w",padx=8,pady=6)
            v = tk.StringVar(value=str(self.settings[key])); self.vars[key]=v
            ttk.Entry(st, textvariable=v, width=14).grid(row=i,column=1,sticky="w")
        ttk.Button(st, text=self.t["save_set"], command=self.save_settings).grid(row=4,column=1,pady=10,sticky="w")

    def toggle_lang(self):
        self.lang = "en" if self.lang=="bn" else "bn"
        self.settings["language"]=self.lang; self.store.save_settings(self.settings)
        for w in self.winfo_children(): w.destroy()
        self._build(); self.refresh_all(); self.check_status()

    def refresh_all(self):
        self.chat_list.delete(0,"end")
        for c in self.chats: self.chat_list.insert("end", c["title"][:40])
        self.render_chat(); self.refresh_memory()
    def refresh_memory(self):
        self.mem_list.delete(0,"end")
        for i,m in enumerate(self.memory): self.mem_list.insert("end", f"{i+1}. {m['question'][:90]}")
    def render_chat(self):
        self.view.config(state="normal"); self.view.delete("1.0","end")
        for m in self.chat()["messages"]:
            who = "আপনি / You" if m["role"]=="user" else "WTF"
            self.view.insert("end", f"{who}:\n{m['content']}\n\n")
        self.view.config(state="disabled"); self.view.see("end")

    def new_chat(self, save=True):
        c = {"id": str(int(time.time()*1000)), "title": "নতুন চ্যাট / New chat", "messages": []}
        self.chats.insert(0,c); self.current=c["id"]
        if save: self.store.save_chats(self.chats); self.refresh_all()
    def select_chat(self, _=None):
        sel = self.chat_list.curselection()
        if sel: self.current=self.chats[sel[0]]["id"]; self.render_chat()
    def delete_chat(self):
        if not messagebox.askyesno("WTF", "এই চ্যাট মুছবেন? / Delete this chat?"): return
        self.chats=[c for c in self.chats if c["id"]!=self.current] or []
        if not self.chats: self.new_chat(save=False)
        self.current=self.chats[0]["id"]; self.store.save_chats(self.chats); self.refresh_all()
    def export_chat(self):
        p=filedialog.asksaveasfilename(defaultextension=".md", filetypes=[("Markdown","*.md"),("Text","*.txt")])
        if p:
            txt="\n\n".join(f"**{m['role']}**: {m['content']}" for m in self.chat()["messages"])
            Path(p).write_text(txt, encoding="utf-8"); messagebox.showinfo("WTF", p)

    def check_status(self):
        def work():
            s=core.ollama_status(); model=self.settings["model"]
            if not s["running"]:
                msg="🔴 Ollama চলছে না — Start.bat চালান / Ollama not running, run Start.bat"
            elif s["installed"].get(model):
                msg=f"🟢 {self.t['ready']} • {model} ({core.MODELS[model]['base']}) • Offline"
            else:
                msg=f"🟠 মডেল নেই: {model} — Setup.bat চালান (একবার ডাউনলোড) / Model missing, run Setup.bat"
            self.after(0, lambda: self.status.config(text=msg))
        threading.Thread(target=work, daemon=True).start()

    def send(self):
        text=self.entry.get("1.0","end").strip()
        if not text: return
        self.entry.delete("1.0","end")
        c=self.chat(); history=list(c["messages"])
        c["messages"].append({"role":"user","content":text})
        if len(c["messages"])==1: c["title"]=text[:40]
        self.store.save_chats(self.chats); self.refresh_all()
        hits=core.retrieve(text, self.memory, top_k=3)
        self.used_label.config(text=f"{len(hits)} {self.t['used']}" if hits else "")
        msgs=core.build_messages(history, text, hits)
        self.status.config(text="⏳ "+self.t["thinking"])
        def work():
            reply=""
            try:
                for chunk in core.stream_chat(msgs, self.settings):
                    reply+=chunk
                    self.after(0, lambda r=reply: self._stream_render(r))
            except Exception as e:
                reply=(f"⚠️ সমস্যা: Ollama-তে যোগাযোগ হয়নি ({e})।\n"
                       "সমাধান: 1) Start.bat চালান 2) Ollama tray icon আছে কিনা দেখুন 3) Setup.bat আবার চালান।\n"
                       "Fix: run Start.bat, check the Ollama tray icon, or re-run Setup.bat.")
                self.after(0, lambda r=reply: self._stream_render(r))
            c["messages"].append({"role":"assistant","content":reply})
            self.store.save_chats(self.chats)
            self.after(0, lambda: (self.refresh_all(), self.check_status()))
        threading.Thread(target=work, daemon=True).start()
    def _stream_render(self, reply):
        self.view.config(state="normal")
        base="\n\n".join(f"{'আপনি / You' if m['role']=='user' else 'WTF'}:\n{m['content']}" for m in self.chat()["messages"])
        self.view.delete("1.0","end"); self.view.insert("end", base+f"\n\nWTF:\n{reply}")
        self.view.config(state="disabled"); self.view.see("end")

    def last_code(self):
        for m in reversed(self.chat()["messages"]):
            blocks=core.parse_code_blocks(m["content"])
            if blocks: return blocks[-1]
        return None
    def copy_code(self):
        b=self.last_code()
        if not b: return messagebox.showinfo("WTF","কোনো কোড ব্লক নেই / No code block yet")
        self.clipboard_clear(); self.clipboard_append(b["code"]); messagebox.showinfo("WTF","কোড কপি হয়েছে / Code copied")
    def save_code(self):
        b=self.last_code()
        if not b: return messagebox.showinfo("WTF","কোনো কোড ব্লক নেই / No code block yet")
        p=filedialog.asksaveasfilename(defaultextension="."+b["extension"], initialfile=f"code.{b['extension']}")
        if p:
            Path(p).write_text(b["code"], encoding="utf-8")
            if messagebox.askyesno("WTF", f"সেভ হয়েছে:\n{p}\n\nFolder খুলবেন? / Open folder?"):
                if sys.platform.startswith("win"): os.startfile(str(Path(p).parent))  # noqa
    def run_code(self):
        b=self.last_code()
        if not b or b["language"] not in ("python","py","javascript","js"):
            return messagebox.showinfo("WTF","শুধু Python/JavaScript কোড এখান থেকে চালানো যায় / Only Python/JavaScript can run here")
        if not messagebox.askyesno("WTF", "এই কোডটি চালাবেন?\n\n"+b["code"][:1500]):
            return
        folder=self.store.root/"code_workspace"; folder.mkdir(parents=True, exist_ok=True)
        f=folder/f"run.{b['extension']}"; f.write_text(b["code"], encoding="utf-8")
        cmd=[sys.executable,str(f)] if b["extension"]=="py" else ["node",str(f)]
        try:
            r=subprocess.run(cmd, capture_output=True, text=True, timeout=30, cwd=folder)
            out=(r.stdout+"\n"+r.stderr).strip() or "(no output)"
        except Exception as e: out=str(e)
        messagebox.showinfo("WTF — Output", out[:3000])

    # training memory
    def mem_select(self,_=None):
        sel=self.mem_list.curselection()
        if not sel: return
        m=self.memory[sel[0]]
        self.q_entry.delete("1.0","end"); self.q_entry.insert("end",m["question"])
        self.a_entry.delete("1.0","end"); self.a_entry.insert("end",m["answer"])
    def _mem_form(self):
        q=self.q_entry.get("1.0","end").strip(); a=self.a_entry.get("1.0","end").strip()
        return (q,a) if q and a else None
    def mem_add(self):
        f=self._mem_form()
        if not f: return messagebox.showinfo("WTF","প্রশ্ন ও উত্তর দুটোই লিখুন")
        self.memory.append({"question":f[0],"answer":f[1]}); self.store.save_memory(self.memory); self.refresh_memory()
    def mem_edit(self):
        sel=self.mem_list.curselection(); f=self._mem_form()
        if not sel or not f: return
        self.memory[sel[0]]={"question":f[0],"answer":f[1]}; self.store.save_memory(self.memory); self.refresh_memory()
    def mem_delete(self):
        sel=self.mem_list.curselection()
        if sel and messagebox.askyesno("WTF","মুছবেন? / Delete?"):
            del self.memory[sel[0]]; self.store.save_memory(self.memory); self.refresh_memory()
    def mem_import(self):
        p=filedialog.askopenfilename(filetypes=[("JSONL","*.jsonl"),("All","*.*")])
        if p:
            items=core.parse_jsonl(Path(p).read_text(encoding="utf-8"))
            self.memory+=items; self.store.save_memory(self.memory); self.refresh_memory()
            messagebox.showinfo("WTF", f"{len(items)} examples imported")
    def mem_export(self):
        p=filedialog.asksaveasfilename(defaultextension=".jsonl")
        if p: Path(p).write_text(core.to_jsonl(self.memory), encoding="utf-8")

    def save_settings(self):
        try:
            self.settings.update({"model":self.model_var.get(),
                "temperature":min(1,max(0,float(self.vars["temperature"].get()))),
                "num_ctx":int(self.vars["num_ctx"].get()), "num_thread":int(self.vars["num_thread"].get())})
        except ValueError:
            return messagebox.showerror("WTF","সংখ্যা ঠিক করে লিখুন / Enter valid numbers")
        self.store.save_settings(self.settings); self.check_status()
        messagebox.showinfo("WTF","সেভ হয়েছে / Saved. মডেল বদলালে সেটি আগে Setup দিয়ে ডাউনলোড থাকতে হবে।")

if __name__=="__main__":
    App().mainloop()

# WTF — অফলাইন বাংলা/English কোডিং সহকারী (Windows)

**Developer: Mohammad Abu Jafar (AGISpecialist)** • Version 1.0.0

WTF হলো তোমার নিজের Windows ল্যাপটপে চলা ছোট AI মডেল। বাংলা (বাংলা হরফ + Roman Bangla) আর English — এই দুই ভাষাতেই কথা বলবে, আর সব ধরনের programming language দিয়ে কোড লিখতে/বুঝতে সাহায্য করবে (Python, JavaScript, TypeScript, Java, C, C++, C#, PHP, Go, Rust, Kotlin, Swift, Dart/Flutter, SQL, HTML/CSS ইত্যাদি)।

## সত্যি কথা আগে জেনে নাও
- **একবার মাত্র internet লাগবে** Setup-এর সময়: Ollama (ফ্রি সফটওয়্যার) + মডেল ডাউনলোড। এরপর **সম্পূর্ণ অফলাইন** — internet ছাড়াই চলবে, তোমার চ্যাট/ডাটা ল্যাপটপের বাইরে যাবে না।
- মডেল: **qwen3:4b (2.5 GB ডাউনলোড)** — সেরা মান। চাইলে দ্রুত সংস্করণ **qwen3:1.7b (1.4 GB)**। তোমার 8 GB RAM, graphics card ছাড়া ল্যাপটপে CPU দিয়ে চলবে, তাই **উত্তর ধীর হবে** (প্রথম উত্তর আসতে কিছুক্ষণ, তারপর শব্দ শব্দ করে আসবে)। দ্রুত চাইলে fast মডেল বেছে নাও।
- **"Train" নিয়ে সত্যি কথা:** 8 GB RAM / GPU ছাড়া ল্যাপটপে মডেলের আসল weight-training (fine-tuning) করা বাস্তবে সম্ভব না — ওটার জন্য শক্তিশালী GPU লাগে। তাই WTF-এ আছে **লোকাল শেখানো (Training Memory)**: তুমি নিজে প্রশ্ন-উত্তর/কোডের উদাহরণ যোগ করবে, WTF উত্তর দেওয়ার সময় মিল থাকা উদাহরণগুলো নিজে খুঁজে ব্যবহার করবে। এভাবে তোমার নিজের স্টাইল/তথ্য শেখানো যাবে, অফলাইনেই। অ্যাপে দেখাবে কয়টা উদাহরণ ব্যবহার হয়েছে।
- এটা কোনো .exe installer না — zip খুলে `Setup.bat` চালালেই হবে। (Linux থেকে Windows .exe বানানো যায় না, তাই ভুয়া exe দেওয়া হয়নি।)

## Install (একবার)
1. Zip-টা খুলো (Extract) — যেমন Documents ফোল্ডারে। C: drive-এ কমপক্ষে **6 GB free** রাখো।
2. **`Setup.bat`**-এ double-click করো। Windows SmartScreen সতর্ক করলে: **More info → Run anyway**।
3. Setup নিজে করবে: RAM/disk check → Python না থাকলে install (winget) → Ollama না থাকলে install → মডেল বাছাই (1 = সেরা 2.5 GB, 2 = দ্রুত 1.4 GB, 3 = দুটোই; Enter দিলে 1) → `wtf` মডেল তৈরি → Desktop-এ **WTF** shortcut → অ্যাপ চালু।
4. প্রথমবার মডেল ডাউনলোডে internet-এর গতির উপর সময় লাগবে। মাঝপথে বন্ধ হলে Setup.bat আবার চালাও — যেখানে ছিল সেখান থেকে এগোবে।

## প্রতিদিন ব্যবহার
- Desktop-এর **WTF** shortcut, অথবা ফোল্ডারের **`Start.bat`** চালাও। Internet লাগবে না।
- বাংলায় লিখলে বাংলায়, Roman Bangla লিখলে Roman Bangla-য়, English লিখলে English-এ উত্তর দেবে।
- উপরে সবুজ 🟢 মানে প্রস্তুত। লাল 🔴 মানে Ollama চলছে না — Start.bat আবার চালাও।
- কোড এলে: **কোড কপি**, **কোড সেভ** (ভাষা অনুযায়ী .py/.js/.java ইত্যাদি ফাইল), Python/JavaScript হলে **কোড চালান** (আগে কোড দেখিয়ে অনুমতি চাইবে)।
- চ্যাট নিজে থেকে সেভ থাকে (`%LOCALAPPDATA%\WTF` ফোল্ডারে)। নতুন চ্যাট / মুছুন / Export বামদিকে।

## নিজে শেখানো (Training Memory)
1. **শেখানো** ট্যাবে যাও। আগে থেকেই 48টা বাংলা/English কোডিং উদাহরণ দেওয়া আছে।
2. প্রশ্ন + উত্তর লিখে **যোগ করুন**। যত ভালো উদাহরণ দেবে, উত্তর তত তোমার মতো হবে।
3. **Import/Export JSONL** দিয়ে উদাহরণ ফাইল আনা-নেওয়া যায় (প্রতি লাইনে `{"question": "...", "answer": "..."}`)।

## দ্রুত করতে চাইলে
- Settings → Model: `wtf-fast` বেছে নাও (আগে Setup-এ 2 বা 3 বেছে ডাউনলোড থাকতে হবে; না থাকলে Setup.bat আবার চালিয়ে 2 বাছো)।
- Context length 4096-ই রাখো (8 GB RAM-এর জন্য ঠিক)। বাড়ালে ধীর হবে ও RAM বেশি খাবে।
- অন্য ভারী সফটওয়্যার বন্ধ রাখলে উত্তর দ্রুত আসবে।

## সমস্যা হলে
- **অ্যাপ খোলে না / Python নেই:** Setup.bat আবার চালাও; তাও না হলে python.org থেকে Python install করে "Add python.exe to PATH" tick দাও।
- **🔴 Ollama চলছে না:** Start.bat চালাও, taskbar-এর tray-তে Ollama icon আছে কিনা দেখো।
- **🟠 মডেল নেই:** Setup.bat চালিয়ে মডেল ডাউনলোড শেষ করো।
- **খুব ধীর:** fast মডেল ব্যবহার করো, context কমাও (2048)।

## Uninstall
1. ফোল্ডারটা মুছে ফেলো, Desktop shortcut মুছো।
2. চ্যাট/শেখানো ডাটা মুছতে `%LOCALAPPDATA%\WTF` ফোল্ডার মুছো।
3. Ollama সরাতে: Settings → Apps → Ollama → Uninstall (মডেলসহ মুছতে `%USERPROFILE%\.ollama` ফোল্ডারও মুছো)।

---
WTF v1.0.0 • Developer: Mohammad Abu Jafar (AGISpecialist) • Base model: Qwen3 (Apache 2.0) via Ollama (MIT) — দুটোই ফ্রি ও open।

#!/usr/bin/env python3
"""Seeds threads.db with fictional demo data (used for the README screenshot). Run in the repo dir, then:
   SORNE_DEMO=1 SORNE_PORT=8799 .venv/bin/python panel.py"""
import sqlite3, time, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import importlib.util, sys
c = sqlite3.connect("threads.db")
c.executescript("""CREATE TABLE IF NOT EXISTS projects(repo TEXT PRIMARY KEY, base TEXT DEFAULT 'main', local_path TEXT, paths TEXT, archived INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS threads(id TEXT PRIMARY KEY, repo TEXT, title TEXT, session_id TEXT, branch TEXT, pr TEXT DEFAULT '', mode TEXT DEFAULT 'turbo', model TEXT DEFAULT 'sonnet', cost INTEGER DEFAULT 0, status TEXT DEFAULT 'idle', diff TEXT DEFAULT '', created REAL, updated REAL, archived INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY AUTOINCREMENT, thread TEXT, kind TEXT, text TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS seen(thread TEXT, eid TEXT, PRIMARY KEY(thread, eid));""")
for t in ("projects", "threads", "messages", "seen"): c.execute(f"DELETE FROM {t}")
now = time.time()
c.execute("INSERT INTO projects(repo,base,local_path) VALUES('acme/my-game','main','/Users/you/Projects/my-game')")
c.execute("INSERT INTO projects(repo,base) VALUES('acme/space-opera','main')")
diff = """diff --git a/Narrative/ch3/bartender.json b/Narrative/ch3/bartender.json
--- a/Narrative/ch3/bartender.json
+++ b/Narrative/ch3/bartender.json
@@ -12,7 +12,8 @@
   {"id":"bar_03","text_id":"L204","next":"bar_04"},
-  {"id":"bar_04","text_id":"L205","next":"bar_end"},
+  {"id":"bar_04","text_id":"L205","next":"bar_05"},
+  {"id":"bar_05","text_id":"L219","next":"bar_end"},
   {"id":"bar_end","text_id":"L206"}
diff --git a/Narrative/loc/en.csv b/Narrative/loc/en.csv
--- a/Narrative/loc/en.csv
+++ b/Narrative/loc/en.csv
@@ -205,3 +205,4 @@
-L205,"We don't serve your kind here."
+L205,"Drink up and get out. Nobody here owes you a favor."
+L219,"The harbor remembers every debt."
"""
c.execute("INSERT INTO threads VALUES('d1','acme/my-game','Rewrite the bartender dialogue in chapter 3 to be darker',?,?,?,?,?,31,'idle',?,?,?,0)",
  ("sesn_demo", "sorne/bartender-ch3-darker-8f2a", "https://github.com/acme/my-game/pull/14", "turbo", "sonnet", diff, now - 3000, now))
c.execute("INSERT INTO threads(id,repo,title,branch,pr,mode,model,cost,status,created,updated) VALUES('d2','acme/my-game','Fix broken quest transitions in act 2','sorne/act2-quest-links-31bc','https://github.com/acme/my-game/pull/13','turbo','sonnet',12,'idle',?,?)", (now - 9000, now - 8000))
c.execute("INSERT INTO threads(id,repo,title,mode,model,cost,status,created,updated) VALUES('d3','acme/my-game','Which nodes lead to the tavern?','audit','sonnet',4,'idle',?,?)", (now - 20000, now - 19000))
M = [("user", "Rewrite the bartender dialogue in chapter 3 to be darker and fix any broken transitions."),
 ("action", "📖 get_file_contents Narrative/ch3/bartender.json"), ("action", "📖 get_file_contents Narrative/loc/en.csv"),
 ("action", "✅ Running validator"), ("action", "⚠️ Validator found errors — the agent is fixing them"), ("action", "✏️ create_or_update_file Narrative/ch3/bartender.json"),
 ("action", "✏️ create_or_update_file Narrative/loc/en.csv"), ("action", "✅ Running validator"), ("action", "✅ Validator: 0 errors"), ("action", "🔀 create_pull_request"),
 ("agent", "Done — the bartender's tone is now colder and he gets one extra line.\n\n**What I checked**\n- Audit: `bar_04` pointed to a missing node `bar_05` (pre-existing); the dialogue flags are unchanged.\n- Validator: `VALIDATION: OK`\n\n**What I changed**\n- `Narrative/ch3/bartender.json`: new node `bar_05`, fixed the transition.\n- `Narrative/loc/en.csv`: rewrote `L205`, added `L219`.\n\nFixed pre-existing issue: `bar_04` → `bar_05` link was broken.\n\nPR: https://github.com/acme/my-game/pull/14"),
 ("cost", "14|14"),
 ("user", "Make L205 even harsher, but keep it under 70 characters."),
 ("action", "📖 get_file_contents Narrative/loc/en.csv"), ("action", "✏️ create_or_update_file Narrative/loc/en.csv"), ("action", "✅ Running validator"), ("action", "✅ Validator: 0 errors"),
 ("agent", "Updated `L205` (58 characters) and pushed a second commit to the same branch; PR #14 is updated.\n\n`VALIDATION: OK`"),
 ("cost", "9|23"),
 ("user", "Which nodes lead to bar_end? Audit only."),
 ("action", "📖 get_file_contents Narrative/ch3/bartender.json"),
 ("agent", "Only `bar_05` leads to `bar_end` (via `next`). No choices point to it directly."),
 ("cost", "8|31")]
for i, (k, t) in enumerate(M): c.execute("INSERT INTO messages(thread,kind,text,ts) VALUES('d1',?,?,?)", (k, t, now - 3000 + i * 40))
c.commit(); print("seeded")

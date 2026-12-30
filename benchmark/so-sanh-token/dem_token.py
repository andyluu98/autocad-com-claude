# -*- coding: utf-8 -*-
"""Dem token that cua Claude cho tung doan van ban, bang CLI `claude -p` (lay hieu so voi loi nhac trong).

python dem_token.py ten1=file1 ten2=file2 ...   Ton mot it han muc: moi file mot lan goi. CLAUDE_MODEL chon model.
"""
import json, os, shutil, subprocess, sys, concurrent.futures as cf
M = os.environ.get("CLAUDE_MODEL", "opus")
def goi(txt):
    r = subprocess.run([shutil.which("claude"), "-p", "--model", M, "--output-format", "json", "--tools", "", "--strict-mcp-config", "--restricted",
                        "--no-session-persistence", "--system-prompt", "Reply with OK only."],
                       input="Reply OK.\n<t>\n" + txt + "\n</t>", capture_output=True, text=True, encoding="utf-8", timeout=100, cwd=os.environ["TEMP"])
    try: d = json.loads(r.stdout)
    except ValueError: raise SystemExit("CLI loi: " + (r.stdout + r.stderr)[:600])
    u = d["usage"]; return u["input_tokens"] + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0), list(d.get("modelUsage", {}))
if __name__ == "__main__":
    viec = {"(rong)": ""}
    for a in sys.argv[1:]:
        k, f = a.split("=", 1); viec[k] = open(f, encoding="utf-8").read()
    with cf.ThreadPoolExecutor(5) as ex: kq = dict(zip(viec, ex.map(goi, viec.values())))
    nen = kq["(rong)"][0]; print("model", kq["(rong)"][1], "nen", nen)
    for k, (t, _) in kq.items(): print(json.dumps(dict(ten=k, token=t - nen, ky_tu=len(viec[k])), ensure_ascii=False))

"""Exercise checkpoint generator in a disposable real Git repository."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from resume_validator import DOCS, block, inventory, git, delta
from generate_resume_checkpoint import generate
with tempfile.TemporaryDirectory() as tmp:
    os.chdir(tmp)
    git("init","-q")
    git("config","user.email","test@example.invalid")
    git("config","user.name","Test")
    Path("docs").mkdir()
    Path("a.html").write_text("old")
    Path("b.html").write_text("delete")
    git("add",".")
    git("commit","-qm","base")
    s={"schema_version":1,"status":"READY","batch_id":"base","base_commit":git("rev-parse","HEAD").strip(),"active_task":"S03","next_action":"review","evidence":"fixture","progress":{"heading_checked":1,"sitemap_pages":2,"heading_fixes":0,"image_fixes_reported":0},"heading_audited_paths":["a.html"],"workstreams":{"S03":"pending"},"inventory":inventory()}
    for p in DOCS: Path(p).write_text(block(s))
    s["tracker_blobs"]={p:git("hash-object",p).strip() for p in DOCS}
    Path("docs/RESUME-STATE.json").write_text(json.dumps(s))
    git("add",".")
    git("commit","-qm","checkpoint")
    Path("a.html").write_text("new")
    Path("b.html").unlink()
    Path("c.html").write_text("added")
    git("add","-A")
    review=dict(s,batch_id="next",changes=delta(s["inventory"],inventory()),path_reviews={"a.html":"modified","b.html":"deleted","c.html":"added"})
    try:
        generate(dict(review,path_reviews={}))
    except ValueError:
        pass
    else:
        raise AssertionError("Incomplete review accepted")
    result=generate(review)
    assert result["last_changes"]=={"added":["c.html"],"modified":["a.html"],"deleted":["b.html"]}
    subprocess.run([sys.executable,"-B",str(ROOT/"scripts/resume_validator.py")],check=True)
    git("commit","-qm","synchronized")
    subprocess.run([sys.executable,"-B",str(ROOT/"scripts/resume_validator.py")],check=True)
    Path("a.html").write_text("stale")
    git("add","a.html")
    assert subprocess.run([sys.executable,"-B",str(ROOT/"scripts/resume_validator.py")]).returncode==1
print("Generator integration passed")

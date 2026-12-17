import pathlib, zipfile, hashlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
paths=sorted(p.name for p in ROOT.glob('*-calculator.html'))+['assets/css/calculator-experience.css','assets/js/cost-calculator.js','assets/js/calculator-scope.js','assets/js/calculator-report.js','assets/js/site-utility-controls.js']
assert len(paths)==13, paths
out=ROOT/'release-output'
out.mkdir(exist_ok=True)
archive=out/'WallnFloor-calculator-update.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for name in paths:
        p=ROOT/name
        assert p.is_file(),name
        z.write(p,name)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert sorted(z.namelist())==sorted(paths)
print(archive.name,archive.stat().st_size,'bytes',len(paths),'files',hashlib.sha256(archive.read_bytes()).hexdigest())

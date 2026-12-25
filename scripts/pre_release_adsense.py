"""Independent pre-release screening, not Google approval or policy certification."""
import json, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
checks={
 'adsense_content_audit.py':['duplicate_metadata','repeated_paragraphs','near_duplicates','missing_static_links'],
 'authority_audit.py':['flags'],
 'faq_markdown_audit.py':['flags'],
 'entity_audit.py':['flags'],
 'image_provenance_audit.py':['missing'],
}
reports={}; blockers=[]
for script,keys in checks.items():
    data=json.loads(subprocess.check_output([sys.executable,str(ROOT/'scripts'/script)],cwd=ROOT,text=True))
    reports[script]=data
    for key in keys:
        if data[key]: blockers.append({'check':script,'field':key,'count':len(data[key])})
for name in ['about-us.html','contact-us.html','privacy-policy.html','cookie-policy.html','guide-standards.html','disclaimer.html']:
    if not (ROOT/name).is_file(): blockers.append({'missing_page':name})
review_candidates=[{'page':p,'selected_words':n,'review_status':'pending'} for p,n in sorted(reports['adsense_content_audit.py']['word_counts'].items(),key=lambda item:item[1])]
report={'editorial_review_queue':review_candidates,'content_warnings':reports['adsense_content_audit.py']['flags'],'automated_status':'blocked' if blockers else 'passed','blockers':blockers,'manual_review_required':['Originality and usefulness of individual pages','Image ownership and product relevance','Business claims and actual project evidence','Live consent and analytics','Search Console and AdSense account status'],'google_approval':'not assessed by Google','reports':reports}
(ROOT/'pre-release-adsense.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='reports'},indent=2))
sys.exit(bool(blockers))

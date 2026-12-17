# Wall & Floor Business Studio — development foundation

This isolated Django application is **not** the production public website. The existing static website and production release branch remain unchanged. No ad scripts, AI API requests, paid services, social posting, or live publishing are performed.

## Run on Windows PowerShell
From repository root:
```powershell
cd business-studio
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py bootstrap_studio
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8090
```
Open http://127.0.0.1:8090/admin/ and log in with the superuser you created. No default password exists. Use SQLite only for local development. `python manage.py test` runs the tests.

## Included
- Django authentication, user/group permissions, admin CRUD, and branded dashboard.
- Draft page records and metadata import from the existing sitemap. **Full page body, gallery and template migration are not yet implemented.**
- Categories, menu links, media metadata/rights, products/stock, calculator tier rates.
- Disabled-by-default AdSense and Infolinks configurations, desired blocked categories, planning CPM, device/page rules. The read-only configuration preview never enables third-party ads; provider controls are separate.
- Agent profile and job brief registry; disabled by default. No execution, scheduling, provider keys or agent adapters.
- Social drafts and planned dates only. No remote publishing.
- PostgreSQL settings available via environment variables, but production deployment, backups, 2FA, login throttling, audit history and operational hardening are release gates.

## Configuration
Production requires STUDIO_DEBUG=0, STUDIO_SECRET_KEY, STUDIO_ALLOWED_HOSTS, STUDIO_DB_HOST, STUDIO_DB_PASSWORD, and optional STUDIO_DB_NAME, STUDIO_DB_USER, STUDIO_DB_PORT. Do not expose Django runserver or commit secrets. A hardened HTTPS reverse proxy and production WSGI server still need configuration.

## Next milestones
1. Import real article/product content and approved visual components, immutable revisions and staged static HTML generation; preserve all current URLs.
2. Ad integration with explicit consent, provider-side safety review and safe page/slot allowlist. Confirm network approval first; strict family-safe mode should use reviewed direct sponsors.
3. Product/catalog and calculator runtime integration, signed publication manifest and rollback.
4. Agent adapters for the user's existing agents, persistent queue, spending limits, sources and human approvals.
5. Social OAuth connectors, idempotent scheduled publishing, CRM, RAG chatbot, and commerce workflows.

## Batch 3: Advertisement Manager
Run `python manage.py migrate` to add direct campaign records without resetting the database. Open `/admin/monetization/`. Configure network approval manually, review provider-side safety controls, preview page/device eligibility, and manage reviewed text-only sponsorships with scheduling and contract fees. Emergency stop is a permission-checked, CSRF-protected POST with admin activity logging. The publisher snippets are escaped references, not live scripts. All live delivery, advertising consent integration, network reporting and actual deployment remain release gates.

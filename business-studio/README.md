# Wall & Floor Business Studio — development foundation

This isolated Django application is **not** the production public website. The existing static website and production release branch remain unchanged. Live publishing is disabled until a release directory and web server are configured. No ad scripts, AI requests, paid services or social posting are enabled.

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

## Batch 4 — Content Studio (development / staging only)

From the existing `business-studio` directory, install updated requirements, migrate,
and import article sections:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py bootstrap_studio
.\.venv\Scripts\python.exe manage.py import_editorial
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8090
```

Open `http://127.0.0.1:8090/admin/content/` as an authorized staff member.

- Content Studio lists drafts, revisions and sources. Create page records with a
  hero, introduction, SEO title/description, category, and ordered text/image/FAQ/
  collection-card/related-link sections. Save before previewing.
- The article importer extracts editable text, headings, lists, FAQ and local image
  references from the checked-out `.blog-body` HTML. Internal links in paragraphs
  become separate related-link sections; tables become plain text. It preserves
  original files, previously imported drafts and operator edits. It does **not**
  reproduce all original markup, scripts, galleries, metadata or components.
  Local image references are unconfirmed until a human verifies rights and alt text.
- Media accepts private JPG/PNG/WebP uploads (12 MB, 24 megapixels, no animated
  images) or validated `assets/...` paths. HTTPS references are metadata only;
  they must be uploaded manually for use in approved content. Back up uploads
  and the database together. Do not expose the upload folder as a public directory.
- Set header, footer and drawer navigation in Navigation. The generated template
  includes base site links plus active custom links in position order. New pages
  can link to themselves; other page targets must already be imported website URLs.
  Existing live site menus are **not** rewritten.
- To stage: save, preview, submit, then approve. Approval needs the custom
  `approve_page_revision` permission as well as page change and content view
  permissions. The latest approved snapshot is stored in the database and audited.
  Editing a page resets its draft status. Changed media, navigation, content or
  source HTML blocks export until reviewed again.
- Download staging ZIP includes generated HTML, content-addressed raster images
  and a source/revision manifest; it is intentionally noindex and has a visible
  staging notice. It doesn't upload or overwrite any site file. Use it only for
  isolated review, not as a production release. Before live integration, review
  original layout/component parity, schema, canonical URLs, menus, internal links,
  consent, accessibility, and production deployment/rollback.
- Home, journal listing, calculator runtime and metadata-only imported pages
  cannot be exported as replacements. Product templates here are editorial,
  not an e-commerce checkout; rates, stock, APIs and automated publishing are
  later integration work.

The new CMS template uses the existing Wall & Floor palette and sharp editorial
presentation but is not a pixel-identical copy of the legacy static header,
footer and card components. The production branch remains unchanged.

## Visual editor upgrade (Batch 4.1)

Click any content page to open the visual canvas, not the advanced Django form.
The editor uses the website's existing Jost typeface (from the checked-out design
system, where available) and dark journal palette by default. Choose warm light
or alternative fonts from Page settings.

- Click the title, introduction, heading, or paragraph directly to edit.
  Select paragraph text for bold, italic, underline and HTTPS links.
- Add blocks from the top toolbar or the plus control between blocks. Drag
  in the document outline or use Up/Down in the block panel; positions are
  calculated automatically. Undo/redo works for the current unsaved session.
- Page settings control theme, width, base font, heading size, line height,
  global spacing and section dividers. Selected-block settings control local
  font, size, weight, color, alignment, before/after spacing and image width.
  Spacer and separator blocks are explicit.
- Choose an image from the thumbnail media library or upload a private
  JPG/PNG/WebP directly. Existing media rights/alt text are still reviewed
  before approval. Save before opening the saved preview or review workflow.
- Desktop/tablet/mobile width and Preview layout are available before saving.
  The same document styles are rendered in the saved preview and static ZIP.
- The advanced record form is still accessible under More actions. The
  editor preserves existing page IDs and existing block IDs, detects changes
  from another tab, validates settings and sanitizes inline formatting. No
  earlier article import is needed after migration.
- Previous approved snapshots use the prior staging template and must be
  reopened/reviewed before exporting with the upgraded renderer. Live site
  files are not overwritten. The generated document is styled to match the
  site journal but does not reproduce every legacy component or script.

Update:
```powershell
git pull --ff-only origin development/business-studio
cd business-studio
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8090
```

## Site content, menus and starter layouts (4.2)

Stop the local server and back up db.sqlite3 and uploads before updating.
After pulling the development branch, run these from business-studio:

    .\.venv\Scripts\python.exe manage.py migrate
    .\.venv\Scripts\python.exe manage.py sync_site

For a fresh database run bootstrap_studio before sync_site. Existing installations
with imported pages need only migrate and sync_site. The command uses checked-out
HTML, not a live crawl. It skips pages with an existing import, body, hero, excerpt,
blocks, reviews or revisions. It reads initial header, drawer and footer links from
index.html once and remembers initialization even if all links are later removed.
Edit order and visibility at /admin/core/menulink/ and click Save. Links to new
draft pages require staging their destination separately before deploying menus.

The visual editor exposes Exit and Delete page. Exit offers save, discard or cancel
when dirty. Delete opens Django confirmation and respects protected references
(including approved revisions and linked pages). Delete affects the CMS database
only. It does not delete the original HTML. Running bootstrap_studio again may
recreate removed source page records. Single-row selection exposes actions above
the page, category and navigation lists, subject to account permissions.

Use Content Studio > New page for blank, journal, collection, detail or existing
page layouts. An existing page is copied as independent draft blocks with shared
media references. Review the copy's links, category, SEO fields and usage rights.
The importer converts static text, images, lists, tables, FAQs and card links into
editable blocks. Scripts, interactive forms, calculators, video playback and exact
legacy layout behavior are outside the static import. Preview before any release.

## Content Studio list and publishing checks

The default order is last saved first, with the ID breaking ties. Newest added
uses descending IDs, including imports. Filters and sorting stay in the URL.
Use Duplicate to start a new draft, or History to inspect admin activity.
Publishing checks validates saved content for staging. Review the preview,
then use Review & approval. Approval creates a snapshot. Export rechecks
that snapshot. The ZIP is a single-page staging artifact, not a deployment.

## Navigation and logos

Back up the local database and uploads. Apply migrations with manage.py migrate.
Open Navigation, then Header, Hamburger or Footer. Main and Extra menus
control separate rows. Empty extra rows disappear. Select the destination
by title or use HTTPS. Drag or use the arrows, then Save navigation.
Hiding a link keeps the destination page intact. An empty hamburger falls
back to visible header links. The default logo is a text wordmark.
Select existing library artwork or upload an owned raster image. Uploads
are saved to the library immediately even if menu edits are discarded.
Logo widths are independent per location and device. Mobile widths shrink
to keep controls accessible. One-line footers scroll if too wide and wrap
on phones. Use the extra footer menu only if a second row is wanted.

Changes affect all CMS previews and subsequent staging packages. Reload
open editor tabs. New navigation or logo content invalidates prior export
approvals. Review again before export. Source HTML and live hosting are
unchanged. Editors need menu change access and CMS read permissions.

### Navigation buttons

Use Add link / button or select any item in the builder preview. Appearance
chooses text, solid red or outline, with compact or regular button size.
Destination supports a website page, HTTPS URL, WhatsApp (international
number and optional message), phone and email. New tab is available for
web destinations. Phone and email use handlers installed on the visitor's
device. No arbitrary JavaScript or automated message sending is supported.
Saved CMS previews use staff-only internal page previews and real external
destinations. Staging HTML uses website URLs. Mobile header links are shown
in the hamburger; configure an equivalent mobile CTA in that menu as needed.
The upgrade restores the existing imported Get Quote button style and its
new-tab behavior without changing the URL. Navigation changes require
fresh revision approval for a staging export.

### Original website navigation preview and staging

After pulling the development branch, back up the Studio database, then run
`python manage.py migrate` and `python manage.py sync_site`. Existing navigation
edits are preserved; the homepage category bar is initialized once.

Keep the admin at port 8090. In a separate terminal, run:

```powershell
python manage.py runserver 127.0.0.1:8091 --settings=studio.native_preview_settings --noreload
```

Open http://127.0.0.1:8091/ for the original site with saved global navigation,
branding, action buttons and footer. The source website assets must be present
in the parent checkout. This is a read-only loopback preview, not a production
server; external tracking and form submissions are restricted. For the
navigation-only staging ZIP and links to original pages, open
http://127.0.0.1:8090/admin/native-site/. The ZIP must be overlaid on a separate
copy of the matching original site, not on the live hosting account. Original
HTML body has not been replaced by the visual editor; draft content and new CMS
pages still require a separate reviewed publication workflow.

## Batch 4 publication and recovery

Content Studio → Publish website & backups (/admin/publish/) is restricted to
active staff superusers. The Windows development workflow still supports
preview and ZIP exports. Publication uses a Linux filesystem shared by Django,
the worker and the static web server. It does not upload over FTP or configure
a hosting account.

### Initial setup

1. Back up the existing public site, database and uploads independently.
   Use a private directory outside the checkout and document root, for example
   /srv/wallnfloor-releases. Put the complete public static site including
   media, fonts, JS, CSS and sitemap.xml in its baseline directory. Never copy
   the application, database, credentials or repository metadata there.
   HTML bytes must match the imported website checkout. Baseline stays intact.
2. From the private directory, run `ln -s baseline current` once. Set
   STUDIO_RELEASE_ROOT to the absolute private directory for Django and the
   worker. Give the service user write access and the static server read
   access to the website. Serve only current/ as the document root. Prevent
   script execution and directory listings. Never expose sibling files.
   Test the symlink switch on a private host before directing live traffic.
3. Use production settings, PostgreSQL and a stable private STUDIO_SECRET_KEY.
   Preserve the signing key with the backups. For isolated local tests only,
   a .local-test-only file in the private directory allows DEBUG mode.
4. Run `python manage.py publish_due` every minute using a system timer or
   cron in the same virtual environment, working directory and settings.
   Monitor nonzero exits. Only one scheduled release is allowed at a time.
   Stale or altered releases stay blocked until cancelled and reviewed again.
5. Provision disk space for a full copy per release. Monitor storage and
   retain separate off-host backups. The restore button covers website files,
   not the database, editor history, secrets or user uploads.

### Editorial workflow

Review navigation and the combined staging ZIP first. Select every approved
CMS page that should be online. Previously active matching revisions are
selected automatically. Unchanged original pages keep the native runtime.
A selected replacement uses the entire CMS template. Staging banners and
noindex are omitted for published CMS pages. Publish now or schedule in PKT.
New pages enter the sitemap on publication. Re-approve affected pages after
navigation changes. To unpublish, remove incoming menu links, deselect the
page and confirm its removal under Unpublish. A replaced original returns to
its baseline body with current navigation. A CMS-only page disappears.

Backups are prior static releases. Restore checks the signed inventory before
switching the current link. The displaced release remains available for
recovery. Restore does not modify CMS drafts. If a schedule is pending,
cancel it before switching releases. For an offline drill use
`python manage.py test core.test_combined core.test_native_site core.test_releases`.

## Batch 5 · Products, inventory and calculator pricing

Back up the Studio database, then run `python manage.py migrate` and
`python manage.py bootstrap_studio` from business-studio. Bootstrap fills
missing starter tiers without replacing saved settings. Open
`/admin/commerce/` with product and calculator rate viewing permissions.

1. Review PKR ranges, installation and cutting percentages for each tier.
   Only verified rows replace website defaults. Wallpaper uses rolls,
   moulding uses running feet and other calculators use square feet.
   Blinds, curtains and ceilings use billable area with zero cutting waste.
2. In Products, give each item a unique SKU and URL slug. Record opening
   stock as a positive adjustment with a reference. Use signed whole-unit
   adjustments for receipts, sales and corrections. Existing stock is
   retained on migration. Movement history starts with the first adjustment.
   Use the reorder threshold for low-stock alerts. Deactivate items with
   movements to retain their history.
3. Leave the calculator link blank for internal items. Linking an active
   item to a verified tier publishes its SKU, name, description, price,
   available stock count and optional licensed image on the category
   calculator. Zero-stock and inactive products are omitted on next export.
   The room estimator uses quality tiers. Individual calculators also
   support exact product selection and reject quantities above listed stock.
4. Review the native preview and website staging ZIP before publishing.
   Price and availability are static snapshots. Publish again after changes.
   Changed published values invalidate a pending schedule. Estimates do not
   reserve units or process orders. A website rollback also restores its
   previous public prices and availability, leaving the inventory ledger intact.
5. Tests: `python manage.py test core.test_commerce core.test_releases`.

## Batch 5.1 · CMS recovery, packs and storefront

Run the database migration before opening either server. No existing product
is automatically opted in to the new storefront. Existing stock is retained.
The public site changes only through a subsequent release.

### Editing

- Back returns to the previous local admin URL. Close leaves the editor.
  Save draft retains ordinary field values on this browser for 30 days,
  scoped to the signed-in user and URL. Reopen the same page and select
  Restore draft, or use Browser drafts in Overview, Commerce or Content Studio.
  Uploaded file bytes, secrets, passwords and destructive actions are excluded.
  Do not rely on browser storage for backups. Clear drafts on shared devices.
- The visual editor also retains its existing server-side Save draft action.
  Navigation recovery includes edits applied to the preview. A changed
  server revision blocks automatic visual and navigation draft recovery.
- Commerce overview provides direct View, Edit and Delete links. Edit rates
  in the filtered table and use Save. Deleting an unlinked tier returns the
  website to its default calculation. Bootstrap skips deleted starter rows.
  Linked rates and products with movements are protected. Unlink the tier
  or deactivate the product instead of losing its history.

### Product setup

- Use a separate SKU and slug for each finish. Add variant copies the base
  settings. Give variants the same family key to share one product page.
  Each has its own colour, specification, description, image, price and stock.
- Choose website image searches assets/ and the existing media library.
  Importing a file does not assert ownership. Confirm rights, alt text and
  licence in Media library before export. Local preview allows inspection.
- Set unit price per roll, panel, sheet, piece, ft or sq.ft. For a bundle of
  12 panels enter 12 as size, plus the bundle price if discounted. Enable
  Bundles only for full packs. To receive 2 boxes and 1 loose panel enter
  2 as bundle adjustment and 1 as unit adjustment. Stock increases by 25.
  With loose sales enabled, 13 panels cost one bundle plus one single.
  Stock is in whole selling units. Use separate SKUs for different box sizes.
- Link a verified calculator tier and enter coverage when selling in another
  unit. For example, a panel measuring 8 ft by 6 inches covers 4 sq.ft.
  Wallpaper calculators use rolls. Verify actual dimensions and allowances.
  The shop quotes material. Calculators also apply installation and extras.

### Preview and publication

Select Active and Storefront on a SKU, then save. Open the local preview
at http://127.0.0.1:8091/shop.html or use Commerce overview → Preview.
Customers can search, filter and sort, switch variants, change quantities
and combine SKUs into a WhatsApp quote list. No message is sent automatically.
This is a quotation workflow. There is no payment gateway, order reservation
or stock deduction. The quote list is local to the browser. Prices and public
stock counts match the most recent release, not live warehouse transactions.

The staging ZIP includes shop.html and product-<family>.html for listed
families. Release checks block path collisions. Publication adds the pages
to the sitemap and a shop link to original footers. Review the whole shop
before activating a release. Removing a family removes its generated page
on the next full publication. A static rollback restores prior website files.

## Batch 5.2 · Automatic product pages and retail promotions

Apply migration `0013_product_sales_gallery` (`python manage.py migrate`).
This adds optional fields and a product gallery relation without changing
existing SKU prices, stock, saved pages or storefront eligibility.

- Products & inventory → Add product: the selling unit is a 21-option
  dropdown (piece, panel, roll, sheet, tile, box, bundle, square foot,
  square metre, linear foot, metre and others). Existing custom units can be
  retained when editing old records. Stock continues to use whole units.
- Save the product, then use **Product page** on its inventory row, Commerce
  overview, or **Preview saved product page** in its editor. The authenticated
  preview works for inactive products and cannot submit a quote. New products
  default to Storefront selected and Active unchecked. Only active,
  storefront-enabled products in active categories enter a public release.
- Content Studio → Create page → Shop product page selects an existing saved
  SKU, opening its automatic page. No duplicate Page record is created.
  Editorial product guides remain available separately for custom articles.
- Product information includes a main image, additional gallery photos from
  website assets or Media library, brand, material, colour, specification,
  installation/care and optional SEO metadata. The store page, variant
  options, availability, photos and structured Product/Offer data are generated
  from the product records. All exportable images require verified rights,
  licence and alt text. Purchase cost is private and omitted from site output.
- Set the regular unit price and optional sale price per unit. Enter regular
  and sale bundle prices separately. A bundle-only SKU uses bundle sale price,
  not a separate loose-unit sale price. Discounts must be positive and below
  the regular price. When a unit discount makes an otherwise offered bundle
  more expensive than the same loose units, the lower total is used.
- Start and end times are optional, interpreted in Asia/Karachi. Preview shows
  scheduled, active or ended promotions using the current time. Shop cards,
  variant prices, quotation basket, Google structured data and verified
  calculators use the same effective prices at release snapshot time.
  Customers can filter the shop by sale or stock availability. Duplicate
  price blocks and fake sale badges are not needed.
- A **static** published release does not change itself when a sale starts
  or ends. Review and publish again at the sale boundary to change the public
  offer. Previously scheduled general releases will refuse activation if the
  price snapshot changes after review. There is no automatic live sale
  scheduler, payment processing, checkout, stock reservation or order
  fulfillment service in this batch.
- Verification: `python manage.py test core.test_catalogue core.test_commerce
  core.test_releases core.test_native_site core.test_combined core.tests`.

## Batch 5.3 · Product-linked visual pages and colour options

Apply migration `0014_linked_product_pages` using `python manage.py migrate`.
The migration preserves existing products, inventory, promotional prices and
editorial pages. Existing automatic product previews remain available.

- Content Studio → Create page → **Shop product page** → select an existing
  product. The form pre-fills its title, category and storefront slug.
  Create and open editor creates a linked draft page; a family with an
  existing linked page opens that page rather than creating a duplicate.
  Alternatively click **Design page** in the product list or overview.
- In the visual editor, select **Product** in the inspector. Edit the selected
  colour/specification's name, description, price, sale prices/dates, images,
  gallery, material, brand and care. Select split, reversed or stacked product
  layout; toggle gallery/specifications/care or place the product before or
  after editorial blocks. Edit Page/SEO/theme and add regular content blocks.
  Save draft validates and saves the page **and the linked SKU changes** as
  one transaction. Stock changes remain in inventory. Current live static
  files do not change until a new publication.
- Choose Pieces/loose units only, Full bundles only, or Both in the product
  form or editor. Bundle modes use a pack size of at least two. Only relevant
  sale fields are displayed; a bundle-only product must use a bundle sale,
  not a loose-unit sale. The shop lets customers explicitly choose pieces
  or bundles when both are sold, and displays quantities and prices accordingly.
  Bundle quote quantities are converted to base units for stock checks.
- For example: PKR 600 per piece, 10 pieces per bundle, PKR 5,500 regular
  bundle, PKR 5,300 sale bundle. In bundle-only mode leave unit sale blank.
  For both modes, a unit sale price must be less than PKR 600.
- Use **Add another colour** within the same Add/Edit product form (up to 30
  extra options in a save). Enter each colour, optional specification, unique
  SKU (or auto-generated SKU), prices and opening stock. Options initially
  inherit the parent product's selling mode, images and other attributes;
  edit each SKU separately, or select it in the linked visual editor for
  per-option pricing, gallery and selling mode. Opening stock is recorded
  in the stock ledger. Duplicate SKU/colour-and-specification is rejected.
- Preview the saved linked page in Content Studio. To publish its design,
  review and approve the linked page and select its approved revision in
  the combined staging/release workflow. The new shop card points to that
  page instead of duplicating the automatic page. Without a selected linked
  revision the generated automatic product page remains the fallback.
  Scheduled sale boundaries still require static republishing. No checkout,
  payment gateway, stock reservation or fulfillment has been introduced.

## Batch 5.4 · Premium product design and gallery

Existing linked product pages automatically use the new responsive product
design, without a database migration. Their saved products, photos and editorial
content are preserved. For a linked page, open Content Studio → Visual editor
→ Product. The hero gallery and purchase panel use the Wall & Floor warm/dark
theme, sharp corners and red accent. Long descriptions and specifications are
separated from the purchase controls.

- The gallery has previous/next controls, selectable thumbnails, a counter,
  keyboard arrow navigation and horizontal touch gestures. It is manual (no
  distracting auto-play). With one photo, no slider controls are shown. Choose
  Fill gallery frame or Show complete image; disable Show gallery for main
  image only. Change main image or Add gallery image directly on the canvas.
- Choose a variant using the colour/specification cards (dropdown for large
  variant families). Its photos, name, description, specification, prices,
  promotion, buying units and stock update together. The canvas offers quick
  links to Edit prices & sale, Edit colour & content and Edit style & buttons.
  The Product inspector edits the selected SKU and preserves other variants.
- Choose Shop now + Get quote, Shop now only, or Get quote only. The public
  Shop now button adds or updates the selected SKU and quantity in the quote
  list; Get quote opens WhatsApp with the selected quantity and estimate.
  Private preview buttons only simulate the selected amount, never send nor
  add an actual quote. There is no payment gateway/order checkout.
- Set independent title, description, price, primary button background and
  button text colours in the Product inspector. Reset to inherit the theme;
  choose the page's light/dark theme and typography in Page. Custom colours
  are validated before save. Choose split, reversed or stacked layouts as before.
- Save draft and use the existing review/approval/release process. New design
  controls use backward-compatible defaults; they do not invalidate approval
  hashes merely by being introduced. Actual custom changes still need approval.
  Existing live static website files are unchanged until publication.

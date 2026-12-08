# GoreeCloud homepage

Source for the new single-page public website at https://www.goreecloud.com/.

- `index.html` is the sole public content page.
- `404.html` provides an honest not-found response for removed URLs.
- `assets/` contains the locally served stylesheet and verified first-party GoreeCloud umbrella identity artwork.
- `_headers` defines production security headers.
- `robots.txt` and `sitemap.xml` list the one public content URL.

The homepage defaults to GoreeCloud UI light Canvas/Surface/Lens materials. This site deliberately uses the optional Lagoon accent family; GoreeCloud UI does not prescribe a global brand hue. A visitor can opt into dark appearance using the header control; only the selected appearance is stored in browser-local storage, with no analytics or remote account link. The native mobile navigation disclosure retains an accessible name at phone widths, dismisses after link activation or an outside click, and restores focus on Escape. Same-page destinations accept programmatic focus without entering the normal Tab order. Navigation remains usable without JavaScript. The floating mobile disclosure is viewport-bounded with internal scrolling, including on short landscape screens. The 404 utility shares the same appearance and has no inline scripts or styles. The homepage identifies GoreeCloud as a personal and family technology project, not a business. Its hero links to the existing public [GoreeCloud Suite catalog](https://github.com/GoreeCloud/goreecloud-suite), which owns user-facing product discovery; the homepage does not duplicate the catalog, disclose private services, restore retired routes, or claim that unreleased services are deployed. The official logo and connected-world artwork originate from `GoreeCloud/brand-assets`. GoreeCloud UI design language supplies the Canvas / Surface / Lens material principles.

## Hosting

Cloudflare Pages project: `goreecloud-website`; custom domain `www.goreecloud.com`. The original Git-connected repository ID differs from this repository's ID; deployment through direct-upload Wrangler is independent until source integration is intentionally reconciled. Do not infer that pushing this repository alone deploys the site.

This repository does not contain the former public website, any copy of the former pages, or site backups.

## Verification

Run the dependency-free source checks before release:

```sh
python3 -m unittest discover -s tests -v
```

For optional real-browser regression checks, use an existing, trusted Playwright Core installation with Chromium, Firefox and WebKit already provisioned. Node must be able to resolve `playwright-core` (for example, using the owner's qualified Node module path). No dependency installation or browser download is performed by this repository's test script:

```sh
node scripts/verify_browser.cjs
```

The script serves only the reviewed static site files on an ephemeral loopback port, blocks external browser requests, uses fresh contexts, and verifies menu reachability at short and normal viewport heights, fragment focus, appearance persistence and no-JavaScript navigation. Chromium runs with its sandbox enabled. It writes no screenshots, telemetry, or production changes.

The source-quality workflow checks the same contracts on GitHub. Published production assets must be independently verified against a specific source commit; GitHub `push` is not currently a verified Cloudflare production deploy trigger.

## Optional local self-hosting

The site is also packaged as a small OCI container with an inspected, digest-pinned upstream NGINX unprivileged base image. **Docker Compose is the preferred self-hosting entry point**:

```sh
docker compose up --build -d
curl -I http://127.0.0.1:18080/
docker compose down
```

`compose.yaml` binds only to `127.0.0.1:18080`, runs UID 101, drops all Linux capabilities, enables a read-only filesystem, and provides a temporary `/tmp` filesystem. A separate HTTPS-terminating reverse proxy is required before any public exposure. Do not forward the container port directly to the internet, and do not use this example to change the existing Cloudflare DNS or production service.

The same `Dockerfile` builds as a Podman OCI image (`podman build -t goreecloud-homepage:local .`). A rootless Podman runtime smoke test verified the local homepage, assets, legacy-route 404s and CSP. `podman compose` requires a separate Compose provider and was not available on the test laptop. No production self-hosted deployment is implied. No old website assets or backups are included.

## Live website integrity checks

The separate `.github/workflows/production-integrity.yml` workflow is read-only and runs at 03:17, 09:17, 15:17 and 21:17 UTC (subject to GitHub Actions scheduling), with manual `workflow_dispatch` available. It compares all nine publicly served site files byte-for-byte with the current `main` source; it also checks the HTTPS canonical redirect, the expected obsolete-route 404 responses, and essential response security headers.

Run the same check manually:

```sh
python3 scripts/verify_live.py
```

These checks do **not** deploy, collect visitor information, create website backups, write to Cloudflare, or store production copies. After a source change that affects public site bytes, the check will intentionally fail until the verified new release is deployed; source CI success is **not** a production deployment. GitHub-hosted scheduled runs are best-effort, not an uptime guarantee or a substitute for a deployment source integration.

## License, artwork provenance and trademark boundaries

The first-party GoreeCloud homepage source, documentation and original supporting SVG illustrations in this repository are provided under the [Apache License, Version 2.0](LICENSE), copyright (c) 2026 GoreeCloud. The two local SVG assets are **byte-identical to the independently recorded first-party masters** in [GoreeCloud Brand Assets](https://github.com/GoreeCloud/brand-assets/tree/main/brand/goreecloud): the permanent owner-supplied G-logo vector and the original connected-world illustration. Their original SVG blobs and provenance were checked before this license selection.

**Trademark rights are separate.** Apache-2.0 does not grant permission to use the GoreeCloud brand name, official mark or any other service/product trademark to imply endorsement or impersonate the project. See Apache-2.0 section 6 and the [founder-owned identity source record](https://github.com/GoreeCloud/brand-assets/blob/main/brand/goreecloud/README.md). This website-specific license does not automatically relicense **all** artwork in the separate Brand Assets repository.

The digest-pinned upstream NGINX unprivileged OCI base image is **referenced but not vendored** and remains governed by its own distribution terms and notices. Any new icons, fonts, packages or imported assets need a separate rights and attribution review. Publishing these source files under Apache-2.0 does **not** establish Cloudflare deployment equivalence, production provenance, or permission to change infrastructure.

### Mobile readability follow-up

Founder-provided mobile captures of the live homepage showed extremely thin type, hard-to-read secondary text and embedded artwork labels, and oversized section gaps. The draft retains approved art, palette, light/dark modes, local assets, and the four-pillar separation. The canonical GC UI system stack remains the fallback; named local Roboto/Arial on phones and allowed weight synthesis address a possible platform font-mapping issue (not a confirmed physical-device root cause). No downloaded font or new dependency. Explicit body weight, larger mobile copy/control/label sizes, less compressed heading tracking, reduced spacing and surface shadows, natural-height cards and a responsive text key for the approved artwork improve readability. The image's alt retains the equivalent pillar names; visual-only key is hidden from accessibility tree. Source/hosted/browser qualification and founder physical-device review remain distinct from release approval. Cloudflare Pages is read-only; no upload or main merge.

Pillar iconography follows GC UI's original 24×24 line glyphs from `src/icons.js` at `2c5642c197c84f63c8143888e822f8d67a5f950f` (blob `6550d00b170bfc498cb4b3fd2dfac29cf65e8159`): eyeOff for privacy, shield for cybersecurity, share/connected nodes for integration, grid for design language. Exact static decorative paths, currentColor, 1.8 stroke and round joins/caps; not product logos, no remote sprite, script or new runtime asset. Removed external-link arrows from noninteractive card taglines. Review actual render in both themes.

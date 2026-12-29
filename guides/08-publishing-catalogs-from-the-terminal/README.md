# Publish a highlighted catalog from the terminal

**Combines** the catalog builder, Terminal, multivitamin-web and GitHub Pages.

## When to combine

Inês wants to publish the Phoenix catalog after revising the Lukla shear
gate. She checks that the routing step still opens the plug file before
publishing the full catalog. The same reader runs at the family root and
inside each catalog.

## Source scenarios

- Follow [the Lukla gate](https://github.com/MICharisma/phoenix-multivitamin/tree/main/features/01-routing-and-plugs/01-lukla-shear-gate)
  from the controller through the plug to the HTML module.
- Use the [Hobart manifest check](https://github.com/MICharisma/terminal-multivitamin/tree/main/features/13-http-with-curl/13-hobart-release-manifest)
  to inspect the published files.
- The [reader’s site command](https://github.com/MICharisma/multivitamin-web/blob/main/scripts/site.mjs)
  adds the catalog stories and reader assets to the checked Shiki output.

## Architecture

```mermaid
flowchart LR
  A[Committed catalog] --> B[Validate lessons and render source]
  B --> C[Fresh output plus reader]
  C --> D[Local browser check]
  D --> E[gh-pages]
  E --> F[Read back manifest and selected step]
```

## The seams

A v1 manifest points to files relative to its own directory. A lesson’s
`file#region` selects a secondary file in that example. The reader links
back to the catalog commit that supplied the code. The catalog and
family site use the same hash routes.

## Worked scenario

From a directory containing sibling checkouts and a working installation
of the maintainer’s `@micharisma/multivitamin-build` package, set
`MV_BUILDER` to its absolute `src/cli.mjs` path. The reader has a default
for the maintainer’s directory layout. The package is local.

```sh
test -z "$(git -C phoenix-multivitamin status --porcelain)" || exit 1
preview=$(mktemp -d)
(
  cd multivitamin-web || exit 1
  npm ci && npm test && npm run build &&
    node scripts/site.mjs ../phoenix-multivitamin "$preview/phoenix-multivitamin"
) || exit 1
python3 -m http.server 8748 --bind 127.0.0.1 --directory "$preview"
```

Open the Phoenix folder in the preview. Step one highlights the approach
in `shear_gate_plug.ex`. Select the next step and check that it returns
to the controller. For the complete family preview also build the other
catalogs and the Supplements directory as siblings.

On an authorized release, use a clean checkout of the dedicated
`gh-pages` branch. Inspect the staged changes for source files, the
manifest, the reader bundle and `.nojekyll`. Keep the source checkout on
`main`. Publish from the branch root, then read back the commit.

```sh
base=https://micharisma.github.io/phoenix-multivitamin
sha=$(git -C phoenix-multivitamin rev-parse HEAD)
curl -fsS "$base/manifest.json?rev=$sha" |
  jq -e --arg sha "$sha" '.commit == $sha and all(.features[]; (.examples | length) == 13)'
```

## Pitfalls

- Use a fresh output folder. A reused directory can retain withdrawn files.
- Publish only the generated site. Test cassettes, developer settings and
  build caches belong in the development tree.
- A successful manifest fetch does not check an interactive step. Visit
  [the live gate](https://micharisma.github.io/phoenix-multivitamin/#/phoenix/01-routing-and-plugs/01-lukla-shear-gate?step=1)
  and confirm the selected source and line numbers.

# Check the catalog family from one shell

**Combines** Terminal with RubyLLM, Phoenix, Stimulus, SwiftData, Apple Intelligence and multivitamin-web.

## When to combine

Inês Carvalho maintains the catalogs from a co-working space in Porto. Before
Saturday’s release she needs a dated log and an accurate exit status from
each repository. A colleague will use her summary to decide which checks to
repeat. The details belong in the log.

## Source scenarios and commands

- The [Campinas directory hooks](https://github.com/MICharisma/terminal-multivitamin/tree/main/features/16-zsh-configuration-aliases-and-functions/11-campinas-makerspace-hooks)
  show how to enter a project without losing the starting directory.
- [Yogyakarta batik scans](https://github.com/MICharisma/terminal-multivitamin/tree/main/features/02-globbing-and-expansion/09-yogyakarta-batik-scans)
  uses path modifiers like `:h` to find a parent directory.
- The [Thessaloniki jq filter](https://github.com/MICharisma/terminal-multivitamin/tree/main/features/13-http-with-curl/12-thessaloniki-grades-jq)
  extracts fields like those on the [Queenstown METAR desk](https://github.com/MICharisma/phoenix-multivitamin/tree/main/features/03-controllers-and-json/01-queenstown-metar-desk).

| Project | Check |
| --- | --- |
| [RubyLLM](https://github.com/MICharisma/rubyllm-multivitamin/blob/main/.github/workflows/test.yml) | Play recorded requests with live mode disabled. |
| [Phoenix](https://github.com/MICharisma/phoenix-multivitamin/blob/main/.github/workflows/test.yml) | Run the example and application tests in the test environment. |
| [Stimulus](https://github.com/MICharisma/stimulus-multivitamin/blob/main/.github/workflows/test.yml) | Parse JavaScript as modules. Open the changed examples separately. |
| [SwiftData](https://github.com/MICharisma/swiftdata-multivitamin/blob/main/README.md) | Exercise isolated stores on macOS. |
| [Apple Intelligence](https://github.com/MICharisma/apple-intelligence-multivitamin/blob/main/README.md) | Validate the roster and test each kit with the current Xcode. |
| [Reader](https://github.com/MICharisma/multivitamin-web/blob/main/package.json) | Check the lesson parser and roles, then build the distribution. |

## Architecture

Each suite runs in its own subshell. A failure adds one name to the report.
The next subshell starts in the original directory. The parent writes a
single summary and returns nonzero if any job failed.

## The seams

Set `MV_ROOT` to the directory containing the sibling checkouts. Install
dependencies first. Run this on a Mac with Xcode and the project toolchains
available. Use `mv-check --copy` to copy the summary to the clipboard.

## Worked scenario

```zsh
# Supplement glue for a zsh session
mv-check() {
  emulate -L zsh
  local log=~/Library/Logs/multivitamin/$(date +%F).log
  local repo kit file
  local -a failed repos=(
    rubyllm-multivitamin phoenix-multivitamin stimulus-multivitamin
    swiftdata-multivitamin apple-intelligence-multivitamin multivitamin-web
  )
  mkdir -p "$log:h" || return 1
  for repo in $repos; do
    print -r -- "== $repo" | tee -a "$log"
    (
      cd "${MV_ROOT:-$HOME/code}/$repo" || exit 1
      case $repo in
        rubyllm-*) LIVE=0 mise exec -- bundle exec rake test ;;
        phoenix-*) mise exec -- mix test ;;
        stimulus-*)
          for file in **/*.js(.); do
            node --input-type=module --check < "$file" || exit 1
          done ;;
        swiftdata-*) swift test ;;
        apple-*)
          python3 scripts/validate_catalog.py || exit 1
          for kit in Packages/*Kit(/); do
            swift test --package-path "$kit" || exit 1
          done ;;
        multivitamin-web) npm test && npm run build ;;
      esac
    ) >> "$log" 2>&1 || failed+=("$repo")
  done
  local summary="${#repos} repos checked, ${#failed} failed ${(j:, :)failed}"
  print -r -- "$summary" | tee -a "$log"
  if [[ $1 == --copy ]]; then print -r -- "$summary" | pbcopy; fi
  (( ! ${#failed} ))
}
```

With `mise exec -- mix phx.server` already running in the Phoenix checkout,
Inês checks the airport route from another shell.

```sh
curl -fsS http://127.0.0.1:4000/features/03-controllers-and-json/01-queenstown-metar-desk/metar/export \
  | jq -er '.metar | "\(.station) \(.wind) QNH \(.qnh)"'
```

## Pitfalls

- Keep the runner’s status when logging. Piping each suite through `tee`
  without `pipefail` can turn a failed test into a successful write.
- Keep the repository path quoted. A space in the directory name is normal.
- Record missing SDKs separately from failed assertions. A kit suite does
  not exercise Siri on a device.
- Run `tests/run-examples.zsh` in the Terminal checkout separately. The
  runner provides a private clipboard by default. Running a pasteboard
  script directly can replace your clipboard.

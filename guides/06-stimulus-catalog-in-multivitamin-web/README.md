# Stimulus + multivitamin-web: authoring a catalog the client can render

**Combines:** Stimulus (values, dispatching events), multivitamin-web (React 19 client), and `@micharisma/multivitamin-build` (the artifact builder).

## When to combine

The Point Wilson horn pairs a Boolean value with a button in HTML.
Use this pattern when the reader needs to follow a controller across
files. All fifteen Stimulus features use the same catalog format.

## Source scenarios and files

| Piece | Where | What it brings |
| --- | --- | --- |
| Stimulus | [Values · 03 · Fog signal board](https://github.com/MICharisma/stimulus-multivitamin/tree/main/features/09-values/03-fog-signal-board) | One controller (`signal_horn_controller.js`) plus `index.html`: the simplest two-file case. |
| Stimulus | [Dispatching events · 04 · Lopez freight bell](https://github.com/MICharisma/stimulus-multivitamin/tree/main/features/13-dispatching-events/04-lopez-freight-bell) | Five controllers in one scenario: the case that needs `file#region` names. |
| RubyLLM | [`multivitamin.json` on `main`](https://github.com/MICharisma/rubyllm-multivitamin/blob/main/multivitamin.json) and [Chat basics `feature.json`](https://github.com/MICharisma/rubyllm-multivitamin/blob/main/features/01-chat-basics/feature.json) | The metadata shape already published. |
| Phoenix | [Routing and plugs · 01 · Lukla shear gate `lesson.json`](https://github.com/MICharisma/phoenix-multivitamin/blob/main/features/01-routing-and-plugs/01-lukla-shear-gate/lesson.json) | A multi-file lesson: steps naming `shear_gate_plug.ex#name-approach` and `shear_gate_html.ex#plug-order`. |
| Web client | [`src/registry.ts`](https://github.com/MICharisma/multivitamin-web/blob/main/src/registry.ts) and [`src/data/types.ts`](https://github.com/MICharisma/multivitamin-web/blob/main/src/data/types.ts) | One registry entry per multivitamin; `Lesson`, `StepRegion` (with optional `file`), `Highlights`. |

## Architecture

```mermaid
flowchart LR
  subgraph Repo["stimulus-multivitamin"]
    M["multivitamin.json"]
    F["features/09-values/feature.json"]
    L["03-fog-signal-board/lesson.json"]
    J["signal_horn_controller.js with region markers"]
  end
  Repo --> B["@micharisma/multivitamin-build"]
  B --> A["gh-pages: manifest.json, html, highlights.json, lesson.json"]
  A -->|"fetch over HTTPS + CORS"| W["multivitamin-web: registry entry 'stimulus'"]
```

## The seams

1. **The artifact format is the contract.** The client reads
   `manifest.json` with `formatVersion: 1`, and per example `html`,
   `lesson`, and `highlights` (see the multivitamin-web README). Anything the
   build emits in that shape renders. Anything else falls back to plain code.
2. **Region names are the join key.** A lesson step's region name must match
   a `region:` marker in the source. For any file other than the lesson's
   `source`, prefix it: `index.html#horn-markup`.
3. **The first primary region chooses the file.** Use the source tabs
   to compare it with setup or results in another file. Names are relative
   to the lesson directory, including any subdirectory.

## Worked scenario: Fog signal board in the client

Values · 03 teaches Boolean values with the Point Wilson horn: `""`, `"00"`,
`"no"`, and `"false "` all read as `true`, and only a missing attribute is
the default `false`. Annotate it so the client walks through three steps:
declare the values, flip them from actions, read them back in `render()`.

### `multivitamin.json` (repo root)

```json
{
  "name": "stimulus",
  "title": "Stimulus multivitamin",
  "language": "javascript",
  "grammar": "javascript",
  "repo": "MICharisma/stimulus-multivitamin",
  "features": ["09-values"]
}
```

### `features/09-values/03-fog-signal-board/lesson.json`

```json
{
  "title": "Fog signal board",
  "source": "signal_horn_controller.js",
  "steps": [
    {
      "label": "Declare sounding and manned as Boolean values",
      "api": "Controller.values",
      "regions": [{ "name": "declare-values", "role": "primary" }]
    },
    {
      "label": "Sound and silence the horn by assigning the value",
      "api": "this.soundingValue =",
      "regions": [
        { "name": "flip-sounding", "role": "primary" },
        { "name": "index.html#horn-markup", "role": "setup" }
      ]
    },
    {
      "label": "Read the value, the raw attribute, and hasSoundingValue",
      "api": "this.hasSoundingValue",
      "regions": [{ "name": "read-back", "role": "primary" }]
    }
  ]
}
```

### Markers in `signal_horn_controller.js`

Use `// region:` in a controller and `<!-- region: horn-markup -->`
around the matching page controls. Give each step a primary region.

```json
{
  "name": "stimulus",
  "title": "Stimulus multivitamin",
  "language": "javascript",
  "grammar": "javascript",
  "repo": "MICharisma/stimulus-multivitamin",
  "features": ["09-values"]
}
```

### `features/09-values/03-fog-signal-board/lesson.json`

```json
{
  "title": "Fog signal board",
  "source": "signal_horn_controller.js",
  "steps": [
    {
      "label": "Declare sounding and manned as Boolean values",
      "api": "Controller.values",
      "regions": [{ "name": "declare-values", "role": "primary" }]
    },
    {
      "label": "Sound and silence the horn by assigning the value",
      "api": "this.soundingValue =",
      "regions": [
        { "name": "flip-sounding", "role": "primary" },
        { "name": "index.html#horn-markup", "role": "setup" }
      ]
    },
    {
      "label": "Read the value, the raw attribute, and hasSoundingValue",
      "api": "this.hasSoundingValue",
      "regions": [{ "name": "read-back", "role": "primary" }]
    }
  ]
}
```

### Markers in `signal_horn_controller.js`

> **Assumption to verify.** The highlighting spec defines markers as
> `# region: name`, `# endregion: name`, and `# focus: expr`, and the
> Phoenix trial added HEEx's `<%!-- region: … --%>`. A JavaScript catalog
> needs `// region:` and HTML needs `<!-- region: -->`. Confirm the build
> package recognizes them, or add them, before annotating 195 scenarios.

```js
export default class extends Controller {
  static targets = ["hornName", "reading"]
  // region: declare-values
  // focus: sounding: Boolean
  static values = {
    sounding: Boolean,
    manned: Boolean
  }
  // endregion: declare-values

  // region: flip-sounding
  soundHorn() {
    this.sounding = true
  }

  silenceHorn() {
    this.sounding = false
  }
  // endregion: flip-sounding

  // render() is unchanged, wrapped in a read-back region.
}
```

### Open the lesson

[Read the fog signal board](https://micharisma.github.io/multivitamin-web/#/stimulus/09-values/03-fog-signal-board).
The shared registry uses `catalog("stimulus", "Stimulus", "JavaScript", description)`.
[Guide 08](../08-publishing-catalogs-from-the-terminal/) covers publishing.

## Pitfalls

- Declare each step's API in `feature.json`. The builder warns about
  undeclared APIs and rejects lessons with no covered primary region.
- HTML and JavaScript use different comment forms. Keep markers on their
  own lines and out of strings.
- For the five Lopez freight bell controllers, start with
  `freight_desk_controller.js` and prefix other regions with the file
  name and `#`. Click each step and check which source opens.

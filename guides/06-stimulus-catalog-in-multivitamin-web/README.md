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
    H["index.html with the three slips"]
    J["signal_horn_controller.js with the getter and setter"]
  end
  Repo --> B["@micharisma/multivitamin-build"]
  B --> A["gh-pages: manifest.json, html, highlights.json, lesson.json"]
  A -->|"fetch over HTTPS + CORS"| W["multivitamin-web: registry entry 'stimulus'"]
```

## The seams

The manifest lists the paths to each lesson, its highlighted HTML and its line
ranges. The browser resolves those paths relative to the manifest. The lesson
names regions. The builder turns source comments into those regions and removes
the markers from the code the reader sees.

A bare name belongs to the lesson’s `source` file. A reference such as
`signal_horn_controller.js#soundingvalue` names the file and its region.
The step’s primary region selects the file. The other tabs stay available
for inspecting setup and results.

## Worked scenario

### A fog signal in two files

[Open the fog signal board](https://micharisma.github.io/stimulus-multivitamin/#/stimulus/09-values/03-fog-signal-board).
The first three steps stay in `index.html`. Compare the slips from Point
Wilson, Ediz Hook and Marrowstone. This is the third region in the page.

```html
        <!-- region: boolean-3 -->
        <!-- focus: "FALSE" -->
        <section class="scenario horn" data-controller="signal-horn" data-signal-horn-sounding-value="FALSE" data-signal-horn-manned-value="no">
        <!-- endregion: boolean-3 -->
```

Use **Run example**. Marrowstone’s `"FALSE"` decodes to false. The crew
slip says `"no"`, which decodes to true. Compare an empty attribute at
Dungeness with a missing one at Smith Island. Only the missing attribute
makes `hasSoundingValue` false.

### Follow the property into JavaScript

[Step four](https://micharisma.github.io/stimulus-multivitamin/#/stimulus/09-values/03-fog-signal-board?step=4)
opens the controller. This is the fourth entry in `lesson.json`. The
`boolean-3` setup reference still belongs to `index.html`.

```json
{
  "label": "Read and rewrite the Boolean through a property",
  "api": "soundingValue",
  "regions": [
    {
      "name": "signal_horn_controller.js#soundingvalue",
      "role": "primary"
    },
    {
      "name": "boolean-3",
      "role": "setup"
    }
  ]
}
```

Compare the primary reference with the region in `signal_horn_controller.js`.

```js
  // region: soundingvalue
  // focus: soundingValue
  get sounding() {
    return this.soundingValue
  }

  set sounding(on) {
    this.soundingValue = on
    this.render()
  }
  // endregion: soundingvalue
```

Press **Sound the horn**, then **Silence the horn**. Both actions assign
to `sounding`. Its setter updates the Stimulus value and renders the
reading again. On a previously missing slip, the new attribute now reads
`"false"` and `hasSoundingValue` stays true.

### Try a different primary file

[Open the Lukla shear gate](https://micharisma.github.io/phoenix-multivitamin/#/phoenix/01-routing-and-plugs/01-lukla-shear-gate).
Its main source is a controller, but the first primary reference selects a
plug. Move to the second step to return to the controller. The same
`file#region` convention works in both languages.

[Guide 08](../08-publishing-catalogs-from-the-terminal/) covers the build and publication checks.

## Pitfalls

- Declare each step's API in `feature.json`. The builder warns about
  undeclared APIs and rejects lessons with no covered primary region.
- HTML and JavaScript use different comment forms. Keep markers on their
  own lines and out of strings.
- For the five Lopez freight bell controllers, start with
  `freight_desk_controller.js` and prefix other regions with the file
  name and `#`. Click each step and check which source opens.

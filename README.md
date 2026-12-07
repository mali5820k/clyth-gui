# Clyth GUI

Build a persistent window from native layout, widgets, syntax runs and input events. State and event handling live in the Clyth application. The graphical presenter exchanges frames and typed UI events with the client.

| Package | Compiler | Maturity | Direct package dependencies |
|---|---|---|---|
| `gui@0.2.0` | Clyth V1.0.0 | Experimental | None |

## Install with clythp

Once the official release assets and reviewed registry index are public, run these commands in your application directory. Keep the generated `clyth.lock` with the application's source to pin the package closure.

```sh
registry=https://raw.githubusercontent.com/mali5820k/clythp-public-registry/main/clyth-repo-store.json
clythp --registry "$registry" lock gui@0.2.0 -o clyth.lock
clythp sync clyth.lock --dest .clythp
clythp verify clyth.lock --dest .clythp
```

## Try the example

The studio example switches theme, recomputes panel geometry on resize and edits its filter. The automated check decodes the real frames and sends focus, text and backspace events. See the [example source](examples/studio.clyth).

Use the installed Clyth V1.0.0 SDK and Python 3.11 or later. This example builds without clythp, network access or a package registry. Run from the repository root.

```sh
python3 tests/check.py
```

The check compiles the current checkout, exercises the resulting executable and keeps the executable and application license metadata in `.build/check/`. 
## Build the example against a locked installation

From this repository, with `clythp` and `clythc` on PATH and the offline source mirror extracted, run the following commands. The public compiler verifies the local installation against `release.lock` before binding the modules.

```sh
mkdir -p .build
clythp --offline --registry "$CLYTH_OFFLINE_REGISTRY" sync release.lock --dest .clythp
clythc build examples/studio.clyth --package-lock release.lock --package-dir .clythp -o .build/example
```

## Qualification and dependencies

Client protocol is display independent. A visible desktop window requires the separate graphics presenter with its fonts and Linux X11/OpenGL support. CDB includes a private qualified presenter.

## Show the window

After building the example, point `CLYTH_SDK` to the portable SDK root and run from an X11/XWayland desktop.

```sh
d="$CLYTH_SDK/lib/clyth/cdb-desktop"
SDL_VIDEODRIVER=x11 SDL_VIDEO_GL_DRIVER="$d/lib/libGL.so.1" CLYTH_GUI_FONTS="$d/share/fonts" \
  "$d/lib/ld-musl-x86_64.so.1" --library-path "$d/lib" "$d/libexec/graphics" -- "$PWD/.build/check/application"
```

## Frame and input

Start a frame using `guiStudio(frame,light)`. Compose components with `guiWidget(frame,role,id,x,y,w,h,text,state)`. Rectangles use logical pixels. ID zero marks display-only content. Positive IDs identify interactive controls. Call `guiShow(frame,events,display,input)` to present a frame and receive a typed `GuiInput`. A false return signals a closed or invalid channel. `input.width` and `input.height` report the logical viewport. Recompute the layout on a resize event. `GuiScroll.fit`, `move` and `reveal` bound the visible rows.

| Role | Use |
|---|---|
| panel, surface, toolbar, status, rule | Group content, menus, actions and status |
| title, heading, eyebrow, label, muted, mono | Shared text hierarchy |
| menu, tab, button, primary, icon | Buttons, toolbar icons, menu items and selected tabs |
| row, line, code, input | Selectable table cells, clickable line gutters, syntax-highlighted Clyth source and text input |
| badge, node, link, axis, tick | State tags, relationship diagrams and navigable timelines |

The state bit field supports selected/current (1), positive (2), destructive (4), disabled (8) and breakpoint (16). Link rectangles run from upper left to lower right; the selected bit mirrors a link horizontally. The client can assign a separate action to a line gutter or a code row. The native Clyth syntax tokenizer emits styled runs on an eight-pixel grid; it preserves spaces, expands tabs and colors single-line comments, strings, numbers, keywords and names. Horizontally clipped lines can be scrolled by the application.

| Input kind | Payload |
|---|---|
| 0 | Window closed |
| 1 | Activated control ID |
| 2 | New logical window dimensions |
| 3 | Signed vertical wheel value and pointer x/y |
| 4 | Unicode text-entry scalar and focused input ID |
| 5 | Key and focused control ID. Values 1–11 mean backspace, enter, escape, left, right, up, down, page up, page down, home and end |

Tab and Shift+Tab traverse enabled controls. Enter and Space activate focused buttons. Text belongs to the application; an input widget displays the supplied value and emits edits for its host to apply. Input methods, platform accessibility trees and generalized docking remain outside this interface. The presenter uses antialiased font atlases, monitor DPI and an optional explicit scale. Its bundled typefaces cover Latin, Greek, Cyrillic and common punctuation in the loaded atlas. Other code points may display a fallback glyph.

## Reproduce a source release

From a clean checkout, run `python3 build-release.py --out .build/release` with the installed SDK on PATH and a new output directory. See [RELEASING.md](RELEASING.md) for the independent artifact and versioning procedure.

## Licensing & Implementation Provenance

| File | Description |
|---|---|
| [LICENSE](LICENSE) | MIT license covering original Clyth contributions, adaptations, and modifications. |
| [UPSTREAM_PROVENANCE.md](UPSTREAM_PROVENANCE.md) | Technical provenance, pinned upstream commits, original authors, applicable licenses, adapted components, and Clyth-specific modifications. |
| [ExternalLicenses.json](ExternalLicenses.json) | Canonical machine-readable external licensing records, including applicable license texts and copyright notices. |
| [ExternalLicenses.md](ExternalLicenses.md) | Generated human-readable representation of the external licensing records. |

Applicable upstream license terms and copyright notices remain in effect for their respective components. Retain original notices and the generated `.licenses.json` when redistributing compiled modules or applications. Run `python3 scripts/render-licenses.py --check` to verify the local inventory.


### Upstream Acknowledgment & Maintenance Responsibility

Clyth gratefully acknowledges the original developers, maintainers, and contributors whose open-source implementations have contributed to the development of its compiler, standard library, and package ecosystem.

Where an upstream implementation has been ported, translated, or adapted into Clyth, the resulting implementation is independently developed and maintained by the Clyth project. These adaptations are not official upstream releases and do not imply endorsement, affiliation, or maintenance responsibility on the part of the original developers.

Bug reports, feature requests, performance concerns, and support requests specific to Clyth implementations should be directed to the respective Clyth repository rather than to the original upstream maintainers.

All applicable upstream copyrights, licensing terms, and implementation provenance are preserved and acknowledged.

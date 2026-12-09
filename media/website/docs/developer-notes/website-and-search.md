# Website

## Source layout

[www.pinballctl.com](https://www.pinballctl.com/) is a static GitHub Pages site
containing the project website and documentation. Sources live in this repository;
the published site is generated from them. The website source sits alongside the
backglass project under `media/`. GitHub Actions publishes the checked
`build/site/` artifact, so the source location is independent of public URLs.

- `media/website/docs/`: user guides, technical references, Technical Guide and Developer Notes.
- `media/website/content/`: navigation, feature content and documentation URL mappings.
- `media/website/templates/`: shared page content and illustrations.
- `media/website/assets/`: styles, browser scripts, screenshots and documentation images.
- `media/website/utils/`: site builder, Markdown renderer, link checker and screenshot tools.
- `.github/workflows/website.yml`: GitHub Actions build and Pages deployment.

Edit the source files and shared templates. Update navigation and links when
pages change, and review text and images before publication to exclude personal
information, credentials and private machine data.

Use the Pinball CTL vector sample for public backglass examples and screenshots.
The [Godot Backglass tutorial](../user-guide/godot.md) introduces the sample and
shows how to build a backglass from a blank Godot project.

## Feature page layouts and screenshot viewer

Use the split layout for feature heroes with a screenshot beside the title and
summary. Use the wide layout for dense screenshots that benefit from the full
page width, such as the Rules editor. Use the text layout when the screenshots
belong in the sections below the introduction. Side-by-side heroes and panels
align at the top and stack with the text first at mobile widths.

The screenshot viewer follows the page order of zoomable images and wraps at
either end. The previous and next controls sit below the image and caption.
In Fit view, the left and right arrow keys and horizontal touch swipes
also browse the screenshots. The caption below the image uses the figure caption,
image title or alt text. Each image opens at Fit.
Pinch on a touchscreen or touchpad to zoom, or use **+**, **−** or **Ctrl + mouse
wheel**. Desktop pinch and wheel zoom centre on the pointer. Use two-finger
scrolling on a touchpad, click and drag with a mouse, or drag on the touchscreen
to pan a zoomed image.

## Build output

Run commands from the repository root. Use the project's `.venv` with Python 3.12
or later; see [Development and testing](../developer-guide/development.md) for the
checkout setup. Install the website dependencies if needed:

```sh
.venv/bin/python -m pip install Markdown==3.7 Pillow==12.0.0
```

Build and validate the site:

```sh
.venv/bin/python media/website/utils/build-site.py
```

The builder renders into a temporary `build/website-*` workspace, runs the site
checker and removes the generated files when finished. Failed builds also clean
their temporary output. No final website directory is retained by this command.
The checker validates local page, image and section links, redirects and metadata;
it does not verify external websites or the technical accuracy of the prose.

To preview locally:

```sh
.venv/bin/python media/website/utils/build-site.py --preview
```

Open `http://localhost:8090`. Check changed pages, navigation and images at desktop
and mobile widths. Stop with **Ctrl+C** to close the server and remove the preview
files. Use `--preview 8091` if another port is needed.

Documentation uses the full viewport by default and offers a 1440 px reading
width. At narrow widths, wide tables scroll inside their frames.

Automation that needs files for upload can use `--output build/site`, followed by
`media/website/utils/check-site.py --site build/site`. This explicitly retains a checked
artifact; the caller must remove it after use. Outputs must stay inside `build/`,
and existing nonempty directories need the website build marker before replacement.
Unrelated package and firmware output is left alone.

## Publishing

Commit the intended source changes and push `main`. The **Build website and docs**
workflow then:

1. Sets up Python 3.12 and installs the website dependencies.
2. Builds and checks the site.
3. Uploads `build/site/` as the GitHub Pages artifact.
4. Removes `build/site/` in an unconditional cleanup step, including after a failed upload.
5. Deploys the checked artifact to [www.pinballctl.com](https://www.pinballctl.com/).

The workflow also supports a manual run from GitHub Actions. Leave **deploy**
unchecked to build and validate only, or enable it to publish the result.

After publishing, check that both the build and deploy jobs succeeded. Open the
live homepage and changed documentation pages, check their links and images, and
verify any redirects for moved or removed pages. A local build or commit alone
does not update the live site.

The sitemap’s `lastmod` dates come from committed changes to each page’s source
content and embedded media. Feature records in shared JSON files are dated
individually. The Pages build fetches Git history for these dates. Builds without
full history omit them, and a rebuild uses the same dates for unchanged content.

The website declares a 96 × 96 PNG favicon for Google Search. It uses the existing
mark from `media/website/assets/img/favicon.svg` on the site’s `#090f17` background.
If the mark changes, regenerate the PNG at the same URL so Google can refresh it
on a later crawl.

## Documentation navigation

The Technical Guide overview describes the system architecture and links to each runtime.
The menu groups the runtime reference under **Runtimes** and checkout,
release and website workflows under **Development**. **Test Bench** has its own
top-level menu for Overview, Wiring, Interface Boards, Components and Inventory.
**Hardware Compatibility** is a standalone reference in the Technical Guide. Its
pages use `/docs/technical-guide/` URLs, with redirects from `/docs/developer-guide/`.
Use the [Test Bench Components](test-bench/shopping-list.md) page for the
specific parts in the bench design.

`media/website/content/docs-navigation.json` sets the sidebar, mobile menu,
and Previous and Next links. Each group's `links` can contain nested groups.
Set `reading_order` on a topic group whose first page represents the topic in
breadcrumbs. The desktop sidebar opens the current group. The mobile menu
shows one group at a time and returns focus to the selected group when going back.

When consolidating pages, update links in the source and preserve old paths in
`media/website/utils/docs_navigation.py` and bookmark mappings in
`media/website/content/docs-legacy.json`. Bench pages also use section anchors
for earlier bookmarks. The Components checklist uses the same browser storage
key as the shopping list.

Run the website build after changing navigation. Check the current page,
parent groups, previous/next order, redirects and search at desktop and
mobile widths. Hardware validation and supplier pricing are separate checks.

<span id="shopping-list-purchase-panel"></span>

## Components checklist

**Shop selected items** opens a panel for products ticked **Need**. The panel
shows variants, buy quantities and individual product links. Opening a product
preserves its selection. Need sorting acts within each table. The subtotal and
purchase panel include selections across all tables.

Individual product links avoid relying on an automatic basket handoff. Testing
of the legacy bulk-cart endpoint returned an empty basket for single-product
and multi-product requests. The panel requires no shopper credentials and
displays the prices recorded in the documentation.

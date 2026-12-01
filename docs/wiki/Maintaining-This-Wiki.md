# Maintaining This Wiki

How this wiki is built, and how to change it.

| Time | Level | You need first |
| --- | --- | --- |
| 10 minutes to read | Novice | Nothing |

## Where the pages live

The pages live in the repository under `docs/wiki/`, as Markdown files. A workflow (`.github/workflows/wiki.yml`) publishes them to the GitHub wiki on every push to `main` that touches `docs/wiki/` or the workflow itself, and on manual dispatch.

That means the wiki is a mirror. **Never edit pages in the wiki editor** — the next push overwrites them. To change a page, edit the file in `docs/wiki/` and open a pull request.

## The workflow

`.github/workflows/wiki.yml` is self-contained — it calls no third-party reusable workflow. On each run it:

1. Checks out the repository.
2. Clones the wiki's git repository (`.wiki.git`) with `GITHUB_TOKEN`.
3. Syncs `docs/wiki/` into the clone with `rsync -a --delete --exclude='.git'`.
4. Commits as `github-actions[bot]` only when something changed, and pushes.

## First run

The wiki's git repository does not exist until the first page is created in the Wiki tab on GitHub. If the clone step fails, that is why: open the Wiki tab, create any first page, then re-run the workflow.

## Page furniture

Every content page has:

- A one-line purpose at the top.
- A Time | Level | You need first meta table.
- A closing **Next:** link, forming one chain: Home → The Reference Environment → Lab 00 → … → Lab 06 → Capstone → Roadmap → Maintaining This Wiki → Home.
- Lab pages link to the full lab README with a full GitHub URL — they teach purpose, concepts, checkpoints, and gotchas, and never duplicate the full steps.

The theme is the terminal/console palette — charcoal `#1A1A1A`, terminal green `#4ADE80`, bronze/amber `#C9A86A`, blue `#38BDF8` — expressed the only ways GitHub wikis allow: Mermaid `classDef` colors and shields.io badges. There is no custom CSS on a GitHub wiki.

## Checking your changes

Before opening a pull request that touches the wiki:

- Check that every internal link target exists — a link to a page that does not exist is a dead end in the wiki.
- Check that the **Next:** chain is unbroken: every content page's Next link points to the next page in the chain, and the chain ends back at Home.

**Next:** [Home](Home)

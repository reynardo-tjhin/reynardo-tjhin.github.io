---
title: CMS - Content Management System
slug: cms
date: 2026-12-18
categories:
- Miscellaneous
description: What's CMS?
comments: true
---

# Content Management System (CMS)

A portfolio website for someone who doesn't code: what a CMS is, and what Pages CMS, Astro, the GitHub repository and GitHub Pages each do.

<!-- more -->

## Motivation

Writing content? But don't want the hassle of developing an admin page to write content and the main page. Also, what if the writer is not a coder? The solution is to use a Content Management System. There are a couple of CMSes out there, e.g. [Pages CMS](https://pagescms.org/), WordPress (one of the most popular CMSes), Shopify, etc. A git-based CMS such as Pages CMS allows users/writers to write content and save it to the repository without any connection to a database (unless architected to). WordPress and Shopify, in contrast, do store their content in a database.

In my experience, I needed to create a portfolio website for my friend. She is not a coder, therefore I needed an interface for her to edit and write content. I used Pages CMS for this. Every time she creates a new project, she does not touch git at all: she fills in a form, and Pages CMS creates the markdown file in the repository and commits it for her.

## Tech Stack

* Pages CMS: the web interface for my friend to write content. It is configured with a `.pages.yml` file at the repository root (note the leading dot), and each branch has its own `.pages.yml`.
* Astro: the web framework for content-driven websites. It works at build time: markdown becomes HTML, while the CSS and JavaScript come from my components. By default it ships no JavaScript at all, unless I add interactive components.
* GitHub Repository: stores the code and the content. The content is just files, no database.
* GitHub Pages: serves the built files. GitHub Pages does not build Astro for me, so a GitHub Actions workflow ([`withastro/action`](https://github.com/withastro/action)) runs `astro build` and uploads the `dist/` folder as the Pages artifact.

## How it works

Each component has its own individual function:

1. Locally, `npm run dev` starts Astro's dev server. It needs no prior build and produces no output folder.
2. `npm run build` is the command that generates the static site into `dist/`.
3. Pushing the repository triggers the GitHub Actions workflow, which builds the site and uploads `dist/` to GitHub Pages.
4. GitHub Pages serves those HTML, CSS and image files. Nothing runs Astro in production: the browser only ever receives static files.

Astro's purpose is to build content-rich websites. Markdown does not become a page on its own, though:

* Content that repeats with the same shape (projects, blog posts) goes into a [content collection](https://docs.astro.build/en/guides/content-collections/). `src/content.config.ts` says where the files live, using the `glob()` loader, and what their frontmatter looks like; a dynamic route such as `src/pages/projects/[...id].astro` then turns every entry into a page with `getStaticPaths()` and `render()`.
* Pages CMS has two entry types for that content: `type: collection` points at a folder whose files share one shape, while `type: file` points at one specific markdown file with its own fields. I used `type: file` for the site identity, the homepage and the About page, so she could edit page copy and structured data (name, profile links, headline) and not just a folder of posts.
* Either way, a template in `src/pages/` is still required. Content is not routed automatically. See [Astro's project structure](https://docs.astro.build/en/basics/project-structure/) and [Pages](https://docs.astro.build/en/basics/astro-pages/).

The address also depends on the repository. A user site such as `username.github.io` is served at the root, so `astro.config.mjs` can stay empty, and that is what I did. Only a project site at `username.github.io/repository-name/` needs `site` and `base` set there; forgetting them there gives pages that load while their CSS and images 404.

## The contract between `.pages.yml` and `src/content.config.ts`

In Pages CMS, `.pages.yml` defines what content can be edited:

```yaml
content:
  # one specific file with its own fields
  - name: homepage
    label: Homepage
    type: file
    path: src/content/pages/homepage.md
    fields:
      - { name: headline, type: string, required: true }
      - { name: profileImage, type: image }

  # a folder of files that share one shape
  - name: projects
    label: Projects
    type: collection
    path: src/content/projects
    filename: '{primary}.md'
    fields:
      - { name: title, type: string, required: true }
      - { name: date, type: date, required: true }
      - { name: body, type: rich-text }
```

Three things have to match the Astro side:

* `path` must equal the loader's `base` in `src/content.config.ts`.
* The `filename` extension must be covered by the loader's `pattern`. `filename: '{primary}.md'` names a new file after its primary field, and because the loader is a glob, that filename is also the entry id that other fields refer to.
* Every field `name` must equal a frontmatter key.

The failure modes are graded rather than all fatal:

* A field declared in only one of the two files only half works: either the editor cannot set it, or the template cannot read it as `entry.data.<name>`.
* A key in the markdown that the schema does not declare is stripped silently. Nothing is logged and the build passes.
* The build only fails when the schema requires a key that the CMS did not write.
* `body` is not a schema key at all: it is the markdown below the closing `---`, and it arrives through `render()`.
* A CMS field type does not have to match the schema exactly; an `image` field can sit next to a `z.string()`.

## Notes for future me

* `.pages.yml` only describes files that already exist. It never changes how the site is built. See [How it works](https://pagescms.org/docs/how-it-works/).
* Every save is exactly one commit to the branch that is open in Pages CMS, with a default message such as `Update src/content/pages/site.md (via Pages CMS)`. Undoing content therefore means reverting a commit. By default (`settings.commit.identity: app`) my own commits show my GitHub account while an invited writer's commits show the GitHub App, so the two look different in the history.
* Drafts: I edited straight on `main`, and a push to `main` is a production deploy, so every save went live at the next build. Pages CMS keeps unsaved changes in the browser and lets me work on a review branch and merge it when it is ready, and that is what I would use next time.
* `settings.content.merge` defaults to `false`, meaning a save writes back only the fields I configured and silently removes every other key in that file. Turn it on with `merge: true` when my fields do not describe the whole file. See [Settings](https://pagescms.org/docs/configuration/settings/).
* Images: `media.input` is the folder the CMS commits into, and `media.output` is the URL prefix written into the frontmatter, so the image ends up as an ordinary URL string that I render with a plain `<img>`. `astro build` never checks that the referenced file exists, which means a wrong path builds clean and renders a broken image. Nothing is resized or optimised, and an uploaded filename keeps its spaces, so a file such as `my resume.pdf` needs `%20` in the link or a rename afterwards. The alternative is Astro's `image()` in the schema, where the path becomes relative to the post file instead of an absolute URL. See the [Pages CMS Astro guide](https://pagescms.org/docs/integrations/astro/). Images committed to git also count towards the [GitHub Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits), such as 1 GB per site.
* Writers do not need write access to my repository. People invited by email need no GitHub account and their commits go through the Pages CMS GitHub App; managers sign in with GitHub and do need write access.
* A project site is public on the free plan, and GitHub Pages has a soft limit of 100 GB of bandwidth per month.

## References

* [Pages CMS — How it works](https://pagescms.org/docs/how-it-works/)
* [Pages CMS — Quick start](https://pagescms.org/docs/quick-start/)
* [Pages CMS — Astro integration](https://pagescms.org/docs/integrations/astro/)
* [Pages CMS — Settings](https://pagescms.org/docs/configuration/settings/)
* [Astro — Project structure](https://docs.astro.build/en/basics/project-structure/)
* [Astro — Pages](https://docs.astro.build/en/basics/astro-pages/)
* [Astro — Content collections](https://docs.astro.build/en/guides/content-collections/)
* [Astro — Deploy your Astro Site to GitHub Pages](https://docs.astro.build/en/guides/deploy/github/)
* [`withastro/action`](https://github.com/withastro/action)
* [GitHub Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)

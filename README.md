# Rouben Malian Memorial Foundation — organization profile and GitHub defaults

Organization profile for the Rouben Malian Memorial Foundation, with the default issue forms and pull request template for every rmmf-org repository.

> Part of the Rouben Malian Memorial Foundation portfolio.

## Overview

The special `.github` repository of the [rmmf-org](https://github.com/rmmf-org) organization. GitHub reads it in two ways:

- `profile/README.md` is shown on the organization's page at https://github.com/rmmf-org. Edit it to change that page.
- Files under `.github/` are the **defaults** for every repository in the organization that has no files of its own: issue forms and the pull request template.

It is for anyone maintaining the Foundation's GitHub organization. The Foundation's website is [www.roubenmalianmemorial.org](https://www.roubenmalianmemorial.org).

## Features

- Organization profile: the Foundation's mission, flagship initiatives, how the work fits together, and contact addresses.
- Six default issue templates, each setting an organization issue type (Initiative > Epic > Feature / Task / Bug) and filing the issue under the `needs-triage` label:
  - **Bug** and **Work item** (type Task): Markdown templates that open with a "Status at a glance" table, then a plain-English summary, why it matters, what "done" looks like, the plan, risks and technical details last.
  - **Decision needed** (type Task): one question for a person, with the options and their cost, a recommendation, a deadline and a default.
  - **Feature request**, **Epic** and **Initiative**: issue forms (YAML).
- Issue chooser links (`config.yml`) to the security policy (how to report a security issue privately rather than in a public issue), the website and the contact page. Blank issues are turned off: start from a template, and use **Work item** for anything that fits nowhere else. GitHub still shows people with write access a "Blank issue" option, labeled "Maintainers only".
- Dependabot (`.github/dependabot.yml`) proposes newer versions of the actions the check pins by commit, and their security fixes, in a weekly pull request labeled `dependencies`.
- Default pull request template: an "In plain English" summary first, then what changes, why (`Closes #`), before and after, how it was checked (with pass, fail and skipped counts), risk and how to undo it, what the reviewer should look at, release notes, and technical details last.

## Tech stack

Markdown, Markdown issue templates and GitHub issue-form YAML, plus one small Python script that checks them and a lychee link check. No build or runtime.

## Repository structure

```
profile/README.md                           the organization profile shown on github.com/rmmf-org
.github/ISSUE_TEMPLATE/bug.md               Bug template (type Bug)
.github/ISSUE_TEMPLATE/work-item.md         Work item template (type Task)
.github/ISSUE_TEMPLATE/decision-needed.md   Decision needed template (type Task)
.github/ISSUE_TEMPLATE/feature.yml          Feature request form (type Feature)
.github/ISSUE_TEMPLATE/epic.yml             Epic form (type Epic)
.github/ISSUE_TEMPLATE/initiative.yml       Initiative form (type Initiative)
.github/ISSUE_TEMPLATE/config.yml           blank issues off; contact links
.github/pull_request_template.md            default pull request template
.github/dependabot.yml                      weekly pull requests for newer versions of the pinned actions
.github/workflows/check.yml                 checks the issue forms, templates and links on every pull request, on main and weekly
scripts/check_issue_templates.py            the check itself; test_check_issue_templates.py proves it catches mistakes
scripts/check.sh                            runs the check and its tests on any Mac or PC with Python 3
SECURITY.md                                 organization security policy (the default for every repository)
README.md                                   this file
.gitignore                                  keeps the check's .venv and __pycache__ folders out of git
```

## Getting started

Prerequisites: write access to `rmmf-org/.github` and the GitHub CLI (`gh`) or a browser.

```sh
gh repo clone rmmf-org/.github
cd .github
# edit profile/README.md or a file under .github/, then open a pull request
```

The "Check links, issue forms and templates" workflow runs on every pull request, because GitHub silently drops an invalid form from "New issue" in every repository. Its Links job checks every link in the Markdown and YAML files, those in HTML comments included, with lychee; it also runs every Monday, because a link can break without a change here. To run the same check and its tests yourself, with only Python 3 installed: `sh scripts/check.sh` (the first run sets up PyYAML in a private `.venv` folder). Preview Markdown in a pull request; to try an issue template, open "New issue" in any rmmf-org repository that has no forms of its own after the change is merged. No environment variables or secrets.

## Deployment

Changes take effect as soon as they reach the default branch `main`: the profile on https://github.com/rmmf-org updates immediately, and the default forms and template apply to every repository without its own. This repository must stay **public** for GitHub to show the profile README. A repository with its own `.github/ISSUE_TEMPLATE/` folder or pull request template uses those instead of these defaults.

## Project management

Organization-wide work, including this repository's, is tracked on the Portfolio · Rouben Malian Memorial Foundation project (visible to organization members).

- **Hierarchy:** Initiative > Epic > Feature / Task / Bug, using organization issue types and sub-issues. The Initiative and Epic this repository's work sits under are tracked in a private repository; members can find them in the organization's members-only profile.
- **Issue templates:** Bug, Work item, Decision needed, Feature request, Epic and Initiative, in this repository.
- **Labels:** `documentation`, `security`, `area:profile`, `area:templates`, plus the shared set (`blocked`, `needs-triage`, `needs-info`, `help wanted`, …).
- **Board fields:** Status (Backlog → Ready → In progress → In review → Done), Priority (P0–P3), Size (XS–XL), Iteration (two weeks), Start/Target date, Platform, Area.
- **Pull requests** say `Closes #n` (or `Closes rmmf-org/<repo>#n` across repos) so the issue closes on merge.

## Related repositories

The organization profile ([profile/README.md](profile/README.md)) lists every product and its repositories. The ones closest to this repository:

- `rmmf-org/roubenmalianmemorial-org` (private): the Foundation's website, live at [www.roubenmalianmemorial.org](https://www.roubenmalianmemorial.org) and [volunteer.roubenmalianmemorial.org](https://volunteer.roubenmalianmemorial.org), on Cloudflare Workers.
- `rmmf-org/roubenmalianmemorial-apex-redirect` (private): Worker that redirects the bare roubenmalianmemorial.org domain to www.
- `rmmf-org/.github-private` (private): the members-only organization profile.

## Security

Please do not report a vulnerability in a public issue. Email **support@roubenmalianmemorial.org** with "Security" in the subject line, or use the [contact page](https://www.roubenmalianmemorial.org/contact). The organization security policy, which applies to every repository here, is [SECURITY.md](SECURITY.md): supported versions, how to report, the 5-business-day response target and safe harbor.

## License / ownership

Proprietary — © Rouben Malian Memorial Foundation Inc. All rights reserved.

<!-- factory:current-work -->

## Current work

What Moraph Factory's agents are working on in this repository, refreshed automatically (2026-12-30). Each issue holds the detail.

Nothing is in progress right now.

<!-- /factory:current-work -->

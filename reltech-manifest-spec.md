# .reltech.yml Specification

**Version:** 3

A `.reltech.yml` file is an optional manifest that a repository can include at its root to participate more richly in the Relational Tech Network. Any public repo with the `relational-tech` GitHub topic is part of the network; the manifest lets you control how your project appears and what you hear about.

## Full Example

```yaml
# .reltech.yml
version: 2

project:
  name: "Sunset Commons Calendar"
  description: "Community event calendar for the Outer Sunset neighborhood"
  neighborhood: "Outer Sunset, San Francisco"
  builder: "Maria Chen"

lineage:
  remixed_from: "Community Calendar Kit"
  remixed_from_url: "https://studio.relationaltechproject.org/library?item=<id>"
  creator: "Jordan Park"
  note: "Remixed from the Studio library kit; translation flows added for Cantonese and Spanish."

tags:
  - community-calendar
  - events
  - neighborhood-info
  - multilingual

watch:
  branches: ["main"]
  signals: ["releases", "prs", "commits"]
  threshold: "minor"

preferences:
  summarize_commits: true
  summarize_readme: true
  public_link: true
  name_contributors: false
  contact: "maria@sunsetcommons.org"

interests:
  - community-calendar
  - event-aggregation
  - accessibility
  - translation

connect:
  reach: "maria@sunsetcommons.org"
  name: "Maria"
  about: "Happy to talk about translation flows and working with a senior center."
  open_to: ["questions", "remixes", "visits"]
```

## Fields

### `version` (required)

Integer. Currently `3`. Allows future spec changes without breaking existing manifests. Version 1 and 2 manifests remain fully supported: `lineage` was the v2 addition, `connect` and `place` are the v3 additions, and all three are optional.

### `project`

Describes the project. All fields are optional; if omitted, the watcher uses the repo name and GitHub description.

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Human-readable project name |
| `description` | string | What the project does, in a sentence or two |
| `neighborhood` | string | Where this project lives (city, neighborhood, region) |
| `builder` | string | Name of the primary builder or organization |

### `lineage`

Where this project came from. The network grows by remixing — naming your sources keeps the chain of credit unbroken and lets the network connect remixes back to their parents. The watcher shows lineage on the project directory and in the welcome entry when a project joins.

| Field | Type | Description |
|-------|------|-------------|
| `remixed_from` | string | Name of the tool or project this was remixed or forked from |
| `remixed_from_url` | string | Canonical link to the source — its RT Studio library page, repo, or site |
| `creator` | string | Who made the source. Name people only with their blessing. |
| `note` | string | Free-text lineage note, e.g. "Adapted from BuildIRL with permission" |

All fields are optional. Omit the whole block for original work.

### `tags`

List of strings. Topic tags that describe what this project is about. Used for matching with other projects' interests. Use short, lowercase, hyphenated tags.

Suggested tags (not exhaustive): `community-calendar`, `mutual-aid`, `events`, `neighborhood-info`, `civic-engagement`, `multilingual`, `accessibility`, `local-news`, `resource-directory`, `mapping`, `organizing`, `translation`, `communication`, `safety`, `food`, `housing`, `health`, `education`, `youth`, `elder-care`.

### `watch`

Controls what the watcher pays attention to.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `branches` | list of strings | `["main", "master"]` | Which branches to watch for commits |
| `signals` | list of strings | `["releases", "prs", "commits"]` | What types of changes to look for. Options: `releases`, `prs`, `commits`, `readme-changes` |
| `threshold` | string | `"minor"` | Minimum significance. `patch` = surface everything. `minor` = skip single-file commits (default). `major` = only releases and explicitly highlighted items. |

**Solo developers and AI-assisted workflows:** The default signals include `commits` because many builders (especially solo developers and those using tools like Lovable or Claude Code) commit directly to main without PRs or formal releases. The watcher automatically groups related commits into logical changes, so a day's work appears as one feed entry rather than fifteen individual commits. If your project uses a PR-based workflow and you don't want direct commits surfaced, set `signals: ["releases", "prs"]`.

Setting `watch` to the string `"none"` (instead of an object) will keep the project in the directory but stop generating feed entries.

### `preferences`

Privacy and display preferences. All default to conservative values.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `summarize_commits` | boolean | `true` | Can the watcher read and summarize commit messages? |
| `summarize_readme` | boolean | `true` | Can the watcher read and summarize the README? |
| `public_link` | boolean | `true` | Can the watcher link to the repo publicly? |
| `name_contributors` | boolean | `false` | Can the watcher mention individual contributor names? |
| `contact` | string | none | Email or URL for the watcher maintainers to reach you |

### `interests`

List of strings. Tags describing what you want to hear about from other projects. When another project ships a change that matches your interests, it will be flagged as a potential connection.

Use the same tag vocabulary as the `tags` field.

### `connect`

How other builders can reach you. **This block is the opt-in.** Without it, the network never presents you as someone to contact: the watcher does not take a contact from commits, profiles, or `preferences.contact` for this purpose.

| Field | Type | Description |
|-------|------|-------------|
| `reach` | string, required | An email address or an `http(s)` URL (a contact form, a profile, a group chat invite). A block without a usable `reach` is ignored whole. |
| `name` | string | Who they will be writing to. A first name or a group is fine. |
| `about` | string | What you are glad to hear about, in a sentence. It tells people why to write, and why not to. |
| `open_to` | list of strings | Short words for the kinds of contact you welcome, e.g. `questions`, `remixes`, `collaborating`, `visits`. |

What happens with it:

- Your project page on updates.relationaltechproject.org shows "Open to hearing from other builders" with your `reach`.
- The directory at `https://updates.relationaltechproject.org/projects.json` carries the block, so tools can answer "who else is building this, or near here?". The Relational Tech MCP server reads it for exactly that.
- Nothing is sent to you by the network, and nothing relays messages. Someone who finds you writes to you directly, the way you asked.

This file is in a public repo, so whatever you put in `reach` is public. Use an address or a link you are happy to see on a web page. To stop being listed, delete the block: the next scan (twice a day) removes it everywhere.

### `place`

Where the project lives, for a public map of place-based software. Relational Builder writes this block when a builder chooses to list a project on the map.

| Field | Type | Description |
|-------|------|-------------|
| `label` | string | The place's name, e.g. "Outer Sunset, San Francisco" |
| `lat`, `lng` | numbers | A point for the place. Round it to the neighborhood; never a home address. |
| `precision` | string | How exact the point is meant to be (`neighborhood`, `city`, ...) |

The watcher keeps the label and the point (rounded to four decimals) and carries them in `projects.json`. Other keys in the block, such as a catchment, are read from the repo's own `place.json` by tools that draw maps.

## Joining the Network

1. Add the `relational-tech` topic to your GitHub repository
2. (Optional) Add a `.reltech.yml` file to your repo root
3. The watcher will discover your project on its next scan

## Leaving the Network

Remove the `relational-tech` topic from your repo. The watcher stops watching immediately on its next scan. To stay in the directory but stop generating feed entries, set `watch: "none"` in your manifest.

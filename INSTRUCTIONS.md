# Project Instructions

General rules for code, markdown, and documentation written by AI in this project.

---

## Code

### Comments

- Use single-line comments only, unless a comment is 2-3+ lines — then use a docstring/block comment
- Write comments only when the code is not obvious to someone with basic knowledge of the language
- If a block needs explaining — explain it briefly; don't over-describe

### Naming & style

- No self-praising names — no `Advanced`, `Ultimate`, `Professional`, `Expert`, `Smart`, `Intelligent`, etc. in class, function, variable, or constant names
- No "Modern", "intuitive", "polished", "seamless" in package names, descriptions, or identifiers unless there's a specific reason (e.g. marketing)
- Use abbreviations and short words where it reads naturally
- Use standard libraries, well-known packages, tools, and frameworks — don't reinvent the wheel unless there's no other way

### General

- No unused imports, dependencies, or dead code
- No overly technical terms when simpler ones work
- Code should be readable to other developers without a tour; middle-level language features are fine when appropriate
- Don't write explanations about what code does outside code blocks

---

## Markdown files

Follow standard markdown linting rules (markdownlint):

- Headings increment by one level at a time (MD001)
- Consistent heading style (MD003)
- Consistent unordered list style (MD004, MD007)
- No trailing spaces (MD009), no hard tabs (MD010)
- No multiple consecutive blank lines (MD012)
- No reversed link syntax (MD011), no bare URLs (MD034), no empty links (MD042)
- Fenced code blocks surrounded by blank lines (MD031) and have a language specified (MD040)
- Lists surrounded by blank lines (MD032)
- No inline HTML (MD033) unless necessary
- Single top-level heading per file (MD025)
- No trailing punctuation in headings (MD026)
- Images must have alt text (MD045)
- Files end with a single newline (MD047)
- Tables surrounded by blank lines (MD058), consistent pipe style (MD055), correct column count (MD056)
- Proper capitalization of proper names (MD044)

The file must be readable and make sense to humans, not just pass a linter.

---

## README and documentation

### Main rule

Don't praise the project, code, or yourself. Describe what it does and how to use it.

### Tone

- Natural, conversational — like explaining to a developer, not writing a spec
- Short sentences, no walls of text
- No emojis, no excessive exclamation marks
- No "just" or "simply" before instructions
- No redundant phrases like "This project is built with..."

### Avoid these words and phrases

`Modern`, `intuitive`, `polished`, `seamless`, `instant`, `robust`, `scalable`, `high performance`,
`lightweight` (unless in a general factual context like "LuminFM is a fast, lightweight file manager"),
`easy to use`, `user-friendly`, `powerful features`, `out of the box`, `state of the art`,
`cutting edge`, `industry standard`, `next-generation`, `best-in-class`, `world-class`,
`game-changer`, `revolutionary`, `innovative`, `versatile`, `flexible`, `customizable`,
`seamless experience`, `that makes your workflow easier`, `that enhances productivity`,
`that simplifies complex tasks`, `that redefines excellence` — and similar marketing copy

### Structure

1. Title with badges (release, license, versions, platforms, latest commit, etc.)
2. One-sentence tagline
3. One paragraph: what it is and why you'd use it
4. `## Getting Started` — download link and setup commands
5. `## Features` — main features in plain language (see below)
6. `## Requirements` — if needed; link to requirements file if one exists
7. `## License` — link to LICENSE file

Don't add project structure, implementation details, or contribution guidelines unless asked. If developer info is needed, add it separately under `## Build` or `## Contributing`.

### Headings

- Use `##` for main sections
- Avoid `###` unless a critical subsection is needed
- Keep total heading count low (5–7)

### Features section

Write features as a short list with this pattern:

```markdown
## Features

- Feature name: Short description of what it does.
```

Don't state obvious things (e.g. "You can open files" in a file manager). Write only features that
are notable or non-obvious. Keep descriptions short — don't explain why a feature is good, just
what it does.

Bad:

```markdown
- Tabbed browsing: Work with multiple folders at once without opening new windows
- Themes: Light and dark modes that persist across sessions
```

Good:

```markdown
- Tabbed browsing: Work with multiple folders at once
- Themes: Light and dark themes support
```

### Code blocks

- Always specify the language
- Keep examples short and runnable
- Show only what's necessary

### Links

Use `[Release Downloads](url)` format. You can link to releases, the LICENSE file, a website if
there is one, etc.

---

## Typography

Use standard keyboard characters where possible. Avoid special Unicode symbols unless there's
no alternative.

| Instead of | Use |
|------------|-----|
| `—` (em dash) | `-` (preffered) or `--` |
| `–` (en dash) | `-` |
| `«»` or `""` (curly/guillemet quotes) | `"` |
| `''` (curly single quotes) | `'` |
| `→`, `←`, `↑`, `↓` (arrows) | `->`, `<-`, `^`, or plain words |
| `…` (ellipsis) | `...` |
| `×` (multiplication sign) | `x` |
| `•` (bullet) | `-` in markdown lists |

This applies to code, markdown, docs, and comments. Exception: if a symbol is part of an
actual string value, a UI label, or has semantic meaning in context — use whatever is correct.

## Dots

- Do not add periods at the end of docstrings or comments unless required by the language, tooling, or style guide used by the project
- In this project, comments and docstrings are typically written without trailing periods

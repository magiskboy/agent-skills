# agent-skills

Personal [Agent Skills](https://agentskills.io) distilled from real software
engineering, DevOps/SRE, and knowledge-work experience — reusable instructions
that teach an AI agent how to handle specific workflows, conventions, and
domains.

Each skill is a self-contained directory under [`skills/`](skills/) with a
`SKILL.md` entry point (plus `references/` and `assets/` where needed). The agent
reads a skill when a task matches its description, then follows the linked
references and assets on demand.

## Install

Uses the [skills.sh](https://skills.sh) CLI (`npx skills`, requires Node ≥ 22.20).

Install **all** skills in one go:

```bash
npx skills add magiskboy/agent-skills --all
```

Preview what's in the repo without installing:

```bash
npx skills add magiskboy/agent-skills --list
```

Install a single skill (or a few):

```bash
npx skills add magiskboy/agent-skills --skill dockerfile-builder
```

## Skills

| Skill | Description |
|-------|-------------|
| [research](skills/research/) | Research and knowledge-building methodology — source discovery, deep understanding, note distillation, knowledge graphs, claim challenge, and vault curation. |
| [report-builder](skills/report-builder/) | Build polished reports in Markdown or HTML — slides, charts, tables, diagrams, maps, math, and more via routed client libraries. |
| [tauri-apps-development](skills/tauri-apps-development/) | Conventions and workflows for Tauri v2 desktop apps (React + TypeScript frontend, Rust backend) — IPC, state, SQLite, capabilities, testing, and release. |
| [dockerfile-builder](skills/dockerfile-builder/) | Production-ready multi-stage Dockerfiles for Python (uv), Vite React, Next.js, and Python+Vite bundled monorepos — nginx SPA hosting, OCI labels, image-size optimization. |
| [python](skills/python/) | Python conventions for style, performance, design, tooling, and libraries — PEP 8, Ruff, mypy, uv, and recommended stacks for machine learning and web APIs. |
| [rust](skills/rust/) | Effective Rust conventions for style, safety, errors, performance, async, and tooling — plus per-project-type references for web APIs, WebAssembly, games, and CLI tools. |

## Repository layout

```
skills/
  <skill-name>/
    SKILL.md            index: frontmatter (name, description) + body
    references/*.md     detailed material, loaded on demand
    assets/             templates and example sources to copy from
```

`skills.sh` discovers every `skills/<name>/SKILL.md` automatically — no manifest
or build step required.

## Add a new skill

1. Create `skills/<skill-name>/` (lowercase, hyphenated).
2. Add `SKILL.md` with YAML frontmatter (`name`, `description`) and a concise,
   index-style body. Keep `description` specific enough that the agent knows
   **when** to apply the skill.
3. Put detailed material in `references/` and reusable files in `assets/`.
4. Verify discovery: `npx skills add . --list` from the repo root.

## License

Unless noted otherwise in a skill's frontmatter, skills in this repository are
released under the [MIT License](https://opensource.org/licenses/MIT).

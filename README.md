# Roblox Dev Skills

English · [日本語](./README.ja.md)

A catalog of Agent Skills for Roblox development covering two areas: designing and building 3D objects and maps in Roblox Studio via MCP, and calling Roblox Open Cloud REST APIs with credential isolation.

## Install

```bash
npx skills add ohzw/roblox-dev-skills
```

To list available skills without installing or install a single skill:

```bash
npx skills add ohzw/roblox-dev-skills --list
npx skills add ohzw/roblox-dev-skills --skill roblox-open-cloud
```

## Public Skills

| Skill | What it does | Requirements |
| --- | --- | --- |
| [`roblox-design-consultant`](./skills/roblox-design-consultant/SKILL.md) | Turns vague or abstract ideas into a structured Design Brief covering style, scale, materials, and components. Does not write Lua or modify Studio. | None |
| [`building-3d-objects`](./skills/building-3d-objects/SKILL.md) | Builds and verifies props, furniture, vehicles, and room interiors that fit in a single `Model` using a 4-phase workflow, CSG patterns, and a post-build validation script. Also handles sequential variant sets. | Roblox Studio MCP |
| [`building-maps`](./skills/building-maps/SKILL.md) | Plans and builds multi-zone maps, arenas, and lobbies using a 6-phase workflow with origin-relative coordinates, folder hierarchy, landmarks, `Lighting`/`Atmosphere`, `SpawnLocation` setup, and post-build validation. | Roblox Studio MCP |
| [`roblox-open-cloud`](./skills/roblox-open-cloud/SKILL.md) | Resolves operations against Roblox's live official OpenAPI document and sends authenticated REST API requests through a credential-isolating helper. | Python 3, Open Cloud API key |

## How the Skills Work Together

- Starting from a rough idea: Use `roblox-design-consultant` first to settle style, scale, and components in a short dialogue, then pass its Design Brief to `building-3d-objects` to build and verify the object in Studio.
- Building directly in Studio: Use `building-3d-objects` when the output fits in a single `Model`, and `building-maps` when the layout spans multiple zones. Both skills account for stateless `mcp__roblox__run_code` execution by re-acquiring instance references and validating the built result.
- Automating or querying Open Cloud: Use `roblox-open-cloud` for Data Stores, Memory Stores, Messaging, universes, places, assets, Creator Store, and other `apis.roblox.com` endpoints. It verifies paths, schemas, and scopes before calling the API.

## Prerequisites and Setup

Installing the skills does not configure Roblox Studio MCP or Open Cloud credentials.

### Roblox Studio MCP

Required for `building-3d-objects` and `building-maps`.

- Connect your agent to Roblox Studio MCP so it can execute Luau via `mcp__roblox__run_code`.
- See [`.mcp.json`](./.mcp.json) and [`opencode.json`](./opencode.json) for local macOS configuration examples.

### Roblox Open Cloud

Required for `roblox-open-cloud`.

- Install Python 3 and allow HTTPS access to `create.roblox.com` and `apis.roblox.com`.
- Set `ROBLOX_OPEN_CLOUD_API_KEY` in the agent's environment or in a git-ignored `.env` file in your working directory.
- Do not paste the API key into chat or command arguments. The bundled `open_cloud_request.py` helper reads the key directly and redacts it from output.
- Mutating requests are validated and printed as a plan first; they are not sent unless `--apply` is supplied.

## Repository Contents

- `skills/`: The four public skills listed above, plus two internal skills marked `metadata.internal: true` and excluded from default installs:
  - [`roblox-build-retrospective`](./skills/roblox-build-retrospective/SKILL.md): Maintainer workflow for analyzing Studio build sessions and feeding learnings back into `building-3d-objects`.
  - [`roblox-ui-mastery`](./skills/roblox-ui-mastery/SKILL.md): React-Lua UI engineering guidelines tied to a project-specific stack.
- `.claude/` and `.opencode/`: Local subagent definitions and rules used to develop and A/B-test the modeling skills in this repository. See [`CLAUDE.md`](./CLAUDE.md) for the evaluation workflow.
- `reports/`: Research notes on AI primitive modeling and CSG limitations and countermeasures.

## License

[MIT](./LICENSE)

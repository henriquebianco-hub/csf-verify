# Map schema - card types, fields and statuses

## Types

- **object** (a noun): a model, file kind or artifact. Copied from `_templates/object.md`. Lives in
  `objects/<cluster>/`.
- **process** (a verb): a movement that actually runs. Copied from `_templates/process.md`. Lives
  in `processes/`; `consumes:` and `produces:` list the object cards it reads and writes.

## Frontmatter

| Field | Values |
|---|---|
| `type` | `object` or `process` |
| `cluster` | objects only: `rules`, `inputs`, `outputs`, `ai`, `examples` |
| `consumes`, `produces` | processes only: relative paths to object cards |
| `universe` | `live`, `leftover`, `ghost` (see [CONTEXT.md](../CONTEXT.md#live-leftover-ghost)) |
| `status` | `stub`, `verified`, `stale` |
| `verified` | date checked, `YYYY-MM-DD`; required with `status: verified` |
| `commit` | the commit the citations were checked at; required with `status: verified` |
| `entity` | path of the file that owns the noun |
| `description` | one line, shown in the cluster's `_index.md` |

## Naming

Cards are kebab-case slugs named for the noun as a reviewer would say it (`findings-report.md`),
not for the Python class. Citations are repository paths from the root, `path:line`.

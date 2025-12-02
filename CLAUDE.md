# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Purpose

This repository provides Claude Skills and MCP tools for personal productivity system automation. It combines auto-loading Skills for workflow guidance with functional MCP tools for system integration.

## Skills Integration

Claude automatically loads relevant Skills when working with productivity tasks:
- **`.claude/skills/things3-productivity/`** - Things3 task management workflows and organization
- **`.claude/skills/notion-workflows/`** - Notion workspace organization and automation patterns
- **`.claude/skills/productivity-integration/`** - Cross-system integration workflows
- **`.claude/skills/inbox-processing/`** - Personal inbox processing (gitignored, use `inbox-processing.example/` as template)

## Key Reference Files

Personal context is maintained in:
- `personal_preferences.md` - General interaction preferences (gitignored)
- `private-prefs/personal-taxonomy.json` - Personal work areas, tags, and organizational patterns (gitignored)

**Note**: Some files and skills are gitignored as they contain personal workflow patterns:
- `private-prefs/` - Personal taxonomy and preferences
- `.claude/skills/inbox-processing/` - Personal inbox processing workflows
- `personal_preferences.md` - Interaction preferences
- `RESTRUCTURE_*.md` - Historical tracking notes

These files exist locally but won't appear in the public repository. Example versions are provided where applicable (e.g., `inbox-processing.example/`).

## Skills Updates

After completing workflows that reveal new patterns, suggest updates to the relevant SKILL.md files. Keep additions focused and actionable - Skills should provide clear workflow guidance rather than general documentation.

## MCP Tools Integration

**CRITICAL**: Before using ANY Things3 MCP tools (read_tasks, search_tasks, create_task, edit_task, etc.), you MUST first load the `things3-productivity` skill using `Skill(things3-productivity)`. This skill contains essential query strategies, tag inheritance rules, and organizational patterns required for correct tool usage.

The `tooling/` directory provides functional MCP tools that work alongside Skills:
- **`read_tasks`** - Read Things3 tasks with flexible filtering
- **`search_tasks`** - Fast SQLite search across task titles and notes
- **`create_task`** - Create new Things3 tasks via AppleScript
- **`edit_task`** - Edit existing Things3 tasks via AppleScript
- **`migrate_inbox_to_notion`** - Transfer Things3 inbox items to Notion blocks
- Plus many others (see README.md for complete list)

**Personal Preferences Integration**: Tools automatically load `private-prefs/personal-taxonomy.json` to identify work tags and areas. Without preferences, they use sensible defaults.

## Complex Task Management

### Default Approach
Skills provide workflow guidance while MCP tools handle system integration. Use tools directly for speed, referencing Skills for patterns and best practices.

### When Tool Calls Get Large
If tool call inputs/outputs exceed ~10,000 characters or you see "Large MCP response" warnings, use the temp folder approach:

1. Create `temp/` folder (gitignored) for current task only
2. Cache large Notion responses, operation plans, and ID mappings
3. Break complex operations into incremental steps
4. Reference cached data instead of re-fetching

### Temp Folder Structure (when needed)
```
temp/
├── current_task.md           # Current operation state & plan
├── database_schema.md        # Cached notion-fetch database results
├── search_results.md         # Large notion-search outputs
├── page_contents.md          # notion-fetch page results
└── id_mappings.txt          # Track URLs/IDs safely
```

Delete temp folder contents after task completion.

## Cost-Effective Notion Operations

### Database Queries Warning
When user provides a database URL for operations involving multiple pages:

**WARN USER:** "This will be an expensive operation requiring many API calls. Consider instead:"
1. Create a filtered view in Notion showing only the pages you need
2. Copy the page IDs/URLs from that view
3. Paste those specific IDs here for targeted operations

**Use expensive database-wide operations only when:**
- User explicitly confirms after warning
- No reasonable alternative exists
- Task requires comprehensive database analysis
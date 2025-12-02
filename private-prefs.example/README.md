# Private Personal Preferences (Example)

This directory structure shows how to organize your personal preferences for the productivity automation tools.

## Setup Instructions

1. Copy this entire directory to `private-prefs/`:
   ```bash
   cp -r private-prefs.example/ private-prefs/
   ```

2. Edit `personal-taxonomy.json` with your personal information:
   - Update `work_tag` with your actual work tag
   - Update `work_areas` with your actual work areas
   - Update `default_migration_block_id` with your Notion block ID
   - Adjust preferences to match your workflow

3. (Optional) Initialize as a git repository to version control your personal preferences:
   ```bash
   cd private-prefs
   git init
   git add .
   git commit -m "Initial personal preferences"
   ```

## Files

- **`personal-taxonomy.json`**: Personal Things3 organization patterns, work tags, priority systems, and Notion preferences
- **`things3-taxonomy.md`**: Conceptual documentation about Things3 structure (reference only)
- **`.env`**: (if needed) Personal environment configuration

## Privacy

The main project's `.gitignore` excludes the `private-prefs/` directory, so your personal information stays private. If you initialize it as its own git repository (step 3), you can version control your preferences separately in a private remote.

## Integration with Tools

MCP tools automatically read and inject context from `personal-taxonomy.json` when relevant, so you don't need to manually specify personal tags, areas, or patterns in tool calls.

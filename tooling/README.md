# Things3 + Notion MCP Server

A Model Context Protocol (MCP) server that provides Claude Code with tools for integrating Things3 and Notion workflows.

## Status

### ✅ Working Tools
- **`migrate_inbox_to_notion`**: Migrate Things3 inbox items to Notion blocks with AppleScript cleanup
- **`read_tasks`**: Unified Things3 task reading with flexible filtering
- **`create_task`**: Create new Things3 tasks using AppleScript
- **`edit_task`**: Edit existing Things3 tasks using AppleScript

## Personal Taxonomy Integration

This server automatically reads personal organization patterns from `../private-prefs/personal-taxonomy.json` (private repository). This includes:

- Work tags and areas
- Priority level definitions
- Today view philosophy
- Common usage patterns

Tools automatically inject this context, so personal preferences don't need to be specified manually in each tool call.

## Installation & Setup

### 1. Install Dependencies

**Python dependencies:**
```bash
cd tooling
pip install -r requirements.txt
```

**Node.js dependencies:**
```bash
cd mcp-server
npm install
```

### 2. Environment Configuration

```bash
cp .env.example .env
# Edit .env with your Notion integration token
```

Get a Notion token from: https://www.notion.so/profile/integrations

### 3. Add to Claude Code

```bash
claude mcp add-json things3-notion '{"type": "stdio", "command": "node", "args": ["/absolute/path/to/notion_things3_agent_tooling/tooling/mcp-server/server.js"]}'
```

**Note:** You don't need to manually run the server - Claude Code will automatically start and manage the MCP server process when needed. The server runs as a subprocess and communicates via stdio.

## Available Tools

### migrate_inbox_to_notion

Migrate Things3 inbox items to a Notion block.

**Parameters:**
- `block_id` (required): Notion block ID (32-character hash)
- `include_titled` (optional): Include items with titles (default: false)

**Usage:**
- Processes empty-title items (quick capture notes)
- Processes items tagged with 'migrate to notion'
- Creates toggle blocks in Notion with the content
- Deletes migrated items from Things3

### read_tasks

Read Things3 tasks with flexible filtering.

**Parameters:**
- `when`: Filter by scheduling ("today", "tomorrow", "inbox", "anytime", "someday", "YYYY-MM-DD")
- `tags`: List of tags (task must have ALL specified tags)
- `area`: Filter by area title
- `project`: Filter by project title
- `title_contains`: Search in task titles (case-insensitive)
- `min_priority`/`max_priority`: Priority range (1-9)
- `status`: Task status ("incomplete", "completed", "canceled")
- `limit`: Maximum number of results
- `include_notes`: Include task notes in output

**Examples:**
```json
// Today's tasks
{"when": "today"}

// Work tasks (uses personal work tags from taxonomy)
{"tags": ["your_work_tag"]}

// High priority work tasks due today
{"when": "today", "tags": ["your_work_tag"], "min_priority": 7}

// Search for migration tasks
{"title_contains": "migration"}

// Tasks in work area (uses personal work areas from taxonomy)
{"area": "your_work_area"}
```

### create_task

Create new Things3 tasks using AppleScript.

**Parameters:**
- `title` (required): Task title
- `notes`: Task notes
- `when`: List-based scheduling ("today", "tomorrow", "someday", "anytime")
- `tags`: List of tags to apply (creates tags if they don't exist)
- `area`: Area to place task in
- `project`: Project to place task in

**Examples:**
```json
// Simple task
{"title": "Buy groceries"}

// Scheduled task with tags
{"title": "Meeting prep", "when": "today", "tags": ["work", "7"]}

// Task in specific project
{"title": "Review document", "project": "Product Launch", "notes": "Check all sections"}
```

### edit_task

Edit existing Things3 tasks using AppleScript.

**Parameters:**
- `task_uuid` (required): UUID of task to edit
- `title`: New task title
- `notes`: New task notes
- `when`: Move between lists ("today", "someday", "anytime", "none")
- `tags`: New tags (replaces existing)
- `area`: Move to this area
- `project`: Move to this project
- `status`: Change status ("complete", "incomplete", "cancel", "delete")

**Examples:**
```json
// Move task to today
{"task_uuid": "ABC123...", "when": "today"}

// Update title and add priority tag
{"task_uuid": "ABC123...", "title": "Updated title", "tags": ["work", "8"]}

// Mark task complete
{"task_uuid": "ABC123...", "status": "complete"}

// Delete task (moves to trash)
{"task_uuid": "ABC123...", "status": "delete"}
```

## Testing & Usage

### Direct Script Testing

Test individual tools directly:

```bash
# Test task creation
python scripts/create_task.py "Test task" --when today --tags work --json

# Test task editing (use UUID from read_tasks or create_task)
python scripts/edit_task.py "YOUR_TASK_UUID" --when someday --json

# Test reading tasks
python scripts/read_tasks.py --when today --json

# Test inbox migration (needs real Notion block ID)
python scripts/migrate_inbox.py your_block_id_here --json
```

### AppleScript Implementation

Both create_task and edit_task use AppleScript automation via NSAppleScript, following these patterns:

**List-based scheduling:**
```applescript
tell application "Things3"
    move newToDo to list "Today"     # Schedule for today
    move newToDo to list "Someday"   # Schedule for someday
    move newToDo to list "Anytime"   # Make available anytime
end tell
```

**Task creation pattern:**
```applescript
tell application "Things3"
    set newToDo to make new to do with properties {name:"Task title"}
    set notes of newToDo to "Task notes"
    # Additional property setting...
end tell
```

**Tag handling:**
```applescript
# Create tag if it doesn't exist, then apply it
if not (exists tag "work") then make new tag with properties {name:"work"}
set tag of newToDo to tag "work"
```

## Development Notes

### Workflow Patterns

Common Claude Code workflows enabled by these tools:

1. **Inbox Processing**: Use `read_tasks` to see inbox items, then `migrate_inbox_to_notion` for notes
2. **Work Focus**: Use `read_tasks` with personal work tag filtering to see work tasks
3. **Daily Planning**: Use `read_tasks` with `when="today"` to see today's schedule
4. **Priority Management**: Use `min_priority` filtering to focus on important tasks

### MCP Server Testing

**Test MCP server startup:**

```bash
# Test server can start and load tools (Ctrl+C to exit)
cd mcp-server
npm start
```

**Check Claude Code integration:**

```bash
# List configured MCP servers
claude mcp list

# Test connection (should show your tools)
claude mcp test things3-notion
```

## Architecture

The MCP server uses a script-manifest pattern:
- `tools-manifest.json` defines tool schemas and script mappings
- `server.js` dynamically loads tools and executes Python scripts
- Each tool is a standalone Python script with CLI interface
- Results are returned as JSON for MCP protocol compatibility

This pattern makes it easy to add new tools by:
1. Creating a Python script with `--json` output
2. Adding tool definition to `tools-manifest.json`
3. No server code changes needed
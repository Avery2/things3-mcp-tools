# Things3 Conceptual Taxonomy

This document outlines the conceptual structure of Things3 as understood from the CLI implementation and UI views.

## Core Views (Literal UI Views)

Based on `things-cli` and Things3 UI, these are the primary organizational views:

### Task Views
- **`inbox`**: Shows inbox tasks - items not yet organized
- **`today`**: Shows today's tasks - items scheduled or manually added to Today view
- **`upcoming`**: Shows upcoming tasks - items with future start dates (sorted by date)
- **`anytime`**: Shows anytime tasks - items in "Anytime" start state
- **`someday`**: Shows someday tasks - items in "Someday" start state

### Completion Views
- **`completed`**: Shows completed tasks
- **`canceled`**: Shows canceled tasks
- **`trash`**: Shows trashed tasks
- **`logbook`**: Shows completed tasks (alias for completed)
- **`logtoday`**: Shows tasks completed today

### Organization Views
- **`areas`**: Shows all areas (top-level organizational containers)
- **`projects`**: Shows all projects (can be in areas or standalone)
- **`tags`**: Shows all tags ordered by usage
- **`deadlines`**: Shows tasks with due dates

### Meta Views
- **`todos`**: Shows all todos (excludes projects, areas, headings)
- **`all`**: Shows all tasks (includes everything)

## Data Structure

### Task Fields
Based on CLI implementation and API, key task fields include:

- **Identity**: `uuid`, `title`, `notes`, `type` (to-do, project, area, heading)
- **Status**: `status` (incomplete, completed, canceled)
- **Scheduling**:
  - `start_date`: When task is scheduled for (the "when" field in UI)
  - `deadline`: Due date
  - `start`: Current start state (Inbox, Anytime, Someday)
  - `today_index`: Indicates presence in Today view
- **Organization**:
  - `project`: Project UUID
  - `project_title`: Project name
  - `area`: Area UUID
  - `area_title`: Area name
  - `tags`: List of tag strings
- **Metadata**: `created`, `modified`, `stop_date`

### Hierarchy
```
Areas (top-level containers)
├── Projects (can be in areas or standalone)
│   ├── Headings (optional groupings within projects)
│   │   └── Tasks
│   └── Tasks
└── Tasks (direct area tasks)

Standalone Projects (no area)
├── Headings
│   └── Tasks
└── Tasks
```

## Key Concepts

### Start States
- **Inbox**: Newly created, not yet organized
- **Anytime**: Available to work on, no specific timing
- **Someday**: Maybe/later items, not currently actionable

### Today View Logic
Tasks appear in Today view when:
1. `start_date` is set to today's date (scheduled)
2. `deadline` is today (due today)
3. Manually added to Today view (has `today_index`)

### Filtering Patterns
The CLI supports filtering by:
- Project: `-p FILTER_PROJECT`
- Area: `-a FILTER_AREA`
- Tag: `-t FILTER_TAG`

## API Function Mapping

Each view corresponds to a `things.py` API function:

```python
import things as api

# Core views
api.inbox()      # Inbox tasks
api.today()      # Today's tasks
api.upcoming()   # Upcoming tasks (sorted by start_date)
api.anytime()    # Anytime tasks
api.someday()    # Someday tasks

# Completion states
api.completed()  # Completed tasks
api.canceled()   # Canceled tasks
api.trash()      # Trashed tasks
api.logbook()    # Completed tasks (alias)

# Organization
api.areas()      # All areas
api.projects()   # All projects
api.tags()       # All tags
api.deadlines()  # Tasks with deadlines

# Meta
api.todos()      # All todos
api.tasks()      # All tasks (alias for all)
```

## Common Usage Patterns

### Work Task Identification
- Filter by work tag: `tags` contains personal work tag
- Filter by work area: `area_title` matches personal work area
- Inherited tags: Tasks inherit tags from their area/project

### Priority Management
- Priority tags: Numeric tags (1-9) indicate importance
- Higher numbers = more important
- Used for Today view cleanup decisions

### Time-based Views
- **Today**: `api.today()` - Current focus
- **Upcoming**: `api.upcoming()` - Future scheduled items
- **Deadlines**: `api.deadlines()` - Items with due dates
- **Anytime**: `api.anytime()` - Available when time permits

This taxonomy provides the foundation for building tools that respect Things3's conceptual organization and match user mental models from the UI.
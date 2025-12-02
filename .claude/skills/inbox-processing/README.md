# Inbox Processing Skill

Comprehensive workflow for processing large Things3 inboxes (400+ items) using file-based multi-step analysis, confidence-based matching, and intelligent automation.

## Purpose

This skill helps you efficiently process large backlogs of inbox items by:

- **Organizing tasks** by matching them to existing areas and projects
- **Identifying reference items** that should migrate to Notion or become new projects
- **Learning patterns** to improve your personal taxonomy over time
- **Reducing decision fatigue** through confidence-based automation

## When to Use

Use this skill when:
- Your Things3 inbox has 100+ items
- You need systematic organization of a large backlog
- You want to identify patterns in how you organize work
- You're ready to process inbox items in batches

## Key Features

### 🎯 LLM-Driven Matching
Uses semantic understanding to match tasks to areas/projects rather than hard-coded rules. Claude analyzes task content, context, and your organizational patterns to make intelligent suggestions.

### 📊 Confidence-Based Automation
- **High confidence (90-100%)**: Auto-apply with batch approval
- **Medium confidence (70-89%)**: Ask user in batches
- **Low confidence (<70%)**: Keep in inbox or ask individually

### 📝 Reference Item Detection
Identifies items that aren't actionable tasks:
- Empty-title notes (quick capture)
- Tagged "migrate to notion"
- Meeting notes and ideas
- URL bookmarks and research

Suggests appropriate actions: migrate to Notion, create project, convert to task, or delete.

### 🧠 Self-Improving System
After processing, proposes updates to `personal-taxonomy.json` based on discovered patterns. Requires your approval before making changes.

## How It Works

The skill follows a **14-step process** organized into 5 phases:

1. **Initialize & Analyze** - Load inbox, areas, projects, and personal taxonomy
2. **Categorize & Match** - Use LLM to match tasks with confidence scores
3. **User Interaction** - Batch approval for high-confidence, ask about ambiguous cases
4. **Execute** - Apply approved changes incrementally with progress tracking
5. **Learn & Cleanup** - Propose taxonomy updates, clean up temp files

All analysis is cached in `temp/inbox-processing/` for large operations, allowing you to pause and resume.

## Quick Start

Simply tell Claude:

```
Use the inbox-processing skill to help organize my inbox
```

Claude will:
1. Check your inbox count (threshold: 100+ items recommended)
2. Create temp folder for caching
3. Load your areas, projects, and taxonomy
4. Begin batch processing with confidence-based suggestions
5. Ask for your input on ambiguous cases
6. Execute approved changes
7. Propose taxonomy updates for your review

## Integration

This skill works alongside:
- **things3-productivity** - Task management patterns and workflows
- **notion-workflows** - Workspace organization and migration patterns
- **productivity-integration** - Cross-system automation

Uses MCP tools: `read_tasks`, `edit_task`, `list_areas`, `list_projects`, `migrate_inbox_to_notion`

## Success Metrics

- **Efficiency**: 60-70% auto-apply rate for high-confidence matches
- **Accuracy**: >90% precision for automated suggestions
- **User Experience**: <20 interaction points for 400 items (minimal decision fatigue)

---

For detailed workflow documentation, see `workflows.md`.
For complete implementation guidance, see `SKILL.md`.

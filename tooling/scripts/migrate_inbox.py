#!/usr/bin/env python3
"""
Migrate Things3 inbox items to a Notion block using pure AppleScript.

This script migrates Things3 inbox items to Notion, focusing on:
- Empty title items (quick capture notes)
- Items tagged with 'migrate to notion'
- Projects tagged with 'migrate to notion' (migrates all tasks within)
- Creates toggle blocks in Notion with the content
- Deletes migrated items from Things3 using AppleScript

Configuration:
- Default Notion block ID can be set in personal-taxonomy.json under "notion.default_migration_block_id"
- Project-specific block IDs can be mapped in personal-taxonomy.json under "notion.project_block_mappings"
"""

import os
import re
import sys
import json
import argparse
import subprocess
from enum import Enum
from dotenv import load_dotenv

from notion_client import Client

load_dotenv()


class BlockTypes(Enum):
    PARAGRAPH = "paragraph"
    BULLETED_LIST_ITEM = "bulleted_list_item"
    NUMBERED_LIST_ITEM = "numbered_list_item"
    TOGGLE = "toggle"
    TO_DO = "to_do"
    QUOTE = "quote"
    CALLOUT = "callout"
    SYNCED_BLOCK = "synced_block"
    TEMPLATE = "template"
    COLUMN = "column"
    CHILD_PAGE = "child_page"
    CHILD_DATABASE = "child_database"
    TABLE = "table"


def create_heading(content, level=1):
    """Create a Notion heading block."""
    level = min(level, 3)
    return {
        "object": 'block',
        "type": f"heading_{level}",
        f"heading_{level}": {
            "rich_text": [
                {
                    "type": 'text',
                    "text": {
                        "content": content,
                    },
                },
            ],
        },
    }


def create_toggle_block(title='', children=[]):
    """Create a Notion toggle block."""
    return {
        "object": 'block',
        "type": 'toggle',
        "has_children": True,
        "toggle": {
            "rich_text": [{
                "type": "text",
                "text": {
                    "content": title,
                },
            }],
            "color": "default",
            "children": children
        },
    }


def create_paragraph(content):
    """Create a Notion paragraph block."""
    return {
        "object": 'block',
        "type": 'paragraph',
        "paragraph": {
            "rich_text": [
                {
                    "type": 'text',
                    "text": {
                        "content": content,
                        "link": None
                    },
                },
            ],
        },
    }


def parse_markdown_to_arr(md):
    """Parse markdown string into array of lines."""
    return [x for x in md.split("\n") if x]


def string_is_header(line):
    """Check if a line is a markdown header."""
    if line:
        return line[0] == "#"
    return False


def obj_is_header(obj):
    """Check if a Notion object is a header."""
    if 'type' in obj:
        return "heading" in obj['type']
    return False


def parse_arr_to_obj(arr):
    """Parse array of markdown lines to Notion blocks."""
    btype = []
    for a in arr:
        if string_is_header(a):
            btype.append(f"h{a[:3].count('#')}")
        else:
            btype.append("p")

    obj_ = []
    for c, t in zip(arr, btype):
        if t[0] == "h":
            obj_.append(create_heading(c, int(t[1])))
        else:
            obj_.append(create_paragraph(c))
    return obj_


def obj_from_md(md):
    """Convert markdown string to Notion blocks."""
    pmd = parse_markdown_to_arr(md)
    return parse_arr_to_obj(pmd)


def load_taxonomy_config():
    """
    Load configuration from personal-taxonomy.json.

    Returns:
        dict: Configuration including default_migration_block_id and project_block_mappings
    """
    # Try to find personal-taxonomy.json
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '../../private-prefs/personal-taxonomy.json'),
        os.path.expanduser('~/Documents/20-29 Code/20 repos/notion_things3_agent_tooling/private-prefs/personal-taxonomy.json'),
    ]

    for path in possible_paths:
        if os.path.exists(path):
            try:
                with open(path, 'r') as f:
                    config = json.load(f)
                    return config.get('notion', {})
            except Exception as e:
                print(f"Warning: Could not load taxonomy config: {e}")
                return {}

    return {}


def get_projects_with_tag(tag_name):
    """
    Get all projects that have a specific tag using AppleScript.

    Args:
        tag_name: Name of the tag to search for

    Returns:
        list: List of projects with uuid, name, and tags
    """
    script_source = '''
    tell application "Things3"
        set allProjects to projects
        set output to ""

        repeat with aProject in allProjects
            set projectTags to tag names of aProject
            if projectTags contains "''' + tag_name + '''" then
                set projectId to id of aProject
                set projectName to name of aProject

                -- Output tab-separated values
                set output to output & projectId & tab & projectName & tab & projectTags & linefeed
            end if
        end repeat

        return output
    end tell
    '''

    try:
        result = subprocess.run(
            ['osascript', '-e', script_source],
            capture_output=True,
            text=True,
            timeout=30
        )

        if result.returncode != 0:
            raise Exception(f"AppleScript failed: {result.stderr}")

        output = result.stdout.strip()
        if not output:
            return []

        projects = []
        for line in output.split('\n'):
            if not line:
                continue
            parts = line.split('\t')
            if len(parts) >= 3:
                project_id, project_name, tags_str = parts[0], parts[1], parts[2]
                tags = [t.strip() for t in tags_str.split(",") if t.strip()]
                projects.append({
                    "uuid": project_id,
                    "name": project_name,
                    "tags": tags
                })

        return projects

    except Exception as e:
        raise Exception(f"Failed to get projects with tag: {str(e)}")


def get_project_tasks(project_id):
    """
    Get all tasks within a specific project using AppleScript.

    Args:
        project_id: UUID of the project

    Returns:
        list: List of tasks with uuid, title, notes, and tags
    """
    script_source = '''
    tell application "Things3"
        set targetProject to project id "''' + project_id + '''"
        set projectTasks to to dos of targetProject
        set output to ""
        set delimiter to "|||"

        repeat with aTodo in projectTasks
            set taskId to id of aTodo
            set taskTitle to name of aTodo
            set taskNotes to notes of aTodo
            set taskTags to tag names of aTodo

            -- Use special delimiter to separate fields
            set output to output & taskId & delimiter & taskTitle & delimiter & taskNotes & delimiter & taskTags & linefeed
        end repeat

        return output
    end tell
    '''

    try:
        result = subprocess.run(
            ['osascript', '-e', script_source],
            capture_output=True,
            text=True,
            timeout=30
        )

        if result.returncode != 0:
            raise Exception(f"AppleScript failed: {result.stderr}")

        output = result.stdout.strip()
        if not output:
            return []

        tasks = []
        for line in output.split('\n'):
            if not line:
                continue
            parts = line.split('|||')
            if len(parts) >= 4:
                task_id, title, notes, tags_str = parts[0], parts[1], parts[2], parts[3]
                tags = [t.strip() for t in tags_str.split(",") if t.strip()]
                tasks.append({
                    "uuid": task_id,
                    "title": title,
                    "notes": notes,
                    "tags": tags
                })

        return tasks

    except Exception as e:
        raise Exception(f"Failed to get project tasks: {str(e)}")


def get_inbox_items():
    """
    Get inbox items from Things3 using pure AppleScript.

    Returns:
        list: List of inbox items with uuid, title, notes, and tags
    """
    script_source = '''
    tell application "Things3"
        set inboxToDos to to dos of list "Inbox"
        set output to ""
        set delimiter to "|||"

        repeat with aTodo in inboxToDos
            set taskId to id of aTodo
            set taskTitle to name of aTodo
            set taskNotes to notes of aTodo
            set taskTags to tag names of aTodo

            -- Use special delimiter to separate fields
            set output to output & taskId & delimiter & taskTitle & delimiter & taskNotes & delimiter & taskTags & linefeed
        end repeat

        return output
    end tell
    '''

    try:
        result = subprocess.run(
            ['osascript', '-e', script_source],
            capture_output=True,
            text=True,
            timeout=30
        )

        if result.returncode != 0:
            raise Exception(f"AppleScript failed: {result.stderr}")

        output = result.stdout.strip()
        if not output:
            return []

        inbox_items = []
        for line in output.split('\n'):
            if not line:
                continue
            parts = line.split('|||')
            if len(parts) >= 4:
                task_id, title, notes, tags_str = parts[0], parts[1], parts[2], parts[3]
                tags = [t.strip() for t in tags_str.split(",") if t.strip()]
                inbox_items.append({
                    "uuid": task_id,
                    "title": title,
                    "notes": notes,
                    "tags": tags
                })

        return inbox_items

    except Exception as e:
        raise Exception(f"Failed to get inbox items: {str(e)}")


def delete_todo_item_with_id(item_id: str):
    """
    Delete an item in Things3 using AppleScript.

    Args:
        item_id: UUID of the item to delete
    """
    script_source = f'''
    tell application "Things3"
        set targetToDo to to do id "{item_id}"
        if targetToDo exists then
            move targetToDo to list "Trash"
        end if
    end tell
    '''

    try:
        result = subprocess.run(
            ['osascript', '-e', script_source],
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode != 0:
            print(f"Warning: Failed to delete item {item_id}: {result.stderr}")
            return False

        return True

    except Exception as e:
        print(f"Warning: Exception deleting item {item_id}: {str(e)}")
        return False


def add_content_to_block(notion, block_id, content: list, *, title="", as_type: BlockTypes = None):
    """Add content to a Notion block."""
    if as_type == BlockTypes.TOGGLE:
        content_ = [create_toggle_block(title=title, children=content)]
    else:
        # Default to padded content
        content_ = [create_paragraph("")] + content + [create_paragraph("")]

    try:
        notion.blocks.children.append(block_id, children=content_)
        return True
    except Exception as e:
        print(f"Failed to add content to block {block_id}: {e}")
        return False


def migrate_inbox_to_notion(block_id=None, migrate_empty=True, migrate_tagged=True, migrate_titled=False, migrate_projects=True):
    """
    Migrate Things3 inbox items and tagged projects to Notion blocks.

    Args:
        block_id: Notion block ID to append content to (optional if default is set in taxonomy)
        migrate_empty: Migrate items with empty titles
        migrate_tagged: Migrate items tagged 'migrate to notion'
        migrate_titled: Migrate items with titles
        migrate_projects: Migrate projects tagged 'migrate to notion'

    Returns:
        dict: Results including number of items migrated
    """
    # Setup
    my_token = os.getenv("NOTION_TOKEN")
    if not my_token:
        raise ValueError("NOTION_TOKEN environment variable not set")

    # Load taxonomy config for default block ID and project mappings
    taxonomy_config = load_taxonomy_config()

    # Use default block ID if not provided
    if not block_id:
        block_id = taxonomy_config.get('default_migration_block_id')
        if not block_id:
            raise ValueError("No block_id provided and no default_migration_block_id in personal-taxonomy.json")

    # Get project block mappings (project_id or project_name -> block_id)
    project_block_mappings = taxonomy_config.get('project_block_mappings', {})

    notion = Client(auth=my_token)

    # Track total migrated items and results
    total_migrated = 0
    results = {"inbox_items": 0, "project_items": 0, "projects_migrated": []}

    # Get inbox items using pure AppleScript
    inbox = get_inbox_items()

    # Filter items to migrate
    tags_to_migrate = {'migrate to notion'}
    items_to_migrate = []

    for todo in inbox:
        should_migrate = False

        if migrate_empty and todo["title"] == "":
            should_migrate = True
        elif migrate_titled and todo["title"] != "":
            should_migrate = True
        elif migrate_tagged and todo.get('tags'):
            if len(set(todo['tags']) & tags_to_migrate) > 0:
                should_migrate = True

        if should_migrate:
            items_to_migrate.append(todo)

    # Migrate projects tagged with 'migrate to notion'
    if migrate_projects:
        try:
            projects_to_migrate = get_projects_with_tag('migrate to notion')

            for project in projects_to_migrate:
                project_name = project['name']
                project_id = project['uuid']

                # Determine target block ID for this project
                target_block_id = project_block_mappings.get(project_id) or project_block_mappings.get(project_name) or block_id

                print(f"\n=== Migrating project: {project_name} ===")
                print(f"Target block ID: {target_block_id}")

                # Prompt user for action if no custom mapping exists
                if target_block_id == block_id and project_name not in project_block_mappings and project_id not in project_block_mappings:
                    print(f"\nProject '{project_name}' will be migrated.")
                    print(f"Options:")
                    print(f"  1. Append project name as tag (e.g., 'Tech References - Task Title')")
                    print(f"  2. Use a custom block ID for this project")
                    print(f"  3. Use default block ID (current: {block_id})")

                    # For non-interactive mode or MCP usage, default to option 1 (append as tag)
                    use_tag_prefix = True
                else:
                    use_tag_prefix = False

                # Get tasks from the project
                project_tasks = get_project_tasks(project_id)

                if not project_tasks:
                    print(f"No tasks found in project '{project_name}'")
                    continue

                # Migrate each task
                project_migrated_count = 0
                for task in project_tasks:
                    note_content = ""
                    if use_tag_prefix:
                        # Prepend project name to title
                        title_prefix = f"{project_name} - "
                    else:
                        title_prefix = ""

                    if task["title"]:
                        note_content += title_prefix + task["title"] + "\n"
                    note_content += task["notes"]

                    note_blocks = obj_from_md(note_content)

                    # Extract title from first paragraph if it exists
                    title = ""
                    content_to_add = note_blocks

                    try:
                        if note_blocks and 'paragraph' in note_blocks[0]:
                            title = note_blocks[0]['paragraph']['rich_text'][0]['text']['content']
                            content_to_add = note_blocks[1:] if len(note_blocks) > 1 else []
                    except (IndexError, KeyError):
                        title = title_prefix + (task["title"] or f"Task from {project_name}")

                    # Add to Notion as toggle block
                    if add_content_to_block(
                        notion,
                        target_block_id,
                        content_to_add,
                        title=str(title),
                        as_type=BlockTypes.TOGGLE
                    ):
                        project_migrated_count += 1
                        total_migrated += 1
                        # Delete from Things3
                        delete_todo_item_with_id(task["uuid"])
                        print(f"  Migrated task: {title}")

                results["project_items"] += project_migrated_count
                results["projects_migrated"].append({"name": project_name, "tasks_migrated": project_migrated_count})
                print(f"Completed project '{project_name}': {project_migrated_count} tasks migrated")

        except Exception as e:
            print(f"Warning: Failed to migrate projects: {e}")

    # Proceed with inbox item migration if any exist
    if not items_to_migrate and results["project_items"] == 0:
        return {"migrated": 0, "message": "No items found to migrate"}

    # Process notes
    notes_raw = []
    for obj in items_to_migrate:
        note_content = ""
        if obj["title"]:
            note_content += obj["title"] + "\n"
        note_content += obj["notes"]
        notes_raw.append(note_content)

    notes_dict = [obj_from_md(note) for note in notes_raw]
    todo_item_ids = [obj["uuid"] for obj in items_to_migrate]

    # Write to Notion
    num_written = 0
    for i, (note_content, note_id) in enumerate(zip(notes_dict, todo_item_ids)):
        # Extract title from first paragraph if it exists
        title = ""
        content_to_add = note_content

        try:
            if note_content and 'paragraph' in note_content[0]:
                title = note_content[0]['paragraph']['rich_text'][0]['text']['content']
                content_to_add = note_content[1:] if len(note_content) > 1 else []
        except (IndexError, KeyError):
            title = f"Migrated item {i+1}"

        # Add to Notion as toggle block
        if add_content_to_block(
            notion,
            block_id,
            content_to_add,
            title=str(title),
            as_type=BlockTypes.TOGGLE
        ):
            num_written += 1
            # Delete from Things3
            delete_todo_item_with_id(note_id)
            print(f"Migrated item {i+1}/{len(items_to_migrate)}: {title}")

    results["inbox_items"] = num_written
    total_migrated += num_written

    # Build comprehensive result message
    message_parts = []
    if results["inbox_items"] > 0:
        message_parts.append(f"{results['inbox_items']} inbox items")
    if results["project_items"] > 0:
        message_parts.append(f"{results['project_items']} project tasks from {len(results['projects_migrated'])} projects")

    message = f"Successfully migrated {total_migrated} total items to Notion"
    if message_parts:
        message += f" ({', '.join(message_parts)})"

    return {
        "migrated": total_migrated,
        "inbox_items": results["inbox_items"],
        "project_items": results["project_items"],
        "projects_migrated": results["projects_migrated"],
        "total_found": len(items_to_migrate),
        "block_id": block_id,
        "message": message
    }


def main():
    """Command line interface for inbox migration."""
    parser = argparse.ArgumentParser(description="Migrate Things3 inbox to Notion")
    parser.add_argument("block_id", nargs='?', help="Notion block ID (32-char hash, optional if set in personal-taxonomy.json)")
    parser.add_argument("--block-id", dest="block_id_flag", help="Notion block ID as flag (alternative to positional)")
    parser.add_argument("--include-titled", action="store_true",
                       help="Include items with titles")
    parser.add_argument("--no-projects", action="store_true",
                       help="Skip migrating projects tagged 'migrate to notion'")
    parser.add_argument("--json", action="store_true",
                       help="Output results as JSON")

    args = parser.parse_args()

    # Get block ID (try flag first, then positional, then taxonomy)
    block_id = args.block_id_flag or args.block_id
    if block_id:
        # Extract 32-char hash from URL or use as-is
        match = re.search(r"[a-fA-F0-9]{32}", block_id)
        if match:
            block_id = match.group(0)
        else:
            print(f"Error: Invalid block ID format: {block_id}")
            return 1
    else:
        # Try to load from taxonomy config
        taxonomy_config = load_taxonomy_config()
        block_id = taxonomy_config.get('default_migration_block_id')
        if not block_id:
            print("Error: No block ID provided and no default_migration_block_id in personal-taxonomy.json")
            return 1

    try:
        result = migrate_inbox_to_notion(
            block_id,
            migrate_titled=args.include_titled,
            migrate_projects=not args.no_projects
        )

        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print(result["message"])

    except Exception as e:
        error_msg = f"Migration failed: {e}"
        if args.json:
            print(json.dumps({"error": error_msg}))
        else:
            print(error_msg)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
Edit existing Things3 tasks using clean AppleScript architecture.
"""

import sys
import json
import argparse
from typing import List, Optional, Dict, Any

from applescript_runner import (
    execute_applescript,
    parse_key_value,
    AppleScriptError
)


def edit_task(
    task_uuid: str,
    title: Optional[str] = None,
    notes: Optional[str] = None,
    when: Optional[str] = None,
    tags: Optional[List[str]] = None,
    area: Optional[str] = None,
    project: Optional[str] = None,
    status: Optional[str] = None
) -> Dict[str, Any]:
    """
    Edit an existing task in Things3 using AppleScript.

    Args:
        task_uuid: UUID of task to edit
        title: New task title
        notes: New task notes
        when: Move task between lists (today, anytime, someday, upcoming, none)
        tags: New tags (replaces existing)
        area: Move to this area
        project: Move to this project
        status: Change task status (completed, incomplete, canceled)

    Returns:
        dict: Result with success status
    """
    try:
        updates_made = []

        # Apply each update field by field
        if title is not None:
            output = execute_applescript(
                'applescripts/core/update_todo.applescript',
                args=[task_uuid, "title", title],
                timeout=30
            )
            result = parse_key_value(output)
            if result.get("success") == "true":
                updates_made.append("title")

        if notes is not None:
            output = execute_applescript(
                'applescripts/core/update_todo.applescript',
                args=[task_uuid, "notes", notes],
                timeout=30
            )
            result = parse_key_value(output)
            if result.get("success") == "true":
                updates_made.append("notes")

        if when is not None:
            output = execute_applescript(
                'applescripts/core/update_todo.applescript',
                args=[task_uuid, "when", when],
                timeout=30
            )
            result = parse_key_value(output)
            if result.get("success") == "true":
                updates_made.append("when")

        if tags is not None:
            tags_str = ", ".join(tags)
            output = execute_applescript(
                'applescripts/core/update_todo.applescript',
                args=[task_uuid, "tags", tags_str],
                timeout=30
            )
            result = parse_key_value(output)
            if result.get("success") == "true":
                updates_made.append("tags")

        if area is not None:
            output = execute_applescript(
                'applescripts/core/update_todo.applescript',
                args=[task_uuid, "area", area],
                timeout=30
            )
            result = parse_key_value(output)
            if result.get("success") == "true":
                updates_made.append("area")

        if project is not None:
            output = execute_applescript(
                'applescripts/core/update_todo.applescript',
                args=[task_uuid, "project", project],
                timeout=30
            )
            result = parse_key_value(output)
            if result.get("success") == "true":
                updates_made.append("project")

        if status is not None:
            status_map = {
                "complete": "completed",
                "completed": "completed",
                "cancel": "canceled",
                "canceled": "canceled",
                "incomplete": "incomplete",
                "open": "incomplete"
            }
            mapped_status = status_map.get(status.lower(), status)

            output = execute_applescript(
                'applescripts/core/update_todo.applescript',
                args=[task_uuid, "status", mapped_status],
                timeout=30
            )
            result = parse_key_value(output)
            if result.get("success") == "true":
                updates_made.append("status")

        if not updates_made:
            return {
                "success": False,
                "error": "No updates specified",
                "task_uuid": task_uuid
            }

        return {
            "success": True,
            "message": f"Successfully updated task: {', '.join(updates_made)}",
            "task_uuid": task_uuid,
            "updates_made": updates_made
        }

    except AppleScriptError as e:
        return {
            "success": False,
            "error": str(e),
            "task_uuid": task_uuid
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "task_uuid": task_uuid
        }


def main():
    """Command line interface for editing tasks."""
    parser = argparse.ArgumentParser(description="Edit Things3 task using AppleScript")

    parser.add_argument("task_uuid", help="UUID of task to edit")
    parser.add_argument("--title", help="New task title")
    parser.add_argument("--notes", help="New task notes")
    parser.add_argument("--when", help="Move task between lists (today, anytime, someday, upcoming, none)")
    parser.add_argument("--tags", nargs="+", help="New tags (replaces existing)")
    parser.add_argument("--area", help="Move to this area")
    parser.add_argument("--project", help="Move to this project")
    parser.add_argument("--status", help="Change task status (completed, incomplete, canceled)")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    result = edit_task(
        task_uuid=args.task_uuid,
        title=args.title,
        notes=args.notes,
        when=args.when,
        tags=args.tags,
        area=args.area,
        project=args.project,
        status=args.status
    )

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        if result["success"]:
            print(f"✓ {result['message']}")
        else:
            print(f"✗ Error: {result['error']}")
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())

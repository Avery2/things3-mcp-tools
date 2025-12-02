#!/usr/bin/env python3
"""
Create tasks in Things3 using clean AppleScript architecture.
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


def create_task(
    title: str,
    notes: Optional[str] = None,
    when: Optional[str] = None,
    tags: Optional[List[str]] = None,
    area: Optional[str] = None,
    project: Optional[str] = None
) -> Dict[str, Any]:
    """
    Create a new task in Things3 using AppleScript.

    Args:
        title: Task title
        notes: Task notes
        when: When to schedule (today, tomorrow, anytime, someday, upcoming)
        tags: List of tags to apply
        area: Area to place task in
        project: Project to place task in

    Returns:
        dict: Result with success status and task info
    """
    try:
        # Build arguments for AppleScript
        args = [title]

        # Add optional arguments in order
        args.append(notes or "")
        args.append(when or "")
        args.append(", ".join(tags) if tags else "")
        args.append(area or "")
        args.append(project or "")

        # Execute AppleScript
        output = execute_applescript(
            'applescripts/core/create_todo.applescript',
            args=args,
            timeout=30
        )

        # Parse result
        result = parse_key_value(output)

        if not result.get("id"):
            return {
                "success": False,
                "error": "Failed to create task: no ID returned",
                "task": None
            }

        return {
            "success": True,
            "message": f"Successfully created task: {title}",
            "task": {
                "id": result["id"],
                "title": title,
                "notes": notes,
                "when": when,
                "tags": tags or [],
                "area": area,
                "project": project
            }
        }

    except AppleScriptError as e:
        return {
            "success": False,
            "error": str(e),
            "task": None
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "task": None
        }


def main():
    """Command line interface for creating tasks."""
    parser = argparse.ArgumentParser(description="Create Things3 task using AppleScript")

    parser.add_argument("title", help="Task title")
    parser.add_argument("--notes", help="Task notes")
    parser.add_argument("--when", help="When to schedule (today, tomorrow, someday, anytime, upcoming)")
    parser.add_argument("--tags", nargs="+", help="Tags to apply")
    parser.add_argument("--area", help="Area to place task in")
    parser.add_argument("--project", help="Project to place task in")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    result = create_task(
        title=args.title,
        notes=args.notes,
        when=args.when,
        tags=args.tags,
        area=args.area,
        project=args.project
    )

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        if result["success"]:
            print(f"✓ {result['message']}")
            if result["task"]["id"]:
                print(f"  Task ID: {result['task']['id']}")
        else:
            print(f"✗ Error: {result['error']}")
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())

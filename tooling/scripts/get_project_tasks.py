#!/usr/bin/env python3
"""
Get all tasks within a specific Things3 project.
"""

import sys
import json
import argparse
from typing import Dict, Any

from applescript_runner import (
    execute_applescript,
    parse_tab_delimited,
    parse_comma_separated,
    normalize_optional_field,
    AppleScriptError
)


def get_project_tasks(project_id: str) -> Dict[str, Any]:
    """
    Get all tasks within a specific project.

    Args:
        project_id: Project ID

    Returns:
        dict: Result with success status and tasks
    """
    try:
        # Execute AppleScript
        output = execute_applescript(
            'applescripts/queries/get_project_tasks.applescript',
            args=[project_id],
            timeout=30
        )

        # Parse tab-delimited output
        field_names = ["uuid", "title", "notes", "status", "tags"]
        raw_tasks = parse_tab_delimited(output, field_names)

        # Process tasks
        tasks = []
        for raw in raw_tasks:
            task = {
                "uuid": raw["uuid"],
                "title": raw["title"],
                "notes": normalize_optional_field(raw["notes"]),
                "status": raw["status"],
                "tags": parse_comma_separated(raw["tags"])
            }
            tasks.append(task)

        return {
            "success": True,
            "project_id": project_id,
            "total_found": len(tasks),
            "tasks": tasks
        }

    except AppleScriptError as e:
        return {
            "success": False,
            "error": str(e),
            "project_id": project_id,
            "total_found": 0,
            "tasks": []
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "project_id": project_id,
            "total_found": 0,
            "tasks": []
        }


def main():
    """Command line interface for getting project tasks."""
    parser = argparse.ArgumentParser(description="Get tasks in a Things3 project")
    parser.add_argument("project_id", help="Project ID")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    result = get_project_tasks(project_id=args.project_id)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        if result["success"]:
            print(f"Found {result['total_found']} task(s) in project")
            for i, task in enumerate(result["tasks"], 1):
                print(f"{i:2d}. {task['title']} ({task['status']})")
        else:
            print(f"Error: {result['error']}")
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())

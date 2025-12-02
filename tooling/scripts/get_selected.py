#!/usr/bin/env python3
"""
Get currently selected tasks in Things3 UI.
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


def get_selected() -> Dict[str, Any]:
    """
    Get currently selected tasks in Things3 UI.

    Returns:
        dict: Result with success status and selected tasks
    """
    try:
        # Execute AppleScript
        output = execute_applescript(
            'applescripts/queries/get_selected.applescript',
            timeout=30
        )

        # Parse tab-delimited output
        field_names = ["uuid", "title", "status", "area", "project", "tags"]
        raw_tasks = parse_tab_delimited(output, field_names)

        # Process tasks
        tasks = []
        for raw in raw_tasks:
            task = {
                "uuid": raw["uuid"],
                "title": raw["title"],
                "status": raw["status"],
                "area": normalize_optional_field(raw["area"]),
                "project": normalize_optional_field(raw["project"]),
                "tags": parse_comma_separated(raw["tags"])
            }
            tasks.append(task)

        return {
            "success": True,
            "total_found": len(tasks),
            "tasks": tasks
        }

    except AppleScriptError as e:
        return {
            "success": False,
            "error": str(e),
            "total_found": 0,
            "tasks": []
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "total_found": 0,
            "tasks": []
        }


def main():
    """Command line interface for getting selected tasks."""
    parser = argparse.ArgumentParser(description="Get selected Things3 tasks")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    result = get_selected()

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        if result["success"]:
            print(f"Found {result['total_found']} selected task(s)")
            for i, task in enumerate(result["tasks"], 1):
                area_str = f" [{task['area']}]" if task['area'] else ""
                project_str = f" ({task['project']})" if task['project'] else ""
                print(f"{i:2d}. {task['title']}{area_str}{project_str}")
        else:
            print(f"Error: {result['error']}")
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())

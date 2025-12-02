#!/usr/bin/env python3
"""
Delete Things3 tasks by moving them to trash.
"""

import sys
import json
import argparse
from typing import List, Dict, Any

try:
    import things
except ImportError:
    things = None

from applescript_runner import (
    execute_applescript,
    parse_key_value,
    AppleScriptError
)


def delete_tasks(task_uuids: List[str]) -> Dict[str, Any]:
    """
    Delete tasks by moving them to trash.

    Args:
        task_uuids: List of task UUIDs to delete

    Returns:
        dict: Result with success status and count deleted
    """
    try:
        if not task_uuids:
            return {
                "success": False,
                "error": "No task UUIDs provided",
                "deleted_count": 0
            }

        # Fetch task titles before deletion (for verification)
        task_info = []
        if things:
            for uuid in task_uuids:
                try:
                    task = things.get(uuid)
                    if task:
                        task_info.append({
                            "uuid": uuid,
                            "title": task.get('title', 'Unknown'),
                            "type": task.get('type', 'to-do')
                        })
                    else:
                        task_info.append({
                            "uuid": uuid,
                            "title": "Not found",
                            "type": "unknown"
                        })
                except Exception:
                    task_info.append({
                        "uuid": uuid,
                        "title": "Error fetching",
                        "type": "unknown"
                    })

        # Execute AppleScript
        output = execute_applescript(
            'applescripts/operations/delete_tasks.applescript',
            args=task_uuids,
            timeout=30
        )

        # Parse result
        result = parse_key_value(output)
        deleted_count = int(result.get("deleted", 0))

        response = {
            "success": True,
            "message": f"Deleted {deleted_count} task(s)",
            "deleted_count": deleted_count,
            "task_uuids": task_uuids
        }

        # Include task info if available
        if task_info:
            response["deleted_tasks"] = task_info

        return response

    except AppleScriptError as e:
        return {
            "success": False,
            "error": str(e),
            "deleted_count": 0
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "deleted_count": 0
        }


def main():
    """Command line interface for deleting tasks."""
    parser = argparse.ArgumentParser(description="Delete Things3 tasks")
    parser.add_argument("task_uuids", nargs="+", help="UUIDs of tasks to delete")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    result = delete_tasks(task_uuids=args.task_uuids)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        if result["success"]:
            print(f"✓ {result['message']}")
            if "deleted_tasks" in result:
                print("\nDeleted tasks:")
                for task in result["deleted_tasks"]:
                    print(f"  - {task['title']} ({task['uuid']})")
        else:
            print(f"✗ Error: {result['error']}")
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())

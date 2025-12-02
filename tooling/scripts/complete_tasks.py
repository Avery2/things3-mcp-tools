#!/usr/bin/env python3
"""
Mark Things3 tasks as completed.
"""

import sys
import json
import argparse
from typing import List, Dict, Any

from applescript_runner import (
    execute_applescript,
    parse_key_value,
    AppleScriptError
)


def complete_tasks(task_uuids: List[str]) -> Dict[str, Any]:
    """
    Mark tasks as completed.

    Args:
        task_uuids: List of task UUIDs to complete

    Returns:
        dict: Result with success status and count completed
    """
    try:
        if not task_uuids:
            return {
                "success": False,
                "error": "No task UUIDs provided",
                "completed_count": 0
            }

        # Execute AppleScript
        output = execute_applescript(
            'applescripts/operations/complete_tasks.applescript',
            args=task_uuids,
            timeout=30
        )

        # Parse result
        result = parse_key_value(output)
        completed_count = int(result.get("completed", 0))

        return {
            "success": True,
            "message": f"Completed {completed_count} task(s)",
            "completed_count": completed_count,
            "task_uuids": task_uuids
        }

    except AppleScriptError as e:
        return {
            "success": False,
            "error": str(e),
            "completed_count": 0
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "completed_count": 0
        }


def main():
    """Command line interface for completing tasks."""
    parser = argparse.ArgumentParser(description="Mark Things3 tasks as completed")
    parser.add_argument("task_uuids", nargs="+", help="UUIDs of tasks to complete")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    result = complete_tasks(task_uuids=args.task_uuids)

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

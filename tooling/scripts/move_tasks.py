#!/usr/bin/env python3
"""
Move Things3 tasks between lists.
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


def move_tasks(task_uuids: List[str], target_list: str) -> Dict[str, Any]:
    """
    Move tasks to a specific list.

    Args:
        task_uuids: List of task UUIDs to move
        target_list: Target list name (Today, Anytime, Someday, Upcoming, etc.)

    Returns:
        dict: Result with success status and count moved
    """
    try:
        if not task_uuids:
            return {
                "success": False,
                "error": "No task UUIDs provided",
                "moved_count": 0
            }

        # Map common list names
        list_map = {
            "today": "Today",
            "anytime": "Anytime",
            "someday": "Someday",
            "upcoming": "Upcoming",
            "inbox": "Inbox"
        }

        mapped_list = list_map.get(target_list.lower(), target_list)

        # Execute AppleScript (first arg is list name, rest are UUIDs)
        args = [mapped_list] + task_uuids
        output = execute_applescript(
            'applescripts/operations/move_tasks.applescript',
            args=args,
            timeout=30
        )

        # Parse result
        result = parse_key_value(output)
        moved_count = int(result.get("moved", 0))

        return {
            "success": True,
            "message": f"Moved {moved_count} task(s) to {result.get('list', mapped_list)}",
            "moved_count": moved_count,
            "target_list": result.get("list", mapped_list),
            "task_uuids": task_uuids
        }

    except AppleScriptError as e:
        return {
            "success": False,
            "error": str(e),
            "moved_count": 0
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "moved_count": 0
        }


def main():
    """Command line interface for moving tasks."""
    parser = argparse.ArgumentParser(description="Move Things3 tasks between lists")
    parser.add_argument("target_list", help="Target list (today, anytime, someday, upcoming, inbox)")
    parser.add_argument("task_uuids", nargs="+", help="UUIDs of tasks to move")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    result = move_tasks(task_uuids=args.task_uuids, target_list=args.target_list)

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

#!/usr/bin/env python3
"""
Remove tags from Things3 tasks.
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


def remove_tags(task_uuids: List[str], tags: List[str]) -> Dict[str, Any]:
    """
    Remove specific tags from tasks.

    Args:
        task_uuids: List of task UUIDs
        tags: List of tags to remove

    Returns:
        dict: Result with success status and count modified
    """
    try:
        if not task_uuids:
            return {
                "success": False,
                "error": "No task UUIDs provided",
                "modified_count": 0
            }

        if not tags:
            return {
                "success": False,
                "error": "No tags provided",
                "modified_count": 0
            }

        # Convert tags list to comma-separated string
        tags_str = ", ".join(tags)

        # Execute AppleScript (first arg is tags, rest are UUIDs)
        args = [tags_str] + task_uuids
        output = execute_applescript(
            'applescripts/operations/remove_tags.applescript',
            args=args,
            timeout=30
        )

        # Parse result
        result = parse_key_value(output)
        modified_count = int(result.get("modified", 0))

        return {
            "success": True,
            "message": f"Removed tags from {modified_count} task(s)",
            "modified_count": modified_count,
            "tags": tags,
            "task_uuids": task_uuids
        }

    except AppleScriptError as e:
        return {
            "success": False,
            "error": str(e),
            "modified_count": 0
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "modified_count": 0
        }


def main():
    """Command line interface for removing tags."""
    parser = argparse.ArgumentParser(description="Remove tags from Things3 tasks")
    parser.add_argument("task_uuids", nargs="+", help="UUIDs of tasks")
    parser.add_argument("--tags", nargs="+", required=True, help="Tags to remove")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    result = remove_tags(task_uuids=args.task_uuids, tags=args.tags)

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

#!/usr/bin/env python3
"""
List all Things3 tags using clean AppleScript architecture.
"""

import sys
import json
import argparse

from applescript_runner import (
    execute_applescript,
    parse_tab_delimited,
    normalize_optional_field,
    AppleScriptError
)


def list_tags():
    """
    List all Things3 tags using AppleScript.

    Returns:
        dict: Results including total count and tag list
    """
    try:
        # Execute AppleScript
        output = execute_applescript(
            'applescripts/core/get_tags.applescript',
            timeout=30
        )

        # Parse tab-delimited output
        field_names = ["id", "name", "parent"]
        raw_tags = parse_tab_delimited(output, field_names)

        # Process tags
        tags = []
        for raw in raw_tags:
            tag = {
                "id": raw["id"],
                "name": raw["name"],
                "parent": normalize_optional_field(raw["parent"])
            }
            tags.append(tag)

        return {
            "success": True,
            "total_found": len(tags),
            "tags": tags
        }

    except AppleScriptError as e:
        return {
            "success": False,
            "error": str(e),
            "total_found": 0,
            "tags": []
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "total_found": 0,
            "tags": []
        }


def main():
    """Command line interface for listing tags."""
    parser = argparse.ArgumentParser(description="List all Things3 tags")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    result = list_tags()
    print(json.dumps(result, indent=2))
    return 0 if result["success"] else 1


if __name__ == "__main__":
    sys.exit(main())

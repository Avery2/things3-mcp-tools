#!/usr/bin/env python3
"""
List all Things3 areas using clean AppleScript architecture.
"""

import sys
import json
import argparse

from applescript_runner import (
    execute_applescript,
    parse_tab_delimited,
    parse_comma_separated,
    AppleScriptError
)


def list_areas():
    """
    List all Things3 areas using AppleScript.

    Returns:
        dict: Results including total count and area list
    """
    try:
        # Execute AppleScript
        output = execute_applescript(
            'applescripts/core/get_areas.applescript',
            timeout=30
        )

        # Parse tab-delimited output
        field_names = ["id", "name", "tags"]
        raw_areas = parse_tab_delimited(output, field_names)

        # Process areas
        areas = []
        for raw in raw_areas:
            area = {
                "id": raw["id"],
                "name": raw["name"],
                "tags": parse_comma_separated(raw["tags"])
            }
            areas.append(area)

        return {
            "success": True,
            "total_found": len(areas),
            "areas": areas
        }

    except AppleScriptError as e:
        return {
            "success": False,
            "error": str(e),
            "total_found": 0,
            "areas": []
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "total_found": 0,
            "areas": []
        }


def main():
    """Command line interface for listing areas."""
    parser = argparse.ArgumentParser(description="List all Things3 areas")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    result = list_areas()
    print(json.dumps(result, indent=2))
    return 0 if result["success"] else 1


if __name__ == "__main__":
    sys.exit(main())

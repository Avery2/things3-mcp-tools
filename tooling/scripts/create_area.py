#!/usr/bin/env python3
"""
Create a new area in Things3.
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


def create_area(
    name: str,
    tags: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Create a new area in Things3.

    Args:
        name: Area name
        tags: List of tags to apply

    Returns:
        dict: Result with success status and area info
    """
    try:
        # Build arguments for AppleScript
        args = [name]
        args.append(", ".join(tags) if tags else "")

        # Execute AppleScript
        output = execute_applescript(
            'applescripts/core/create_area.applescript',
            args=args,
            timeout=30
        )

        # Parse result
        result = parse_key_value(output)

        if not result.get("id"):
            return {
                "success": False,
                "error": "Failed to create area: no ID returned",
                "area": None
            }

        return {
            "success": True,
            "message": f"Successfully created area: {name}",
            "area": {
                "id": result["id"],
                "name": name,
                "tags": tags or []
            }
        }

    except AppleScriptError as e:
        return {
            "success": False,
            "error": str(e),
            "area": None
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "area": None
        }


def main():
    """Command line interface for creating areas."""
    parser = argparse.ArgumentParser(description="Create Things3 area")
    parser.add_argument("name", help="Area name")
    parser.add_argument("--tags", nargs="+", help="Tags to apply")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    result = create_area(
        name=args.name,
        tags=args.tags
    )

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        if result["success"]:
            print(f"✓ {result['message']}")
            if result["area"]["id"]:
                print(f"  Area ID: {result['area']['id']}")
        else:
            print(f"✗ Error: {result['error']}")
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())

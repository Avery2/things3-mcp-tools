#!/usr/bin/env python3
"""
Create a new project in Things3.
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


def create_project(
    name: str,
    area: Optional[str] = None,
    tags: Optional[List[str]] = None,
    notes: Optional[str] = None
) -> Dict[str, Any]:
    """
    Create a new project in Things3.

    Args:
        name: Project name
        area: Area to place project in
        tags: List of tags to apply
        notes: Project notes

    Returns:
        dict: Result with success status and project info
    """
    try:
        # Build arguments for AppleScript
        args = [name]
        args.append(area or "")
        args.append(", ".join(tags) if tags else "")
        args.append(notes or "")

        # Execute AppleScript
        output = execute_applescript(
            'applescripts/core/create_project.applescript',
            args=args,
            timeout=30
        )

        # Parse result
        result = parse_key_value(output)

        if not result.get("id"):
            return {
                "success": False,
                "error": "Failed to create project: no ID returned",
                "project": None
            }

        return {
            "success": True,
            "message": f"Successfully created project: {name}",
            "project": {
                "id": result["id"],
                "name": name,
                "area": area,
                "tags": tags or [],
                "notes": notes
            }
        }

    except AppleScriptError as e:
        return {
            "success": False,
            "error": str(e),
            "project": None
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "project": None
        }


def main():
    """Command line interface for creating projects."""
    parser = argparse.ArgumentParser(description="Create Things3 project")
    parser.add_argument("name", help="Project name")
    parser.add_argument("--area", help="Area to place project in")
    parser.add_argument("--tags", nargs="+", help="Tags to apply")
    parser.add_argument("--notes", help="Project notes")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    result = create_project(
        name=args.name,
        area=args.area,
        tags=args.tags,
        notes=args.notes
    )

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        if result["success"]:
            print(f"✓ {result['message']}")
            if result["project"]["id"]:
                print(f"  Project ID: {result['project']['id']}")
        else:
            print(f"✗ Error: {result['error']}")
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
List all Things3 projects using clean AppleScript architecture.
"""

import sys
import json
import argparse
from typing import Optional, Dict, Any

from applescript_runner import (
    execute_applescript,
    parse_tab_delimited,
    parse_comma_separated,
    normalize_optional_field,
    AppleScriptError
)


def list_projects(area: Optional[str] = None) -> Dict[str, Any]:
    """
    List all Things3 projects using AppleScript.

    Args:
        area: Optional area name to filter projects

    Returns:
        dict: Results including total count and project list
    """
    try:
        # Execute AppleScript with optional area filter
        args = [area] if area else []
        output = execute_applescript(
            'applescripts/core/get_projects.applescript',
            args=args,
            timeout=30
        )

        # Parse tab-delimited output
        field_names = ["id", "name", "notes", "status", "area", "tags"]
        raw_projects = parse_tab_delimited(output, field_names)

        # Process projects
        projects = []
        for raw in raw_projects:
            project = {
                "id": raw["id"],
                "name": raw["name"],
                "notes": normalize_optional_field(raw["notes"]),
                "status": raw["status"],
                "area": normalize_optional_field(raw["area"]),
                "tags": parse_comma_separated(raw["tags"])
            }
            projects.append(project)

        return {
            "success": True,
            "area_filter": area,
            "total_found": len(projects),
            "projects": projects
        }

    except AppleScriptError as e:
        return {
            "success": False,
            "error": str(e),
            "area_filter": area,
            "total_found": 0,
            "projects": []
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "area_filter": area,
            "total_found": 0,
            "projects": []
        }


def main():
    """Command line interface for listing projects."""
    parser = argparse.ArgumentParser(description="List all Things3 projects")
    parser.add_argument("--area", help="Filter by area name")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    result = list_projects(area=args.area)
    print(json.dumps(result, indent=2))
    return 0 if result["success"] else 1


if __name__ == "__main__":
    sys.exit(main())

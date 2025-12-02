#!/usr/bin/env python3
"""
Read Things3 tasks using clean AppleScript architecture.
AppleScript handles Things3 access, Python handles filtering and formatting.
"""

import json
import sys
import argparse
from pathlib import Path
from typing import List, Dict, Optional, Any

from applescript_runner import (
    execute_applescript,
    parse_tab_delimited,
    parse_comma_separated,
    normalize_optional_field,
    AppleScriptError
)


def load_work_tags() -> List[str]:
    """
    Load work tags from personal preferences.
    Returns list of work tags (e.g., ['AMPL', 'WORK']) or ['WORK'] if not configured.
    """
    try:
        prefs_path = Path(__file__).parent.parent.parent / "private-prefs" / "personal-taxonomy.json"
        if prefs_path.exists():
            with open(prefs_path) as f:
                prefs = json.load(f)
                work_tag = prefs.get("things3", {}).get("work_classification", {}).get("work_tag")
                if work_tag:
                    return [work_tag.upper(), "WORK"]
    except Exception:
        pass
    return ["WORK"]


def get_tasks_from_list(list_name: str) -> List[Dict[str, Any]]:
    """
    Get tasks from a Things3 list using AppleScript.

    Args:
        list_name: Things3 list name (Inbox, Today, Anytime, Someday, Upcoming, Logbook, Trash)

    Returns:
        List of task dictionaries

    Raises:
        AppleScriptError: If AppleScript execution fails
    """
    # Execute AppleScript
    output = execute_applescript(
        'applescripts/core/get_tasks.applescript',
        args=[list_name],
        timeout=120
    )

    # Parse tab-delimited output
    field_names = ["uuid", "title", "notes", "status", "start_date", "deadline", "area", "project", "tags"]
    raw_tasks = parse_tab_delimited(output, field_names)

    # Process into final format
    tasks = []
    for raw in raw_tasks:
        # Parse tags from comma-separated string
        tags = parse_comma_separated(raw["tags"])

        # Calculate priority from numeric tags
        priority = 0
        for tag in tags:
            if tag.isdigit():
                tag_num = int(tag)
                if 1 <= tag_num <= 9:
                    priority = max(priority, tag_num)

        # Determine if work task (using personal preferences)
        work_tags = load_work_tags()
        is_work = any(tag.upper() in work_tags for tag in tags)

        # Map Things3 status to standard names
        status = raw["status"]
        if status == "open":
            status = "incomplete"

        task = {
            "uuid": raw["uuid"],
            "title": raw["title"],
            "notes": normalize_optional_field(raw["notes"]),
            "status": status,
            "start_date": normalize_optional_field(raw["start_date"]),
            "deadline": normalize_optional_field(raw["deadline"]),
            "area": normalize_optional_field(raw["area"]),
            "project": normalize_optional_field(raw["project"]),
            "tags": tags,
            "priority": priority,
            "is_work": is_work
        }

        tasks.append(task)

    return tasks


def get_projects_in_area(area_name: str) -> List[Dict[str, str]]:
    """
    Get projects within a specific area using AppleScript.

    Args:
        area_name: Name of the area

    Returns:
        List of dictionaries with project info
    """
    try:
        output = execute_applescript(
            'applescripts/core/get_projects.applescript',
            args=[area_name],
            timeout=30
        )

        field_names = ["id", "name", "area"]
        projects = parse_tab_delimited(output, field_names)

        return projects

    except AppleScriptError:
        return []


def filter_tasks(
    tasks: List[Dict],
    tags: Optional[List[str]] = None,
    area: Optional[str] = None,
    project: Optional[str] = None,
    title_contains: Optional[str] = None,
    min_priority: Optional[int] = None,
    max_priority: Optional[int] = None,
    status: Optional[str] = None
) -> List[Dict]:
    """
    Apply filters to task list. All filtering happens in Python.

    Args:
        tasks: List of tasks to filter
        tags: Filter by tags (task must have ALL specified tags)
        area: Filter by area title
        project: Filter by project title
        title_contains: Filter by title content (case-insensitive)
        min_priority: Minimum priority level (1-9)
        max_priority: Maximum priority level (1-9)
        status: Task status filter

    Returns:
        Filtered list of tasks
    """
    filtered = tasks

    if tags:
        filtered = [t for t in filtered
                   if t.get('tags') and all(tag in t['tags'] for tag in tags)]

    if area:
        filtered = [t for t in filtered if t.get('area') == area]

    if project:
        filtered = [t for t in filtered if t.get('project') == project]

    if title_contains:
        search_term = title_contains.lower()
        filtered = [t for t in filtered
                   if search_term in t.get('title', '').lower()]

    if min_priority is not None:
        filtered = [t for t in filtered if t.get('priority', 0) >= min_priority]

    if max_priority is not None:
        filtered = [t for t in filtered if t.get('priority', 0) <= max_priority]

    if status:
        filtered = [t for t in filtered if t.get('status') == status]

    return filtered


def read_tasks(
    when: Optional[str] = None,
    tags: Optional[List[str]] = None,
    area: Optional[str] = None,
    project: Optional[str] = None,
    title_contains: Optional[str] = None,
    min_priority: Optional[int] = None,
    max_priority: Optional[int] = None,
    status: Optional[str] = "incomplete",
    limit: Optional[int] = None,
    include_notes: bool = False,
    list_projects: bool = False
) -> Dict[str, Any]:
    """
    Read and filter Things3 tasks.

    Args:
        when: Things3 view name (today, inbox, anytime, someday, upcoming, etc.)
        tags: Filter by tags
        area: Filter by area
        project: Filter by project
        title_contains: Filter by title content
        min_priority: Minimum priority
        max_priority: Maximum priority
        status: Task status
        limit: Limit number of results
        include_notes: Include task notes in output
        list_projects: List projects within area instead of tasks

    Returns:
        Dictionary with success status and results
    """
    try:
        # Handle project listing mode
        if list_projects:
            if not area:
                return {
                    "success": False,
                    "error": "Area must be specified when list_projects=True",
                    "projects": []
                }

            projects = get_projects_in_area(area)

            if limit:
                projects = projects[:limit]

            return {
                "success": True,
                "mode": "list_projects",
                "area": area,
                "total_found": len(projects),
                "projects": projects
            }

        # Map view names to Things3 lists
        list_map = {
            "today": "Today",
            "inbox": "Inbox",
            "anytime": "Anytime",
            "someday": "Someday",
            "upcoming": "Upcoming",
            "completed": "Logbook",
            "logbook": "Logbook",
            "trash": "Trash"
        }

        view = when.lower() if when else "inbox"
        list_name = list_map.get(view)

        if not list_name:
            return {
                "success": False,
                "error": f"Unknown view: {when}. Use: today, inbox, anytime, someday, upcoming, completed, logbook, trash",
                "tasks": []
            }

        # Get tasks from AppleScript
        tasks = get_tasks_from_list(list_name)

        # Apply filters in Python
        filtered_tasks = filter_tasks(
            tasks,
            tags=tags,
            area=area,
            project=project,
            title_contains=title_contains,
            min_priority=min_priority,
            max_priority=max_priority,
            status=status
        )

        # Apply limit
        if limit:
            filtered_tasks = filtered_tasks[:limit]

        # Remove notes if not requested
        if not include_notes:
            for task in filtered_tasks:
                task.pop('notes', None)

        return {
            "success": True,
            "view_used": view,
            "list_used": list_name,
            "total_found": len(filtered_tasks),
            "tasks": filtered_tasks,
            "filters_applied": {
                "when": when,
                "tags": tags,
                "area": area,
                "project": project,
                "title_contains": title_contains,
                "min_priority": min_priority,
                "max_priority": max_priority,
                "status": status,
                "limit": limit
            }
        }

    except AppleScriptError as e:
        return {
            "success": False,
            "error": str(e),
            "tasks": []
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "tasks": []
        }


def main():
    """Command line interface for reading tasks."""
    parser = argparse.ArgumentParser(
        description="Read Things3 tasks using AppleScript"
    )

    parser.add_argument("--when", help="Things3 view name (today, inbox, anytime, someday, upcoming, etc.)")
    parser.add_argument("--tags", nargs="+", help="Filter by tags (task must have ALL specified tags)")
    parser.add_argument("--area", help="Filter by area title")
    parser.add_argument("--project", help="Filter by project title")
    parser.add_argument("--title-contains", help="Filter by title content (case-insensitive)")
    parser.add_argument("--min-priority", type=int, help="Minimum priority level (1-9)")
    parser.add_argument("--max-priority", type=int, help="Maximum priority level (1-9)")
    parser.add_argument("--status", default="incomplete",
                       choices=["incomplete", "completed", "canceled"],
                       help="Task status (default: incomplete)")
    parser.add_argument("--limit", type=int, help="Limit number of results")
    parser.add_argument("--include-notes", action="store_true", help="Include task notes in output")
    parser.add_argument("--list-projects", action="store_true", help="List projects within specified area instead of tasks")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    result = read_tasks(
        when=args.when,
        tags=args.tags,
        area=args.area,
        project=args.project,
        title_contains=args.title_contains,
        min_priority=args.min_priority,
        max_priority=args.max_priority,
        status=args.status,
        limit=args.limit,
        include_notes=args.include_notes,
        list_projects=args.list_projects
    )

    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        if result["success"]:
            if result.get("mode") == "list_projects":
                print(f"Found {result['total_found']} projects in area '{result['area']}'")
                for i, project in enumerate(result["projects"], 1):
                    print(f"{i:2d}. {project['name']} (ID: {project['id']})")
            else:
                view_info = f" from {result['view_used']} view" if result.get('view_used') else ""
                print(f"Found {result['total_found']} tasks{view_info}")
                for i, task in enumerate(result["tasks"], 1):
                    priority_str = f" (P{task['priority']})" if task['priority'] > 0 else ""
                    work_str = " [WORK]" if task['is_work'] else ""
                    area_str = f" [{task['area']}]" if task['area'] else ""
                    project_str = f" ({task['project']})" if task['project'] else ""

                    print(f"{i:2d}. {task['title']}{priority_str}{work_str}{area_str}{project_str}")
        else:
            print(f"Error: {result['error']}")
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())

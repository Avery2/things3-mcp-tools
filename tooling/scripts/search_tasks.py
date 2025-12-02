#!/usr/bin/env python3
"""
Search Things3 tasks using things.py library for direct SQLite access.
Provides powerful string search across titles and notes with optional filtering.
"""

import json
import sys
import argparse
from pathlib import Path
from typing import List, Dict, Optional, Any

try:
    import things
except ImportError:
    print("Error: things.py library not installed. Run: pip install things.py", file=sys.stderr)
    sys.exit(1)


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


def search_tasks(
    query: str,
    when: Optional[str] = None,
    tags: Optional[List[str]] = None,
    area: Optional[str] = None,
    project: Optional[str] = None,
    status: Optional[str] = "incomplete",
    limit: Optional[int] = None,
    include_notes: bool = False
) -> Dict[str, Any]:
    """
    Search Things3 tasks using direct SQLite access via things.py.

    Args:
        query: Search string (searches titles and notes)
        when: Optional filter by list (today, inbox, anytime, someday, upcoming)
        tags: Optional filter by tags
        area: Optional filter by area title
        project: Optional filter by project title
        status: Task status filter (incomplete, completed, canceled)
        limit: Limit number of results
        include_notes: Include task notes in output

    Returns:
        Dictionary with success status and results
    """
    try:
        # Build filter parameters for things.py
        kwargs = {}

        # Add status filter
        if status:
            kwargs['status'] = status

        # Add list filter
        if when:
            list_map = {
                "today": "today",
                "inbox": "inbox",
                "anytime": "anytime",
                "someday": "someday",
                "upcoming": "upcoming"
            }

            list_filter = list_map.get(when.lower())
            if not list_filter:
                return {
                    "success": False,
                    "error": f"Unknown list: {when}. Use: today, inbox, anytime, someday, upcoming",
                    "tasks": []
                }

        # Use things.py search with query
        # The search() function searches across titles and notes
        raw_results = things.search(query)

        # Filter results by additional criteria
        tasks = []
        for item in raw_results:
            # Skip if not a to-do (could be project, area, heading)
            if item.get('type') != 'to-do':
                continue

            # Apply when filter if specified
            if when:
                item_list = item.get('start', '')
                # Map Things3 start values to list names
                list_mapping = {
                    'Inbox': 'inbox',
                    'Anytime': 'anytime',
                    'Someday': 'someday'
                }

                # Check if task is in Today
                today_date = item.get('start_date')
                if when.lower() == 'today':
                    # Today tasks have a start_date set
                    if not today_date or item_list == 'Inbox':
                        continue
                # Check if task is in Upcoming
                elif when.lower() == 'upcoming':
                    # Upcoming tasks have start_date in future
                    if not today_date:
                        continue
                else:
                    # Map to list name
                    item_list_name = list_mapping.get(item_list, '').lower()
                    if item_list_name != when.lower():
                        continue

            # Apply area filter
            if area and item.get('area_title') != area:
                continue

            # Apply project filter
            if project and item.get('project_title') != project:
                continue

            # Get item tags (things.py returns tags as list of strings)
            item_tags = item.get('tags', [])

            # Apply tags filter (must have ALL specified tags)
            if tags:
                if not all(tag in item_tags for tag in tags):
                    continue

            # Calculate priority from numeric tags
            priority = 0
            for tag in item_tags:
                if tag.isdigit():
                    tag_num = int(tag)
                    if 1 <= tag_num <= 9:
                        priority = max(priority, tag_num)

            # Determine if work task (using personal preferences)
            work_tags = load_work_tags()
            is_work = any(tag.upper() in work_tags for tag in item_tags)

            # Build task dict
            task = {
                "uuid": item.get('uuid'),
                "title": item.get('title', ''),
                "notes": item.get('notes') if include_notes else None,
                "status": item.get('status', status),
                "start_date": item.get('start_date'),
                "deadline": item.get('deadline'),
                "area": item.get('area_title'),
                "project": item.get('project_title'),
                "tags": item_tags,
                "priority": priority,
                "is_work": is_work
            }

            # Remove None values
            task = {k: v for k, v in task.items() if v is not None}

            tasks.append(task)

        # Apply limit
        if limit:
            tasks = tasks[:limit]

        return {
            "success": True,
            "query": query,
            "total_found": len(tasks),
            "tasks": tasks,
            "filters_applied": {
                "query": query,
                "when": when,
                "tags": tags,
                "area": area,
                "project": project,
                "status": status,
                "limit": limit
            }
        }

    except Exception as e:
        return {
            "success": False,
            "error": f"Search error: {str(e)}",
            "tasks": []
        }


def main():
    """Command line interface for searching tasks."""
    parser = argparse.ArgumentParser(
        description="Search Things3 tasks using things.py direct SQLite access"
    )

    parser.add_argument("query", help="Search query (searches titles and notes)")
    parser.add_argument("--when", help="Filter by list (today, inbox, anytime, someday, upcoming)")
    parser.add_argument("--tags", nargs="+", help="Filter by tags (task must have ALL specified tags)")
    parser.add_argument("--area", help="Filter by area title")
    parser.add_argument("--project", help="Filter by project title")
    parser.add_argument("--status", default="incomplete",
                       choices=["incomplete", "completed", "canceled"],
                       help="Task status (default: incomplete)")
    parser.add_argument("--limit", type=int, help="Limit number of results")
    parser.add_argument("--include-notes", action="store_true", help="Include task notes in output")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    result = search_tasks(
        query=args.query,
        when=args.when,
        tags=args.tags,
        area=args.area,
        project=args.project,
        status=args.status,
        limit=args.limit,
        include_notes=args.include_notes
    )

    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        if result["success"]:
            print(f"Found {result['total_found']} tasks matching '{result['query']}'")
            for i, task in enumerate(result["tasks"], 1):
                priority_str = f" (P{task['priority']})" if task.get('priority', 0) > 0 else ""
                work_str = " [WORK]" if task.get('is_work') else ""
                area_str = f" [{task.get('area')}]" if task.get('area') else ""
                project_str = f" ({task.get('project')})" if task.get('project') else ""

                print(f"{i:2d}. {task['title']}{priority_str}{work_str}{area_str}{project_str}")
        else:
            print(f"Error: {result['error']}")
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())

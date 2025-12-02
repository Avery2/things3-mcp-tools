#!/usr/bin/env python3
"""
Shared utilities for running AppleScript files and parsing their output.

This module provides a clean interface for executing AppleScript files
and parsing their output in standard formats (tab-delimited, key:value).
"""

import subprocess
from pathlib import Path
from typing import List, Dict, Any, Optional


class AppleScriptError(Exception):
    """Raised when AppleScript execution fails."""
    pass


def execute_applescript(
    script_path: str,
    args: Optional[List[str]] = None,
    timeout: int = 60
) -> str:
    """
    Execute an AppleScript file and return its output.

    Args:
        script_path: Path to .applescript file (relative to scripts/ directory)
        args: Arguments to pass to the AppleScript
        timeout: Timeout in seconds

    Returns:
        str: Raw output from AppleScript (stdout)

    Raises:
        AppleScriptError: If execution fails or returns non-zero exit code
    """
    # Resolve script path relative to this file's directory
    scripts_dir = Path(__file__).parent
    full_path = scripts_dir / script_path

    if not full_path.exists():
        raise AppleScriptError(f"AppleScript file not found: {full_path}")

    # Build command
    cmd = ['osascript', str(full_path)]
    if args:
        cmd.extend(args)

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout
        )

        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else "Unknown error"
            raise AppleScriptError(f"AppleScript failed: {error_msg}")

        # AppleScript's 'log' command outputs to stderr, not stdout
        return result.stderr if result.stderr else result.stdout

    except subprocess.TimeoutExpired:
        raise AppleScriptError(f"AppleScript timed out after {timeout} seconds")
    except Exception as e:
        raise AppleScriptError(f"Failed to execute AppleScript: {str(e)}")


def parse_tab_delimited(
    output: str,
    field_names: List[str],
    skip_empty: bool = True
) -> List[Dict[str, str]]:
    """
    Parse tab-delimited output into list of dictionaries.

    Args:
        output: Raw output from AppleScript (one item per line, tab-delimited fields)
        field_names: Names for each field in order
        skip_empty: Skip empty lines

    Returns:
        List of dictionaries with field_names as keys

    Example:
        output = "id1\\ttitle1\\tnotes1\\nid2\\ttitle2\\tnotes2"
        field_names = ["uuid", "title", "notes"]
        result = [
            {"uuid": "id1", "title": "title1", "notes": "notes1"},
            {"uuid": "id2", "title": "title2", "notes": "notes2"}
        ]
    """
    results = []

    for line in output.split('\n'):
        if skip_empty and not line.strip():
            continue

        parts = line.split('\t')

        # Create dict with field names, using empty string for missing fields
        item = {}
        for i, field_name in enumerate(field_names):
            value = parts[i] if i < len(parts) else ""
            item[field_name] = value

        results.append(item)

    return results


def parse_key_value(output: str, delimiter: str = '|') -> Dict[str, str]:
    """
    Parse key:value output into dictionary.

    Args:
        output: Raw output in format "key1:value1|key2:value2"
        delimiter: Delimiter between key:value pairs

    Returns:
        Dictionary with parsed key:value pairs

    Example:
        output = "id:abc123|title:My Task|status:open"
        result = {"id": "abc123", "title": "My Task", "status": "open"}
    """
    result = {}

    output = output.strip()
    if not output:
        return result

    pairs = output.split(delimiter)
    for pair in pairs:
        if ':' not in pair:
            continue

        key, value = pair.split(':', 1)
        result[key.strip()] = value.strip()

    return result


def parse_comma_separated(value: str) -> List[str]:
    """
    Parse comma-separated string into list.

    Args:
        value: Comma-separated string

    Returns:
        List of stripped values, excluding empty strings

    Example:
        "tag1, tag2, tag3" -> ["tag1", "tag2", "tag3"]
        "" -> []
    """
    if not value or not value.strip():
        return []

    return [item.strip() for item in value.split(',') if item.strip()]


def normalize_optional_field(value: str) -> Optional[str]:
    """
    Normalize optional field value (empty string to None).

    Args:
        value: Field value

    Returns:
        None if value is empty/whitespace, otherwise the value
    """
    if not value or not value.strip():
        return None
    return value.strip()

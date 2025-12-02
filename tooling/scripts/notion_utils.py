#!/usr/bin/env python3
"""
Notion utility functions for common operations.
"""

import re


def extract_notion_page_id(url_or_id):
    """
    Extract page ID from Notion URL or validate existing ID.

    Handles various formats:
    - Full URLs: https://www.notion.so/workspace/page-title-32charhash
    - URLs with query params: https://notion.so/page?v=view&source=copy
    - Just the 32-char hash: 2aedeff7b60980b9961dc678135885e9
    - Hash with dashes: 2aedeff7-b609-80b9-961d-c678135885e9

    Args:
        url_or_id (str): Notion URL or page ID

    Returns:
        str: Clean 32-character page ID (lowercase, no dashes)

    Raises:
        ValueError: If page ID cannot be extracted
    """
    if not url_or_id:
        raise ValueError("URL or ID cannot be empty")

    # Clean input
    url_or_id = str(url_or_id).strip()

    # If it's a full URL, extract the page ID
    if 'notion.so' in url_or_id or 'notion.com' in url_or_id:
        # Remove query parameters first
        base_url = url_or_id.split('?')[0]

        # Extract 32-character hex string (with or without dashes)
        # Look for pattern: 32 hex chars, possibly with dashes
        matches = re.findall(r'([a-f0-9]{8}-?[a-f0-9]{4}-?[a-f0-9]{4}-?[a-f0-9]{4}-?[a-f0-9]{12})', base_url, re.IGNORECASE)

        if matches:
            # Take the last match (usually the page ID)
            page_id = matches[-1].replace('-', '').lower()
            if len(page_id) == 32:
                return page_id

    # If it looks like a direct page ID (with or without dashes)
    clean_id = url_or_id.replace('-', '').lower()
    if re.match(r'^[a-f0-9]{32}$', clean_id):
        return clean_id

    raise ValueError(f"Could not extract valid page ID from: {url_or_id}")


def format_page_id_with_dashes(page_id):
    """
    Format a 32-character page ID with dashes (UUID format).

    Args:
        page_id (str): 32-character page ID without dashes

    Returns:
        str: Page ID formatted with dashes (xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx)
    """
    clean_id = page_id.replace('-', '').lower()
    if len(clean_id) != 32 or not re.match(r'^[a-f0-9]{32}$', clean_id):
        raise ValueError(f"Invalid page ID format: {page_id}")

    return f"{clean_id[:8]}-{clean_id[8:12]}-{clean_id[12:16]}-{clean_id[16:20]}-{clean_id[20:]}"


def extract_database_id(url_or_id):
    """
    Extract database ID from Notion URL or validate existing ID.
    Same logic as page ID extraction.

    Args:
        url_or_id (str): Notion database URL or ID

    Returns:
        str: Clean 32-character database ID
    """
    return extract_notion_page_id(url_or_id)  # Same format as page IDs
#!/usr/bin/env python3
"""
Notes manager module for terminal notes application.
Handles all note-related operations (CRUD, search, etc.).
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
from database import Database


class NotesManager:
    """Manages note operations."""

    def __init__(self, db: Database):
        """
        Initialize notes manager.

        Args:
            db: Database instance
        """
        self.db = db

    def add_note(self, content: str, tags: Optional[List[str]] = None) -> int:
        """
        Add a new note.

        Args:
            content: Note content
            tags: Optional list of tags

        Returns:
            ID of the created note
        """
        tags_str = ','.join(tags) if tags else ''
        cursor = self.db.execute(
            'INSERT INTO notes (content, tags) VALUES (?, ?)',
            (content, tags_str)
        )
        return cursor.lastrowid

    def get_note(self, note_id: int) -> Optional[Dict[str, Any]]:
        """
        Get a note by ID.

        Args:
            note_id: Note ID

        Returns:
            Note dictionary or None if not found
        """
        row = self.db.fetchone(
            'SELECT * FROM notes WHERE id = ?',
            (note_id,)
        )
        return dict(row) if row else None

    def list_notes(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        List all notes.

        Args:
            limit: Optional limit on number of notes to return

        Returns:
            List of note dictionaries
        """
        query = 'SELECT * FROM notes ORDER BY updated_at DESC'
        if limit:
            query += f' LIMIT {limit}'

        rows = self.db.fetchall(query)
        return [dict(row) for row in rows]

    def search_notes(self, query: str) -> List[Dict[str, Any]]:
        """
        Search notes by content or tags.

        Args:
            query: Search query string

        Returns:
            List of matching note dictionaries
        """
        search_pattern = f'%{query}%'
        rows = self.db.fetchall(
            '''SELECT * FROM notes
               WHERE content LIKE ? OR tags LIKE ?
               ORDER BY updated_at DESC''',
            (search_pattern, search_pattern)
        )
        return [dict(row) for row in rows]

    def update_note(self, note_id: int, content: Optional[str] = None,
                    tags: Optional[List[str]] = None) -> bool:
        """
        Update a note.

        Args:
            note_id: Note ID
            content: New content (optional)
            tags: New tags (optional)

        Returns:
            True if note was updated, False if not found
        """
        # Check if note exists
        note = self.get_note(note_id)
        if not note:
            return False

        # Build update query dynamically
        updates = []
        params = []

        if content is not None:
            updates.append('content = ?')
            params.append(content)

        if tags is not None:
            updates.append('tags = ?')
            params.append(','.join(tags))

        if updates:
            updates.append('updated_at = CURRENT_TIMESTAMP')
            params.append(note_id)

            query = f'UPDATE notes SET {", ".join(updates)} WHERE id = ?'
            self.db.execute(query, tuple(params))

        return True

    def delete_note(self, note_id: int) -> bool:
        """
        Delete a note.

        Args:
            note_id: Note ID

        Returns:
            True if note was deleted, False if not found
        """
        # Check if note exists
        note = self.get_note(note_id)
        if not note:
            return False

        self.db.execute('DELETE FROM notes WHERE id = ?', (note_id,))
        return True

    def get_all_tags(self) -> List[str]:
        """
        Get all unique tags across all notes.

        Returns:
            Sorted list of unique tags
        """
        rows = self.db.fetchall('SELECT tags FROM notes WHERE tags != ""')

        # Collect all tags
        all_tags = set()
        for row in rows:
            tags = row['tags'].split(',')
            all_tags.update(tag.strip() for tag in tags if tag.strip())

        return sorted(all_tags)

    def get_notes_by_tag(self, tag: str) -> List[Dict[str, Any]]:
        """
        Get all notes with a specific tag.

        Args:
            tag: Tag to search for

        Returns:
            List of note dictionaries
        """
        # Search for tag as whole word (surrounded by commas or at edges)
        rows = self.db.fetchall(
            '''SELECT * FROM notes
               WHERE tags LIKE ? OR tags LIKE ? OR tags LIKE ? OR tags = ?
               ORDER BY updated_at DESC''',
            (f'{tag},%', f'%,{tag},%', f'%,{tag}', tag)
        )
        return [dict(row) for row in rows]

    def get_stats(self) -> Dict[str, Any]:
        """
        Get statistics about notes.

        Returns:
            Dictionary with statistics
        """
        total = self.db.fetchone('SELECT COUNT(*) as count FROM notes')['count']
        tagged = self.db.fetchone(
            'SELECT COUNT(*) as count FROM notes WHERE tags != ""'
        )['count']

        return {
            'total_notes': total,
            'tagged_notes': tagged,
            'untagged_notes': total - tagged,
            'total_tags': len(self.get_all_tags())
        }

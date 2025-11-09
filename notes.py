#!/usr/bin/env python3
"""
Terminal Notes - A lightweight command-line note-taking utility.

A distraction-free tool for developers who prefer terminal workflows.
Store, search, and organize notes directly from your terminal.
"""

import argparse
import sys
import os
from datetime import datetime
from typing import Optional, List
from database import Database
from notes_manager import NotesManager


# ANSI color codes for terminal output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'


def colorize(text: str, color: str) -> str:
    """Add color to text for terminal output."""
    return f"{color}{text}{Colors.ENDC}"


def format_timestamp(timestamp: str) -> str:
    """Format timestamp for display."""
    try:
        dt = datetime.fromisoformat(timestamp)
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    except:
        return timestamp


def print_note(note: dict, verbose: bool = False):
    """Print a single note."""
    note_id = colorize(f"[{note['id']}]", Colors.CYAN)
    content = note['content']

    # Truncate content if not in verbose mode
    if not verbose and len(content) > 100:
        content = content[:100] + '...'

    print(f"{note_id} {content}")

    if note['tags']:
        tags = colorize(f"  Tags: {note['tags']}", Colors.YELLOW)
        print(tags)

    if verbose:
        created = format_timestamp(note['created_at'])
        updated = format_timestamp(note['updated_at'])
        metadata = colorize(f"  Created: {created} | Updated: {updated}", Colors.DIM)
        print(metadata)

    print()  # Empty line for spacing


def cmd_add(manager: NotesManager, args):
    """Add a new note."""
    tags = args.tags.split(',') if args.tags else None
    note_id = manager.add_note(args.content, tags)

    print(colorize('✓', Colors.GREEN), f"Note added with ID: {note_id}")
    if tags:
        print(f"  Tags: {', '.join(tags)}")


def cmd_list(manager: NotesManager, args):
    """List all notes."""
    notes = manager.list_notes(limit=args.limit)

    if not notes:
        print(colorize('No notes found.', Colors.YELLOW))
        return

    print(colorize(f'Found {len(notes)} note(s):', Colors.BOLD))
    print()

    for note in notes:
        print_note(note, verbose=args.verbose)


def cmd_show(manager: NotesManager, args):
    """Show a specific note."""
    note = manager.get_note(args.id)

    if not note:
        print(colorize(f'✗ Note {args.id} not found.', Colors.RED))
        sys.exit(1)

    print_note(note, verbose=True)


def cmd_search(manager: NotesManager, args):
    """Search notes."""
    notes = manager.search_notes(args.query)

    if not notes:
        print(colorize(f'No notes found matching "{args.query}".', Colors.YELLOW))
        return

    print(colorize(f'Found {len(notes)} note(s) matching "{args.query}":', Colors.BOLD))
    print()

    for note in notes:
        print_note(note, verbose=args.verbose)


def cmd_edit(manager: NotesManager, args):
    """Edit a note."""
    note = manager.get_note(args.id)

    if not note:
        print(colorize(f'✗ Note {args.id} not found.', Colors.RED))
        sys.exit(1)

    # Update content if provided
    new_content = args.content if args.content else None

    # Update tags if provided
    new_tags = args.tags.split(',') if args.tags else None

    if new_content is None and new_tags is None:
        print(colorize('✗ No changes specified. Use --content or --tags.', Colors.YELLOW))
        return

    if manager.update_note(args.id, content=new_content, tags=new_tags):
        print(colorize('✓', Colors.GREEN), f"Note {args.id} updated successfully.")
    else:
        print(colorize(f'✗ Failed to update note {args.id}.', Colors.RED))
        sys.exit(1)


def cmd_delete(manager: NotesManager, args):
    """Delete a note."""
    note = manager.get_note(args.id)

    if not note:
        print(colorize(f'✗ Note {args.id} not found.', Colors.RED))
        sys.exit(1)

    # Confirm deletion unless --force is used
    if not args.force:
        print(f"Delete note {args.id}?")
        print_note(note, verbose=False)
        response = input(colorize('Confirm deletion? (y/N): ', Colors.YELLOW))

        if response.lower() not in ['y', 'yes']:
            print('Deletion cancelled.')
            return

    if manager.delete_note(args.id):
        print(colorize('✓', Colors.GREEN), f"Note {args.id} deleted successfully.")
    else:
        print(colorize(f'✗ Failed to delete note {args.id}.', Colors.RED))
        sys.exit(1)


def cmd_tags(manager: NotesManager, args):
    """List all tags or notes with a specific tag."""
    if args.tag:
        # Show notes with specific tag
        notes = manager.get_notes_by_tag(args.tag)

        if not notes:
            print(colorize(f'No notes found with tag "{args.tag}".', Colors.YELLOW))
            return

        print(colorize(f'Found {len(notes)} note(s) with tag "{args.tag}":', Colors.BOLD))
        print()

        for note in notes:
            print_note(note, verbose=args.verbose)
    else:
        # List all tags
        tags = manager.get_all_tags()

        if not tags:
            print(colorize('No tags found.', Colors.YELLOW))
            return

        print(colorize(f'Found {len(tags)} tag(s):', Colors.BOLD))
        for tag in tags:
            print(f"  {colorize(tag, Colors.YELLOW)}")


def cmd_stats(manager: NotesManager, args):
    """Show statistics."""
    stats = manager.get_stats()

    print(colorize('Notes Statistics:', Colors.BOLD))
    print(f"  Total notes: {colorize(str(stats['total_notes']), Colors.CYAN)}")
    print(f"  Tagged notes: {colorize(str(stats['tagged_notes']), Colors.GREEN)}")
    print(f"  Untagged notes: {colorize(str(stats['untagged_notes']), Colors.YELLOW)}")
    print(f"  Total tags: {colorize(str(stats['total_tags']), Colors.BLUE)}")


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description='Terminal Notes - A lightweight command-line note-taking utility',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  notes add "Fix the authentication bug" --tags bug,urgent
  notes list
  notes search "authentication"
  notes edit 1 --content "Fixed the authentication bug"
  notes delete 1
  notes tags
  notes tags --tag bug
  notes show 1
  notes stats
        '''
    )

    parser.add_argument('--db', help='Path to database file (default: ~/.terminal-notes/notes.db)')

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Add command
    add_parser = subparsers.add_parser('add', help='Add a new note')
    add_parser.add_argument('content', help='Note content')
    add_parser.add_argument('--tags', '-t', help='Comma-separated tags')

    # List command
    list_parser = subparsers.add_parser('list', help='List all notes')
    list_parser.add_argument('--limit', '-l', type=int, help='Limit number of notes')
    list_parser.add_argument('--verbose', '-v', action='store_true', help='Show full details')

    # Show command
    show_parser = subparsers.add_parser('show', help='Show a specific note')
    show_parser.add_argument('id', type=int, help='Note ID')

    # Search command
    search_parser = subparsers.add_parser('search', help='Search notes by content or tags')
    search_parser.add_argument('query', help='Search query')
    search_parser.add_argument('--verbose', '-v', action='store_true', help='Show full details')

    # Edit command
    edit_parser = subparsers.add_parser('edit', help='Edit a note')
    edit_parser.add_argument('id', type=int, help='Note ID')
    edit_parser.add_argument('--content', '-c', help='New content')
    edit_parser.add_argument('--tags', '-t', help='New tags (comma-separated)')

    # Delete command
    delete_parser = subparsers.add_parser('delete', help='Delete a note')
    delete_parser.add_argument('id', type=int, help='Note ID')
    delete_parser.add_argument('--force', '-f', action='store_true', help='Skip confirmation')

    # Tags command
    tags_parser = subparsers.add_parser('tags', help='List all tags or filter by tag')
    tags_parser.add_argument('--tag', help='Show notes with specific tag')
    tags_parser.add_argument('--verbose', '-v', action='store_true', help='Show full details')

    # Stats command
    stats_parser = subparsers.add_parser('stats', help='Show statistics')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    # Initialize database and manager
    try:
        db = Database(args.db)
        manager = NotesManager(db)

        # Execute command
        commands = {
            'add': cmd_add,
            'list': cmd_list,
            'show': cmd_show,
            'search': cmd_search,
            'edit': cmd_edit,
            'delete': cmd_delete,
            'tags': cmd_tags,
            'stats': cmd_stats,
        }

        if args.command in commands:
            commands[args.command](manager, args)
        else:
            parser.print_help()
            sys.exit(1)

        db.close()

    except KeyboardInterrupt:
        print('\nOperation cancelled.')
        sys.exit(0)
    except Exception as e:
        print(colorize(f'✗ Error: {str(e)}', Colors.RED))
        sys.exit(1)


if __name__ == '__main__':
    main()

# Terminal Notes

A lightweight, distraction-free command-line note-taking utility for developers who prefer terminal workflows. Store, search, and organize notes directly from your terminal with no GUI clutter.

## Features

- **Quick Note Capture**: Jot down ideas instantly from the command line
- **Tagging System**: Organize notes with multiple tags for easy categorization
- **Powerful Search**: Find notes by content or tags
- **Local Storage**: All notes stored locally in SQLite database
- **Offline First**: No internet connection required
- **Color-Coded Output**: Easy-to-read terminal display
- **Zero Dependencies**: Uses only Python standard library

## Installation

### Prerequisites

- Python 3.7 or higher

### Quick Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/terminal-notes-pad.git
cd terminal-notes-pad
```

2. Make the script executable:
```bash
chmod +x notes.py
```

3. (Optional) Create an alias for easy access:
```bash
# Add to your ~/.bashrc or ~/.zshrc
alias notes='python3 /path/to/terminal-notes-pad/notes.py'
```

Or create a symlink:
```bash
sudo ln -s /path/to/terminal-notes-pad/notes.py /usr/local/bin/notes
```

## Usage

### Add a Note

```bash
# Simple note
./notes.py add "Remember to review the PR"

# Note with tags
./notes.py add "Fix authentication bug in login module" --tags bug,urgent,backend

# Using short flag
./notes.py add "Meeting notes from standup" -t meeting,team
```

### List Notes

```bash
# List all notes
./notes.py list

# List with full details (timestamps)
./notes.py list --verbose
./notes.py list -v

# Limit number of notes
./notes.py list --limit 10
./notes.py list -l 10
```

### Show a Specific Note

```bash
# Show note by ID (displays full details)
./notes.py show 1
```

### Search Notes

```bash
# Search by content
./notes.py search "authentication"

# Search by tag (will match tags containing the query)
./notes.py search "bug"

# Verbose search results
./notes.py search "meeting" --verbose
```

### Edit a Note

```bash
# Update content
./notes.py edit 1 --content "Updated note content"

# Update tags
./notes.py edit 1 --tags bug,fixed,backend

# Update both
./notes.py edit 1 --content "Fixed the bug" --tags bug,fixed
```

### Delete a Note

```bash
# Delete with confirmation prompt
./notes.py delete 1

# Force delete (skip confirmation)
./notes.py delete 1 --force
./notes.py delete 1 -f
```

### Work with Tags

```bash
# List all tags
./notes.py tags

# Show all notes with a specific tag
./notes.py tags --tag bug

# Verbose output for tagged notes
./notes.py tags --tag urgent --verbose
```

### View Statistics

```bash
# Show notes statistics
./notes.py stats
```

## Examples

### Typical Workflow

```bash
# Add a quick note about a bug
./notes.py add "Users can't login with special characters in password" --tags bug,urgent,auth

# Add a meeting note
./notes.py add "Q1 Planning: Focus on user authentication and API redesign" --tags meeting,planning

# Search for authentication-related notes
./notes.py search "auth"

# List all urgent items
./notes.py tags --tag urgent

# Mark bug as fixed
./notes.py edit 1 --content "Fixed: Users can now login with special characters" --tags bug,fixed,auth

# View statistics
./notes.py stats

# Clean up old notes
./notes.py delete 1 --force
```

### Developer Use Cases

**Bug Tracking:**
```bash
./notes.py add "NPE in UserService.validateEmail()" --tags bug,backend
./notes.py add "CSS overflow issue on mobile" --tags bug,frontend,css
./notes.py tags --tag bug  # Review all bugs
```

**Learning & Documentation:**
```bash
./notes.py add "Python decorators: @wraps preserves metadata" --tags python,til
./notes.py add "SQL: Use EXPLAIN ANALYZE for query performance" --tags sql,performance,til
./notes.py search "til"  # Today I Learned
```

**Task Management:**
```bash
./notes.py add "Refactor authentication module" --tags todo,refactor
./notes.py add "Write unit tests for payment service" --tags todo,testing
./notes.py add "Update API documentation" --tags todo,docs
./notes.py tags --tag todo  # See all tasks
```

**Meeting Notes:**
```bash
./notes.py add "Sprint planning: 15 story points, focus on API endpoints" --tags meeting,sprint
./notes.py add "1-on-1 with manager: discuss career growth" --tags meeting,personal
```

## Storage

Notes are stored in a SQLite database located at:
```
~/.terminal-notes/notes.db
```

You can specify a custom database location:
```bash
./notes.py --db /path/to/custom/notes.db list
```

## Architecture

```
terminal-notes-pad/
├── notes.py           # Main CLI interface
├── notes_manager.py   # Business logic for note operations
├── database.py        # SQLite database operations
├── requirements.txt   # Dependencies (none!)
└── README.md         # This file
```

### Database Schema

```sql
CREATE TABLE notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content TEXT NOT NULL,
    tags TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Command Reference

| Command | Description | Options |
|---------|-------------|---------|
| `add` | Add a new note | `--tags, -t` |
| `list` | List all notes | `--limit, -l`, `--verbose, -v` |
| `show` | Show a specific note | None |
| `search` | Search notes | `--verbose, -v` |
| `edit` | Edit a note | `--content, -c`, `--tags, -t` |
| `delete` | Delete a note | `--force, -f` |
| `tags` | List tags or filter by tag | `--tag`, `--verbose, -v` |
| `stats` | Show statistics | None |

## Tips & Tricks

1. **Quick Capture**: Create a shell function for even faster note-taking:
   ```bash
   note() { notes add "$*"; }
   ```
   Then use: `note This is my quick thought`

2. **Daily Standup**: Tag your daily updates and review them later:
   ```bash
   ./notes.py add "Completed user auth, working on API" --tags standup,$(date +%Y-%m-%d)
   ```

3. **Code Snippets**: Store useful code snippets:
   ```bash
   ./notes.py add "Git: undo last commit: git reset --soft HEAD~1" --tags git,snippet
   ```

4. **Project-Specific Notes**: Use custom database for each project:
   ```bash
   alias project-notes='notes --db ~/projects/myapp/.notes.db'
   ```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available under the MIT License.

## FAQ

**Q: Where are my notes stored?**
A: By default, notes are stored in `~/.terminal-notes/notes.db`. You can use `--db` to specify a custom location.

**Q: Can I sync notes across machines?**
A: The database is a single SQLite file. You can sync it using cloud storage (Dropbox, Google Drive, etc.) or version control.

**Q: How do I backup my notes?**
A: Simply copy the `~/.terminal-notes/notes.db` file to a safe location.

**Q: Can I export notes?**
A: The database is SQLite format. You can use any SQLite browser or write a simple export script.

**Q: Does this work on Windows?**
A: Yes! Python and SQLite work on Windows. Just use `python notes.py` instead of `./notes.py`.

## Roadmap

- [ ] Export notes to Markdown/JSON
- [ ] Import from other note formats
- [ ] Note encryption for sensitive data
- [ ] Rich text formatting in notes
- [ ] Note attachments/links
- [ ] Due dates and reminders
- [ ] Note templates

---

**Happy note-taking!** 🚀

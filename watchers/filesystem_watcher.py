"""
File System Watcher for AI Employee

This watcher monitors a "drop folder" for new files.
When a file is added, it creates an action file in Needs_Action
for the AI to process.

Perfect for Bronze Tier - simple, local, no API setup required.
"""

import os
import time
import shutil
import hashlib
from pathlib import Path
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent

# Add parent directory to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent))

from base_watcher import BaseWatcher, create_frontmatter


class FileDropHandler(FileSystemEventHandler):
    """
    Handles file system events for the drop folder.
    """
    
    def __init__(self, vault_path: str, drop_folder: str):
        """
        Initialize the handler.
        
        Args:
            vault_path: Path to the Obsidian vault
            drop_folder: Path to the drop folder to monitor
        """
        self.vault_path = Path(vault_path)
        self.drop_folder = Path(drop_folder)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.processed_files: set = set()
        
        # Ensure folders exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.drop_folder.mkdir(parents=True, exist_ok=True)
    
    def on_created(self, event):
        """
        Handle file creation events.
        
        Args:
            event: File system event
        """
        if event.is_directory:
            return
        
        source_path = Path(event.src_path)
        
        # Skip hidden files and temporary files
        if source_path.name.startswith('.') or source_path.suffix == '.tmp':
            return
        
        # Wait a moment for file to be fully written
        time.sleep(0.5)
        
        self.process_file(source_path)
    
    def process_file(self, source_path: Path):
        """
        Process a newly dropped file.
        
        Args:
            source_path: Path to the new file
        """
        try:
            # Generate unique ID
            file_hash = self.hash_file(source_path)
            unique_id = file_hash[:8]
            
            # Skip if already processed
            if unique_id in self.processed_files:
                return
            
            # Copy file to vault
            dest_path = self.needs_action / f"FILE_{source_path.name}"
            
            # Handle name conflicts
            counter = 1
            while dest_path.exists():
                stem = source_path.stem
                suffix = source_path.suffix
                dest_path = self.needs_action / f"FILE_{stem}_{counter}{suffix}"
                counter += 1
            
            shutil.copy2(source_path, dest_path)
            
            # Create metadata action file
            action_file = self.create_action_metadata(source_path, dest_path, unique_id)
            
            self.processed_files.add(unique_id)
            print(f"[FileSystemWatcher] Created action file: {action_file.name}")
            
        except Exception as e:
            print(f"[FileSystemWatcher] Error processing file {source_path}: {e}")
    
    def hash_file(self, file_path: Path) -> str:
        """
        Generate MD5 hash of a file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            MD5 hash string
        """
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def create_action_metadata(self, source: Path, dest: Path, unique_id: str) -> Path:
        """
        Create metadata .md file for the dropped file.

        Args:
            source: Original file path
            dest: Copied file path in vault
            unique_id: Unique identifier

        Returns:
            Path to the created metadata file
        """
        file_size = source.stat().st_size
        timestamp = datetime.now().isoformat()
        
        # Read the original file content
        try:
            file_content = source.read_text(encoding='utf-8', errors='replace')
            # Truncate if too long (max 2000 chars for preview)
            if len(file_content) > 2000:
                content_preview = file_content[:2000] + "\n\n...(truncated)"
            else:
                content_preview = file_content
        except Exception as e:
            content_preview = f"Error reading file: {e}"

        frontmatter = create_frontmatter(
            type="file_drop",
            original_name=source.name,
            file_path=str(dest),
            size=file_size,
            received=timestamp,
            status="pending",
            unique_id=unique_id
        )

        content = f"""{frontmatter}

## File Dropped for Processing

**Original Name:** {source.name}
**Size:** {self.format_size(file_size)}
**Location:** `{dest.name}`

## File Content

```
{content_preview}
```

## Suggested Actions

- [ ] Read and analyze file content above
- [ ] Categorize the file
- [ ] Take appropriate action based on content
- [ ] Provide answer/response if needed
- [ ] Move to /Done when complete

---
*Detected by FileSystemWatcher at {timestamp}*
"""

        # Create metadata file
        meta_path = dest.with_suffix('.md')
        meta_path.write_text(content, encoding='utf-8')

        return meta_path
    
    def format_size(self, size: int) -> str:
        """
        Format file size in human-readable format.
        
        Args:
            size: Size in bytes
            
        Returns:
            Formatted size string
        """
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024:
                return f"{size:.2f} {unit}"
            size /= 1024
        return f"{size:.2f} TB"


class FileSystemWatcher(BaseWatcher):
    """
    Watcher that monitors a drop folder for new files.
    """
    
    def __init__(self, vault_path: str, drop_folder: Optional[str] = None, check_interval: int = 30):
        """
        Initialize the file system watcher.
        
        Args:
            vault_path: Path to the Obsidian vault
            drop_folder: Path to drop folder (default: vault/Inbox/Drop)
            check_interval: Check interval (not used, watchdog is event-driven)
        """
        # Initialize with dummy interval (watchdog is event-driven)
        super().__init__(vault_path, check_interval=1)
        
        self.drop_folder = Path(drop_folder) if drop_folder else self.vault_path / 'Inbox' / 'Drop'
        self.drop_folder.mkdir(parents=True, exist_ok=True)
        
        self.logger.info(f"Monitoring drop folder: {self.drop_folder}")
    
    def check_for_updates(self):
        """
        Not used - watchdog is event-driven.
        """
        return []
    
    def create_action_file(self, item):
        """
        Not used - handled by FileDropHandler.
        """
        return None
    
    def run(self):
        """
        Run the file system watcher using watchdog.
        """
        self.logger.info(f"Starting FileSystemWatcher on {self.drop_folder}")
        
        event_handler = FileDropHandler(str(self.vault_path), str(self.drop_folder))
        observer = Observer()
        observer.schedule(event_handler, str(self.drop_folder), recursive=False)
        observer.start()
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            observer.stop()
            self.logger.info("FileSystemWatcher stopped")
        
        observer.join()


def main():
    """
    Main entry point for running the watcher standalone.
    """
    import argparse
    
    parser = argparse.ArgumentParser(description='File System Watcher for AI Employee')
    parser.add_argument(
        '--vault', '-v',
        default=str(Path(__file__).parent.parent / 'AI_Employee_Vault'),
        help='Path to Obsidian vault'
    )
    parser.add_argument(
        '--drop-folder', '-d',
        default=None,
        help='Path to drop folder (default: vault/Inbox/Drop)'
    )
    
    args = parser.parse_args()
    
    watcher = FileSystemWatcher(
        vault_path=args.vault,
        drop_folder=args.drop_folder
    )
    
    print(f"📁 FileSystemWatcher started")
    print(f"📂 Drop folder: {watcher.drop_folder}")
    print(f"💡 Drop files here to trigger AI processing")
    print(f"Press Ctrl+C to stop\n")
    
    watcher.run()


if __name__ == '__main__':
    main()

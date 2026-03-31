"""
Base Watcher Module for AI Employee

This module provides the abstract base class for all watcher scripts.
Watchers monitor external sources (Gmail, WhatsApp, filesystems, etc.)
and create actionable .md files in the Needs_Action folder.
"""

import time
import logging
from pathlib import Path
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Any, Optional
import hashlib


class BaseWatcher(ABC):
    """
    Abstract base class for all AI Employee watchers.
    
    All watchers follow the same pattern:
    1. Check for updates from their data source
    2. Create .md action files in the Needs_Action folder
    3. Track processed items to avoid duplicates
    """
    
    def __init__(self, vault_path: str, check_interval: int = 60):
        """
        Initialize the watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root
            check_interval: Seconds between checks (default: 60)
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.check_interval = check_interval
        self.processed_ids: set = set()
        
        # Setup logging
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.INFO)
        
        # Create handler if none exists
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
        
        # Ensure Needs_Action folder exists
        self.needs_action.mkdir(parents=True, exist_ok=True)
        
        self.logger.info(f"Initialized {self.__class__.__name__}")
    
    @abstractmethod
    def check_for_updates(self) -> List[Any]:
        """
        Check the data source for new items to process.
        
        Returns:
            List of new items that need action
        """
        pass
    
    @abstractmethod
    def create_action_file(self, item: Any) -> Optional[Path]:
        """
        Create a .md action file in the Needs_Action folder.
        
        Args:
            item: The item to create an action file for
            
        Returns:
            Path to the created file, or None if creation failed
        """
        pass
    
    def generate_unique_id(self, item: Any) -> str:
        """
        Generate a unique ID for an item to track processed items.
        
        Args:
            item: The item to generate ID for
            
        Returns:
            Unique string ID
        """
        # Default implementation uses hash of string representation
        item_str = str(item)
        return hashlib.md5(item_str.encode()).hexdigest()
    
    def file_exists(self, prefix: str, unique_id: str) -> bool:
        """
        Check if an action file already exists for this item.
        
        Args:
            prefix: File prefix (e.g., 'EMAIL', 'WHATSAPP')
            unique_id: Unique identifier for the item
            
        Returns:
            True if file exists, False otherwise
        """
        pattern = f"{prefix}_{unique_id}*.md"
        return len(list(self.needs_action.glob(pattern))) > 0
    
    def run(self):
        """
        Main run loop for the watcher.
        
        Continuously checks for updates and creates action files.
        Runs until interrupted (Ctrl+C).
        """
        self.logger.info(f"Starting {self.__class__.__name__} (interval: {self.check_interval}s)")
        
        try:
            while True:
                try:
                    items = self.check_for_updates()
                    
                    if items:
                        self.logger.info(f"Found {len(items)} new item(s)")
                        
                    for item in items:
                        try:
                            unique_id = self.generate_unique_id(item)
                            
                            if unique_id in self.processed_ids:
                                self.logger.debug(f"Skipping already processed item: {unique_id}")
                                continue
                            
                            action_file = self.create_action_file(item)
                            
                            if action_file:
                                self.processed_ids.add(unique_id)
                                self.logger.info(f"Created action file: {action_file.name}")
                        
                        except Exception as e:
                            self.logger.error(f"Error processing item: {e}")
                    
                except Exception as e:
                    self.logger.error(f"Error in check cycle: {e}")
                
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info(f"Stopping {self.__class__.__name__}")
        except Exception as e:
            self.logger.error(f"Fatal error: {e}")
            raise


def create_frontmatter(**kwargs) -> str:
    """
    Create YAML frontmatter for action files.
    
    Args:
        **kwargs: Key-value pairs for frontmatter
        
    Returns:
        Formatted YAML frontmatter string
    """
    lines = ["---"]
    for key, value in kwargs.items():
        if isinstance(value, datetime):
            value = value.isoformat()
        elif isinstance(value, bool):
            value = str(value).lower()
        lines.append(f"{key}: {value}")
    lines.append("---")
    return "\n".join(lines)

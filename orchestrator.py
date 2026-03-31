"""
Orchestrator for AI Employee (Bronze Tier)

The orchestrator monitors the Needs_Action folder and triggers
Qwen Code to process pending items. It implements the "Ralph Wiggum"
pattern to keep the AI working until tasks are complete.

Usage:
    python orchestrator.py --vault /path/to/vault
"""

import os
import sys
import time
import logging
import subprocess
import argparse
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Tuple
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Orchestrator:
    """
    Main orchestrator for the AI Employee.
    
    Monitors the Needs_Action folder and triggers Qwen Code
    to process pending items.
    """
    
    def __init__(
        self,
        vault_path: str,
        check_interval: int = 30,
        max_iterations: int = 10,
        dry_run: bool = False
    ):
        """
        Initialize the orchestrator.
        
        Args:
            vault_path: Path to the Obsidian vault
            check_interval: Seconds between checks
            max_iterations: Max Ralph Wiggum iterations per task
            dry_run: If True, log actions without executing
        """
        self.vault_path = Path(vault_path)
        self.check_interval = check_interval
        self.max_iterations = max_iterations
        self.dry_run = dry_run
        
        # Folders
        self.needs_action = self.vault_path / 'Needs_Action'
        self.plans = self.vault_path / 'Plans'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'
        
        # Ensure folders exist
        for folder in [self.plans, self.pending_approval, self.approved, self.done, self.logs]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self.logger = logging.getLogger('Orchestrator')
        self.logger.setLevel(logging.INFO)
        
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
        
        # State tracking
        self.processing_files: set = set()
        self.current_log: List[dict] = []
        
        self.logger.info(f"Initialized Orchestrator for vault: {self.vault_path}")
        if self.dry_run:
            self.logger.warning("DRY RUN MODE - No actions will be executed")
    
    def get_pending_files(self) -> List[Path]:
        """
        Get all .md files in Needs_Action folder.
        
        Returns:
            List of pending file paths
        """
        if not self.needs_action.exists():
            return []
        
        return list(self.needs_action.glob('*.md'))
    
    def read_file_content(self, file_path: Path) -> str:
        """
        Read content of a file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            File content as string
        """
        try:
            return file_path.read_text(encoding='utf-8')
        except Exception as e:
            self.logger.error(f"Error reading {file_path}: {e}")
            return ""
    
    def create_plan_file(self, task_name: str, objective: str) -> Path:
        """
        Create a Plan.md file for tracking task progress.
        
        Args:
            task_name: Name of the task
            objective: Task objective description
            
        Returns:
            Path to the created plan file
        """
        timestamp = datetime.now().isoformat()
        plan_name = f"PLAN_{task_name}_{timestamp[:10]}.md"
        plan_path = self.plans / plan_name
        
        content = f"""---
created: {timestamp}
status: in_progress
objective: {objective}
iterations: 0
max_iterations: {self.max_iterations}
---

# Plan: {task_name}

## Objective
{objective}

## Steps

- [ ] Analyze the input files
- [ ] Create action plan
- [ ] Execute actions (or request approval)
- [ ] Update Dashboard
- [ ] Move files to /Done

## Iteration Log

*Tracking progress via Ralph Wiggum pattern*

---
*Created by Orchestrator at {timestamp}*
"""
        plan_path.write_text(content, encoding='utf-8')
        return plan_path
    
    def update_dashboard(self, action: str, details: str):
        """
        Update the Dashboard.md with recent activity.
        
        Args:
            action: Type of action taken
            details: Details of the action
        """
        dashboard_path = self.vault_path / 'Dashboard.md'
        
        if not dashboard_path.exists():
            self.logger.warning(f"Dashboard not found: {dashboard_path}")
            return
        
        try:
            content = dashboard_path.read_text(encoding='utf-8')
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
            
            # Add to recent activity section
            activity_entry = f"- [{timestamp}] {action}: {details}\n"
            
            # Find the recent activity section and add entry
            if "## ⏰ Recent Activity" in content:
                content = content.replace(
                    "## ⏰ Recent Activity\n\n*No recent activity*",
                    f"## ⏰ Recent Activity\n\n{activity_entry}"
                )
            elif "*No recent activity*" in content:
                content = content.replace(
                    "*No recent activity*",
                    activity_entry.strip()
                )
            else:
                # Insert after the header
                content = content.replace(
                    "## ⏰ Recent Activity\n",
                    f"## ⏰ Recent Activity\n\n{activity_entry}"
                )
            
            # Update last_updated
            content = content.replace(
                "last_updated: ",
                f"last_updated: {timestamp}\nold_"
            ).replace("old_", "")
            
            if not self.dry_run:
                dashboard_path.write_text(content, encoding='utf-8')
            
            self.logger.info(f"Updated Dashboard: {action}")
            
        except Exception as e:
            self.logger.error(f"Error updating Dashboard: {e}")
    
    def log_action(
        self,
        action_type: str,
        actor: str,
        target: str,
        parameters: dict,
        result: str
    ):
        """
        Log an action to the audit log.
        
        Args:
            action_type: Type of action
            actor: Who/what performed the action
            target: Target of the action
            parameters: Action parameters
            result: Result of the action
        """
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "action_type": action_type,
            "actor": actor,
            "target": target,
            "parameters": parameters,
            "result": result
        }
        
        self.current_log.append(log_entry)
        
        # Write to daily log file
        log_file = self.logs / f"{datetime.now().strftime('%Y-%m-%d')}.json"
        
        try:
            if log_file.exists():
                import json
                existing = json.loads(log_file.read_text(encoding='utf-8'))
                existing.append(log_entry)
                log_file.write_text(json.dumps(existing, indent=2), encoding='utf-8')
            else:
                import json
                log_file.write_text(json.dumps([log_entry], indent=2), encoding='utf-8')
        except Exception as e:
            self.logger.error(f"Error writing log: {e}")
    
    def trigger_qwen_code(self, task_file: Path, plan_file: Path) -> bool:
        """
        Trigger Qwen Code to process a task file.

        This uses the Ralph Wiggum pattern - Qwen Code will be
        prompted to work until the task is complete.

        Args:
            task_file: Path to the task file in Needs_Action
            plan_file: Path to the plan file

        Returns:
            True if task completed successfully
        """
        self.logger.info(f"Triggering Qwen Code for: {task_file.name}")

        # Read task content
        task_content = self.read_file_content(task_file)

        # Create the prompt for Qwen Code
        prompt = f"""
You are the AI Employee (Bronze Tier) powered by Qwen Code.
Your task is to process files in the Obsidian vault and take appropriate actions.

VAULT PATH: {self.vault_path}

TASK FILE: {task_file.name}
TASK CONTENT:
{task_content}

PLAN FILE: {plan_file}

INSTRUCTIONS:
1. Read the task file content above (including the "File Content" section)
2. Analyze what action is needed based on the Company_Handbook rules
3. Create or update the Plan file with your step-by-step approach
4. If the task requires approval (payments >$100, new contacts, sensitive actions):
   - Create an approval request file in /Pending_Approval
   - Do NOT take the action yourself
5. If the task can be auto-approved:
   - Take the action
   - Log it in the daily log file
6. **IMPORTANT: Update Dashboard.md with the ACTUAL ANSWER/RESULT**
   - For questions: Write the answer clearly in Recent Activity
   - For tasks: Write what was accomplished
   - Example: "Answered: Who is X? → Y is X" or "Calculated: 2+2 = 4"
7. When COMPLETE, move the task file from /Needs_Action to /Done

RULES FROM Company_Handbook:
- Always be polite and professional
- Flag payments over $500 for approval
- Never initiate payments to new recipients without approval
- Log all actions with SPECIFIC details
- Move completed tasks to /Done
- **ALWAYS provide visible output - never complete a task without recording the answer**

Begin processing now. Think step by step.
"""
        
        if self.dry_run:
            self.logger.info(f"[DRY RUN] Would trigger Qwen Code with prompt")
            self.logger.debug(f"Prompt:\n{prompt}")
            return True
        
        # Write prompt to a temporary file for Qwen Code
        prompt_file = self.vault_path / '.qwen_prompt.md'
        prompt_file.write_text(prompt, encoding='utf-8')
        
        # Log the action
        self.log_action(
            action_type="ai_processing_triggered",
            actor="orchestrator",
            target=str(task_file),
            parameters={"plan": str(plan_file)},
            result="executing"
        )
        
        print(f"\n{'='*60}")
        print(f"🤖 QWEN CODE TASK TRIGGERED")
        print(f"{'='*60}")
        print(f"Task: {task_file.name}")
        print(f"Plan: {plan_file.name}")
        print(f"\n📝 Prompt written to: {prompt_file}")
        print(f"\n🚀 Calling Qwen Code CLI automatically...")
        print(f"{'='*60}\n")
        
        # Call Qwen Code CLI automatically
        try:
            import subprocess
            import shutil
            
            # Find qwen executable path
            qwen_path = shutil.which("qwen")
            if not qwen_path:
                # Try running through cmd.exe on Windows
                qwen_cmd = "qwen"
                use_shell = True
            else:
                qwen_cmd = qwen_path
                use_shell = False
            
            # Run Qwen Code with the prompt file using -p flag for non-interactive mode
            # -y flag for auto-approve (Yolo mode) so it doesn't ask for confirmation
            result = subprocess.run(
                f"{qwen_cmd} -p \"{str(prompt_file)}\" -y" if use_shell else [qwen_cmd, "-p", str(prompt_file), "-y"],
                capture_output=True,
                text=True,
                cwd=str(self.vault_path),  # Run from vault directory
                shell=use_shell,  # Use shell on Windows to inherit PATH
                timeout=300  # 5 minute timeout
            )
            
            # Log the result
            if result.returncode == 0:
                self.logger.info(f"Qwen Code completed successfully")
                self.log_action(
                    action_type="ai_processing_completed",
                    actor="qwen_code",
                    target=str(task_file),
                    parameters={"returncode": result.returncode},
                    result="success"
                )
                print(f"✅ Qwen Code completed successfully!")
                return True
            else:
                self.logger.error(f"Qwen Code failed with code {result.returncode}")
                self.logger.error(f"stderr: {result.stderr}")
                self.log_action(
                    action_type="ai_processing_failed",
                    actor="qwen_code",
                    target=str(task_file),
                    parameters={"returncode": result.returncode, "stderr": result.stderr[:200]},
                    result="failed"
                )
                print(f"❌ Qwen Code failed: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            self.logger.error("Qwen Code timed out (5 minutes)")
            self.log_action(
                action_type="ai_processing_timeout",
                actor="qwen_code",
                target=str(task_file),
                parameters={"timeout": 300},
                result="timeout"
            )
            print(f"❌ Qwen Code timed out!")
            return False
            
        except FileNotFoundError:
            self.logger.error("qwen command not found. Please install Qwen Code CLI.")
            self.log_action(
                action_type="ai_processing_error",
                actor="orchestrator",
                target=str(task_file),
                parameters={"error": "qwen not found"},
                result="error"
            )
            print(f"❌ qwen CLI not found!")
            print(f"💡 Install Qwen Code CLI or run manually:")
            print(f"   qwen {prompt_file}")
            return False
            
        except Exception as e:
            self.logger.error(f"Error calling Qwen Code: {e}")
            self.log_action(
                action_type="ai_processing_error",
                actor="orchestrator",
                target=str(task_file),
                parameters={"error": str(e)},
                result="error"
            )
            print(f"❌ Error: {e}")
            return False
    
    def check_approved_files(self):
        """
        Check for approved files ready for action.
        
        Files moved to /Approved folder trigger actual actions.
        """
        if not self.approved.exists():
            return
        
        approved_files = list(self.approved.glob('*.md'))
        
        for approved_file in approved_files:
            self.logger.info(f"Processing approved file: {approved_file.name}")
            
            # Read the approval
            content = self.read_file_content(approved_file)
            
            # Log the approval
            self.log_action(
                action_type="approval_processed",
                actor="orchestrator",
                target=str(approved_file),
                parameters={},
                result="pending_implementation"
            )
            
            # For Bronze Tier, we just log that approval was received
            # Actual action execution would be in Silver/Gold tier
            
            self.update_dashboard("Approval received", approved_file.name)
            
            # Move to Done
            if not self.dry_run:
                dest = self.done / approved_file.name
                approved_file.rename(dest)
    
    def process_pending_files(self):
        """
        Process all pending files in Needs_Action.
        """
        pending = self.get_pending_files()
        
        if not pending:
            return
        
        self.logger.info(f"Found {len(pending)} pending file(s)")
        
        for task_file in pending:
            if task_file.name in self.processing_files:
                continue
            
            self.processing_files.add(task_file.name)
            
            try:
                # Create plan file
                plan_file = self.create_plan_file(
                    task_name=task_file.stem,
                    objective=f"Process {task_file.name}"
                )
                
                # Trigger Qwen Code
                self.trigger_qwen_code(task_file, plan_file)
                
            except Exception as e:
                self.logger.error(f"Error processing {task_file.name}: {e}")
                self.processing_files.discard(task_file.name)
    
    def run(self):
        """
        Main run loop for the orchestrator.
        """
        self.logger.info(f"Starting Orchestrator (interval: {self.check_interval}s)")
        print(f"\n🎯 AI Employee Orchestrator (Bronze Tier)")
        print(f"📁 Vault: {self.vault_path}")
        print(f"⏱️  Check interval: {self.check_interval}s")
        print(f"💡 Drop files in: {self.needs_action}")
        if self.dry_run:
            print(f"⚠️  DRY RUN MODE")
        print(f"\nPress Ctrl+C to stop\n")
        
        try:
            while True:
                # Process pending files
                self.process_pending_files()
                
                # Check approved files
                self.check_approved_files()
                
                # Wait for next cycle
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info("Orchestrator stopped by user")
        except Exception as e:
            self.logger.error(f"Fatal error: {e}")
            raise


def main():
    """
    Main entry point.
    """
    parser = argparse.ArgumentParser(
        description='AI Employee Orchestrator (Bronze Tier)'
    )
    parser.add_argument(
        '--vault', '-v',
        default=str(Path(__file__).parent / 'AI_Employee_Vault'),
        help='Path to Obsidian vault'
    )
    parser.add_argument(
        '--interval', '-i',
        type=int,
        default=30,
        help='Check interval in seconds (default: 30)'
    )
    parser.add_argument(
        '--max-iterations', '-m',
        type=int,
        default=10,
        help='Max Ralph Wiggum iterations (default: 10)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Log actions without executing'
    )
    
    args = parser.parse_args()
    
    orchestrator = Orchestrator(
        vault_path=args.vault,
        check_interval=args.interval,
        max_iterations=args.max_iterations,
        dry_run=args.dry_run
    )
    
    orchestrator.run()


if __name__ == '__main__':
    main()

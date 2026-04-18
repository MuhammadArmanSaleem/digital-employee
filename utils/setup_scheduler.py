"""
Windows Task Scheduler Setup for AI Employee (Silver Tier)

This script creates scheduled tasks for:
- Daily Briefing (7 AM weekdays)
- Weekly CEO Briefing (Sunday 10 PM)
- Subscription Audit (1st of every month)

Usage:
    python utils/setup_scheduler.py --setup
    python utils/setup_scheduler.py --remove
"""

import os
import sys
import subprocess
import win32com.client
from pathlib import Path
from datetime import datetime


class TaskSchedulerSetup:
    """
    Setup Windows Task Scheduler for AI Employee.
    """

    def __init__(self, vault_path: str):
        """
        Initialize the scheduler setup.

        Args:
            vault_path: Path to the Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.project_root = Path(__file__).parent.parent
        self.python_exe = sys.executable  # Current Python interpreter

        # Task names
        self.daily_task = "AI_Employee_Daily_Briefing"
        self.weekly_task = "AI_Employee_Weekly_CEO_Briefing"
        self.monthly_task = "AI_Employee_Monthly_Subscription_Audit"

    def _get_uv_run_command(self, script: str, args: str = "") -> str:
        """
        Get full uv run command.

        Args:
            script: Script path relative to project root
            args: Additional arguments

        Returns:
            Full command string
        """
        script_path = self.project_root / script
        return f'"{self.python_exe}" "{script_path}" {args} --vault "{self.vault_path}"'

    def create_daily_briefing_task(self):
        """
        Create daily briefing task (7 AM Mon-Fri).
        """
        try:
            # Create scheduled task using schtasks (more reliable on Windows)
            task_name = self.daily_task
            command = self._get_uv_run_command('orchestrator.py', '--generate-briefing daily')

            # Create XML for the task
            xml_content = f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>AI Employee Daily Briefing - Generates morning priority report</Description>
  </RegistrationInfo>
  <Triggers>
    <CalendarTrigger>
      <StartBoundary>2026-04-06T07:00:00</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByWeek>
        <DaysOfWeek>
          <Monday />
          <Tuesday />
          <Wednesday />
          <Thursday />
          <Friday />
        </DaysOfWeek>
        <WeeksInterval>1</WeeksInterval>
      </ScheduleByWeek>
    </CalendarTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author">
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>HighestAvailable</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowIfStartsOnBatteries>false</DisallowIfStartsOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <AllowHardTerminate>true</AllowHardTerminate>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <IdleSettings>
      <StopOnIdleEnd>false</StopOnIdleEnd>
      <RestartOnIdle>false</RestartOnIdle>
    </IdleSettings>
    <AllowStartOnDemand>true</AllowStartOnDemand>
    <Enabled>true</Enabled>
    <Hidden>false</Hidden>
    <RunOnlyIfIdle>false</RunOnlyIfIdle>
    <WakeToRun>false</WakeToRun>
    <ExecutionTimeLimit>PT1H</ExecutionTimeLimit>
    <Priority>7</Priority>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>{self.python_exe}</Command>
      <Arguments>"{self.project_root / 'orchestrator.py'}" --generate-briefing daily --vault "{self.vault_path}"</Arguments>
      <WorkingDirectory>{self.project_root}</WorkingDirectory>
    </Exec>
  </Actions>
</Task>"""

            # Save XML temporarily
            xml_path = self.project_root / 'temp_daily_task.xml'
            xml_path.write_text(xml_content, encoding='utf-16')

            # Register task
            result = subprocess.run(
                f'schtasks /Create /TN "{task_name}" /XML "{xml_path}" /F',
                shell=True,
                capture_output=True,
                text=True
            )

            # Clean up temp file
            xml_path.unlink()

            if result.returncode == 0:
                print(f"✅ Created: {task_name}")
                print(f"   Schedule: Mon-Fri at 7:00 AM")
                return True
            else:
                print(f"❌ Failed to create {task_name}")
                print(f"   Error: {result.stderr}")
                return False

        except Exception as e:
            print(f"❌ Error creating {task_name}: {e}")
            return False

    def create_weekly_ceo_briefing_task(self):
        """
        Create weekly CEO briefing task (Sunday 10 PM).
        """
        try:
            task_name = self.weekly_task

            # Create XML for the task
            xml_content = f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>AI Employee Weekly CEO Briefing - Comprehensive business audit</Description>
  </RegistrationInfo>
  <Triggers>
    <CalendarTrigger>
      <StartBoundary>2026-04-12T22:00:00</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByWeek>
        <DaysOfWeek>
          <Sunday />
        </DaysOfWeek>
        <WeeksInterval>1</WeeksInterval>
      </ScheduleByWeek>
    </CalendarTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author">
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>HighestAvailable</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowIfStartsOnBatteries>false</DisallowIfStartsOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <AllowHardTerminate>true</AllowHardTerminate>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <IdleSettings>
      <StopOnIdleEnd>false</StopOnIdleEnd>
      <RestartOnIdle>false</RestartOnIdle>
    </IdleSettings>
    <AllowStartOnDemand>true</AllowStartOnDemand>
    <Enabled>true</Enabled>
    <Hidden>false</Hidden>
    <RunOnlyIfIdle>false</RunOnlyIfIdle>
    <WakeToRun>false</WakeToRun>
    <ExecutionTimeLimit>PT2H</ExecutionTimeLimit>
    <Priority>7</Priority>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>{self.python_exe}</Command>
      <Arguments>"{self.project_root / 'orchestrator.py'}" --generate-briefing weekly --vault "{self.vault_path}"</Arguments>
      <WorkingDirectory>{self.project_root}</WorkingDirectory>
    </Exec>
  </Actions>
</Task>"""

            # Save XML temporarily
            xml_path = self.project_root / 'temp_weekly_task.xml'
            xml_path.write_text(xml_content, encoding='utf-16')

            # Register task
            result = subprocess.run(
                f'schtasks /Create /TN "{task_name}" /XML "{xml_path}" /F',
                shell=True,
                capture_output=True,
                text=True
            )

            # Clean up temp file
            xml_path.unlink()

            if result.returncode == 0:
                print(f"✅ Created: {task_name}")
                print(f"   Schedule: Sunday at 10:00 PM")
                return True
            else:
                print(f"❌ Failed to create {task_name}")
                print(f"   Error: {result.stderr}")
                return False

        except Exception as e:
            print(f"❌ Error creating {task_name}: {e}")
            return False

    def create_monthly_subscription_audit_task(self):
        """
        Create monthly subscription audit task (1st of month at 9 AM).
        """
        try:
            task_name = self.monthly_task

            # Create XML for the task
            xml_content = f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>AI Employee Monthly Subscription Audit - Review and optimize subscriptions</Description>
  </RegistrationInfo>
  <Triggers>
    <CalendarTrigger>
      <StartBoundary>2026-05-01T09:00:00</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByMonth>
        <DaysOfMonth>
          <Day>1</Day>
        </DaysOfMonth>
        <Months>
          <January />
          <February />
          <March />
          <April />
          <May />
          <June />
          <July />
          <August />
          <September />
          <October />
          <November />
          <December />
        </Months>
      </ScheduleByMonth>
    </CalendarTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author">
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>HighestAvailable</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowIfStartsOnBatteries>false</DisallowIfStartsOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <AllowHardTerminate>true</AllowHardTerminate>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <IdleSettings>
      <StopOnIdleEnd>false</StopOnIdleEnd>
      <RestartOnIdle>false</RestartOnIdle>
    </IdleSettings>
    <AllowStartOnDemand>true</AllowStartOnDemand>
    <Enabled>true</Enabled>
    <Hidden>false</Hidden>
    <RunOnlyIfIdle>false</RunOnlyIfIdle>
    <WakeToRun>false</WakeToRun>
    <ExecutionTimeLimit>PT1H</ExecutionTimeLimit>
    <Priority>7</Priority>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>{self.python_exe}</Command>
      <Arguments>"{self.project_root / 'utils' / 'audit_logic.py'}" --vault "{self.vault_path}"</Arguments>
      <WorkingDirectory>{self.project_root}</WorkingDirectory>
    </Exec>
  </Actions>
</Task>"""

            # Save XML temporarily
            xml_path = self.project_root / 'temp_monthly_task.xml'
            xml_path.write_text(xml_content, encoding='utf-16')

            # Register task
            result = subprocess.run(
                f'schtasks /Create /TN "{task_name}" /XML "{xml_path}" /F',
                shell=True,
                capture_output=True,
                text=True
            )

            # Clean up temp file
            xml_path.unlink()

            if result.returncode == 0:
                print(f"✅ Created: {task_name}")
                print(f"   Schedule: 1st of every month at 9:00 AM")
                return True
            else:
                print(f"❌ Failed to create {task_name}")
                print(f"   Error: {result.stderr}")
                return False

        except Exception as e:
            print(f"❌ Error creating {task_name}: {e}")
            return False

    def remove_all_tasks(self):
        """
        Remove all scheduled tasks.
        """
        tasks = [self.daily_task, self.weekly_task, self.monthly_task]

        for task_name in tasks:
            try:
                result = subprocess.run(
                    f'schtasks /Delete /TN "{task_name}" /F',
                    shell=True,
                    capture_output=True,
                    text=True
                )

                if result.returncode == 0:
                    print(f"✅ Removed: {task_name}")
                else:
                    print(f"⚠️  Task not found or already removed: {task_name}")
            except Exception as e:
                print(f"❌ Error removing {task_name}: {e}")

    def list_tasks(self):
        """
        List all AI Employee scheduled tasks.
        """
        try:
            result = subprocess.run(
                'schtasks /Query /FO LIST | findstr "TaskName:"',
                shell=True,
                capture_output=True,
                text=True
            )

            tasks = [line for line in result.stdout.split('\n') if 'AI_Employee' in line]

            if tasks:
                print("\n📅 AI Employee Scheduled Tasks:\n")
                for task in tasks:
                    print(f"  {task}")
                print()
            else:
                print("\n⚠️  No AI Employee tasks found\n")

        except Exception as e:
            print(f"❌ Error listing tasks: {e}")


def main():
    """
    Main entry point for scheduler setup.
    """
    import argparse

    parser = argparse.ArgumentParser(description='Windows Task Scheduler Setup')
    parser.add_argument(
        '--vault', '-v',
        default=str(Path(__file__).parent.parent / 'AI_Employee_Vault'),
        help='Path to Obsidian vault'
    )
    parser.add_argument(
        '--setup',
        action='store_true',
        help='Create all scheduled tasks'
    )
    parser.add_argument(
        '--remove',
        action='store_true',
        help='Remove all scheduled tasks'
    )
    parser.add_argument(
        '--list',
        action='store_true',
        help='List current tasks'
    )

    args = parser.parse_args()

    scheduler = TaskSchedulerSetup(vault_path=args.vault)

    if args.list:
        scheduler.list_tasks()
        return

    if args.remove:
        print("\n🗑️  Removing AI Employee scheduled tasks...\n")
        scheduler.remove_all_tasks()
        print("\n✅ All tasks removed\n")
        return

    if args.setup:
        print("\n📅 Setting up AI Employee Scheduled Tasks\n")
        print(f"📁 Vault: {args.vault}")
        print(f"🐍 Python: {sys.executable}\n")

        scheduler.list_tasks()

        print("Creating tasks...\n")

        daily_ok = scheduler.create_daily_briefing_task()
        weekly_ok = scheduler.create_weekly_ceo_briefing_task()
        monthly_ok = scheduler.create_monthly_subscription_audit_task()

        print("\n" + "="*60)
        if daily_ok and weekly_ok and monthly_ok:
            print("✅ All scheduled tasks created successfully!")
        else:
            print("⚠️  Some tasks may have failed to create")
            print("💡 Run as Administrator if you encounter permission errors")
        print("="*60)

        print("\n📅 Task Summary:")
        print(f"  • Daily Briefing: Mon-Fri at 7:00 AM")
        print(f"  • Weekly CEO Briefing: Sunday at 10:00 PM")
        print(f"  • Monthly Subscription Audit: 1st of month at 9:00 AM")
        print("\n💡 To view/edit tasks:")
        print("   1. Open Task Scheduler (taskschd.msc)")
        print("   2. Look for tasks starting with 'AI_Employee_'")
        print("   3. Right-click → Properties to modify\n")
    else:
        parser.print_help()


if __name__ == '__main__':
    main()

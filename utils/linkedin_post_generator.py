"""
LinkedIn Post Generator for AI Employee (Silver Tier)

This script generates business LinkedIn posts from vault data:
- Business_Goals.md achievements
- Recent activity from Dashboard.md
- Completed tasks from Done/ folder
- Revenue milestones

Usage:
    python utils/linkedin_post_generator.py --vault "AI_Employee_Vault"
"""

import os
import sys
import re
import json
import random
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


class LinkedInPostGenerator:
    """
    Generate LinkedIn posts from vault data.
    """

    def __init__(self, vault_path: str):
        """
        Initialize the post generator.

        Args:
            vault_path: Path to the Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.business_goals = self.vault_path / 'Business_Goals.md'
        self.dashboard = self.vault_path / 'Dashboard.md'
        self.done_folder = self.vault_path / 'Done'
        self.logs_folder = self.vault_path / 'Logs'
        self.drafts_folder = self.vault_path / 'Drafts' / 'LinkedIn'
        self.pending_approval = self.vault_path / 'Pending_Approval'

        # Ensure folders exist
        self.drafts_folder.mkdir(parents=True, exist_ok=True)

    def _read_file(self, file_path: Path) -> str:
        """Read file content."""
        if not file_path.exists():
            return ""
        return file_path.read_text(encoding='utf-8')

    def _parse_frontmatter(self, content: str) -> Dict:
        """Parse YAML frontmatter from markdown."""
        import re
        match = re.search(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
        if not match:
            return {}

        frontmatter = {}
        for line in match.group(1).split('\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                frontmatter[key.strip()] = value.strip()

        return frontmatter

    def _get_completed_tasks(self, days: int = 7) -> List[Dict]:
        """
        Get completed tasks from Done/ folder.

        Args:
            days: Number of days to look back

        Returns:
            List of completed task dicts
        """
        if not self.done_folder.exists():
            return []

        tasks = []
        cutoff_date = datetime.now() - timedelta(days=days)

        for file in self.done_folder.glob('*.md'):
            content = self._read_file(file)
            frontmatter = self._parse_frontmatter(content)

            # Try to extract completion date
            completed = frontmatter.get('completed_at', '')
            if completed:
                try:
                    completed_date = datetime.fromisoformat(completed)
                    if completed_date >= cutoff_date:
                        tasks.append({
                            'file': file.name,
                            'type': frontmatter.get('type', 'unknown'),
                            'completed_at': completed,
                            'content': content[:200]  # First 200 chars
                        })
                except:
                    pass

        return tasks

    def _get_revenue_data(self) -> Dict:
        """
        Extract revenue data from logs.

        Returns:
            Revenue statistics
        """
        if not self.logs_folder.exists():
            return {'total': 0, 'this_week': 0, 'transactions': []}

        total_revenue = 0
        this_week_revenue = 0
        transactions = []
        week_ago = datetime.now() - timedelta(days=7)

        for log_file in self.logs_folder.glob('*.json'):
            try:
                logs = json.loads(self._read_file(log_file))
                for entry in logs:
                    if entry.get('action_type') == 'payment_completed':
                        amount = float(entry.get('parameters', {}).get('amount', 0))
                        timestamp = entry.get('timestamp', '')

                        transaction = {
                            'amount': amount,
                            'timestamp': timestamp,
                            'description': entry.get('parameters', {}).get('description', '')
                        }
                        transactions.append(transaction)
                        total_revenue += amount

                        try:
                            txn_date = datetime.fromisoformat(timestamp)
                            if txn_date >= week_ago:
                                this_week_revenue += amount
                        except:
                            pass
            except:
                continue

        return {
            'total': total_revenue,
            'this_week': this_week_revenue,
            'transactions': transactions
        }

    def _get_active_projects(self) -> List[Dict]:
        """
        Get active projects from Business_Goals.md.

        Returns:
            List of active projects
        """
        if not self.business_goals.exists():
            return []

        content = self._read_file(self.business_goals)
        projects = []

        # Parse projects table
        in_projects_section = False
        for line in content.split('\n'):
            if 'Active Projects' in line:
                in_projects_section = True
                continue

            if in_projects_section:
                if line.startswith('|') and 'Project' not in line and '---' not in line:
                    parts = [p.strip() for p in line.split('|') if p.strip()]
                    if len(parts) >= 5:
                        projects.append({
                            'name': parts[1],
                            'status': parts[2],
                            'due_date': parts[3],
                            'budget': parts[4],
                            'progress': parts[5] if len(parts) > 5 else '0%'
                        })
                elif line.startswith('##') and in_projects_section:
                    break

        return projects

    def _generate_achievement_post(self) -> Optional[Dict]:
        """
        Generate achievement-based post from completed tasks.

        Returns:
            Post dict with content and metadata
        """
        tasks = self._get_completed_tasks(days=7)

        if not tasks:
            return None

        # Count tasks by type
        task_types = {}
        for task in tasks:
            task_type = task.get('type', 'unknown')
            task_types[task_type] = task_types.get(task_type, 0) + 1

        # Generate post based on most common task type
        top_type = max(task_types, key=task_types.get)
        count = task_types[top_type]

        post_templates = {
            'file_drop': f"📊 Productivity Update\n\nThis week I completed {count} tasks, focusing on {top_type.replace('_', ' ')}.\n\nConsistency is key to scaling operations. Every task completed is a step toward bigger goals.\n\n#Productivity #Automation #Growth",
            'email': f"📧 Communication Efficiency\n\nProcessed {count} emails this week with an focus on rapid response times.\n\nKey principle: Every client inquiry deserves attention within 24 hours.\n\n#ClientSuccess #Communication #Business",
            'whatsapp_message': f"💬 Real-Time Client Engagement\n\nHandled {count} WhatsApp conversations this week.\n\nQuick response times build trust. Average response time: under 2 hours.\n\n#ClientRelations #Business #Responsiveness",
        }

        content = post_templates.get(top_type,
            f"🎯 Weekly Progress\n\nCompleted {count} tasks this week focused on {top_type.replace('_', ' ')}.\n\nSmall wins compound into big results.\n\n#Progress #Business #Growth"
        )

        return {
            'type': 'achievement',
            'content': content,
            'basis': f"{count} {top_type} tasks completed",
            'confidence': 'high' if count >= 5 else 'medium'
        }

    def _generate_revenue_post(self, revenue_data: Dict) -> Optional[Dict]:
        """
        Generate revenue milestone post.

        Args:
            revenue_data: Revenue statistics

        Returns:
            Post dict
        """
        if revenue_data['this_week'] == 0:
            return None

        # Format amount
        amount = revenue_data['this_week']

        if amount >= 5000:
            content = f"💰 Revenue Milestone\n\nIncredible week generating ${amount:,.0f} in revenue!\n\nThis represents real value delivered to clients and progress toward quarterly goals.\n\nGrateful for the trust our clients place in us.\n\n#Revenue #Milestone #BusinessGrowth"
            confidence = 'high'
        elif amount >= 1000:
            content = f"📈 Strong Week\n\nGenerated ${amount:,.0f} in revenue this week.\n\nEvery dollar represents value delivered to clients.\n\nOn track toward monthly targets.\n\n#Business #Revenue #Progress"
            confidence = 'medium'
        else:
            content = f"💼 Weekly Update\n\nRevenue this week: ${amount:,.0f}\n\nBuilding momentum and focusing on delivering exceptional value to every client.\n\n#Business #Growth #ClientFirst"
            confidence = 'low'

        return {
            'type': 'revenue',
            'content': content,
            'basis': f"${amount:,.0f} revenue this week",
            'confidence': confidence
        }

    def _generate_insight_post(self) -> Optional[Dict]:
        """
        Generate thought leadership/insight post.

        Returns:
            Post dict
        """
        insights = [
            {
                'content': "💡 Automation Insight\n\nThe biggest leverage point in 2026 isn't doing more things—it's automating the right things.\n\nFocus on:\n1. Identifying repetitive, low-judgment tasks\n2. Building systems that handle them reliably\n3. Keeping humans in the loop for decisions\n\nResult: 10x output with same effort.\n\n#Automation #AI #Productivity",
                'topic': 'automation'
            },
            {
                'content': "🎯 Client Success Principle\n\nResponse time matters more than perfection.\n\nClients prefer a good-enough answer in 1 hour over a perfect answer in 24 hours.\n\nSpeed builds trust. Trust builds relationships.\n\n#ClientSuccess #Business #Communication",
                'topic': 'client_relations'
            },
            {
                'content': "📊 Data-Driven Decision Making\n\nTrack everything. Analyze trends. Adjust strategy.\n\nThe businesses that win in 2026 are those that:\n• Know their numbers\n• Understand their bottlenecks\n• Act on insights weekly\n\nWhat gets measured gets improved.\n\n#DataDriven #Business #Strategy",
                'topic': 'strategy'
            }
        ]

        # Pick random insight
        import random
        insight = random.choice(insights)

        return {
            'type': 'insight',
            'content': insight['content'],
            'basis': f"Thought leadership on {insight['topic']}",
            'confidence': 'medium'
        }

    def _generate_celebration_post(self, projects: List[Dict]) -> Optional[Dict]:
        """
        Generate celebration post for project milestones.

        Args:
            projects: Active projects

        Returns:
            Post dict
        """
        # Find projects with high progress
        near_complete = [p for p in projects if p.get('progress', '0%').replace('%', '').isdigit()
                        and int(p['progress'].replace('%', '')) >= 75]

        if not near_complete:
            return None

        project = near_complete[0]
        progress = project['progress']

        content = f"🎉 Project Milestone\n\n{project['name']} is {progress} complete!\n\nDue: {project['due_date']}\n\nExcited to deliver this work and create value for our client.\n\n#ProjectManagement #Milestone #ClientSuccess"

        return {
            'type': 'celebration',
            'content': content,
            'basis': f"{project['name']} at {progress}",
            'confidence': 'high'
        }

    def generate_posts(self, count: int = 3) -> List[Dict]:
        """
        Generate multiple post drafts.

        Args:
            count: Number of posts to generate

        Returns:
            List of post dicts
        """
        posts = []

        # Gather data
        revenue_data = self._get_revenue_data()
        projects = self._get_active_projects()

        # Try different post types
        generators = [
            lambda: self._generate_achievement_post(),
            lambda: self._generate_revenue_post(revenue_data),
            lambda: self._generate_insight_post(),
            lambda: self._generate_celebration_post(projects),
        ]

        # Shuffle to get variety
        import random
        random.shuffle(generators)

        for generator in generators[:count]:
            try:
                post = generator()
                if post:
                    posts.append(post)
            except Exception as e:
                print(f"Error generating post: {e}")

        return posts

    def save_draft(self, post: Dict) -> Path:
        """
        Save post as draft in vault.

        Args:
            post: Post dict

        Returns:
            Path to saved draft file
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        post_type = post.get('type', 'unknown')
        filename = f"LINKEDIN_POST_{post_type}_{timestamp}.md"
        filepath = self.drafts_folder / filename

        content = f"""---
type: linkedin_post_draft
post_type: {post_type}
created: {datetime.now().isoformat()}
status: draft
confidence: {post.get('confidence', 'medium')}
---

# LinkedIn Post Draft

**Type:** {post_type.replace('_', ' ').title()}
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}
**Confidence:** {post.get('confidence', 'medium')}

## Post Content

{post.get('content', '')}

---

## Approval

To approve this post:
1. Review the content above
2. Move this file to `/Approved` folder to publish
3. Or edit the content before approving

## Rejection

Move this file to `/Rejected` to discard.

---
*Generated by AI Employee LinkedIn Post Generator*
"""

        filepath.write_text(content, encoding='utf-8')
        return filepath

    def create_approval_request(self, draft_path: Path) -> Path:
        """
        Create approval request for draft post.

        Args:
            draft_path: Path to draft file

        Returns:
            Path to approval request
        """
        draft_content = self._read_file(draft_path)
        frontmatter = self._parse_frontmatter(draft_content)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"LINKEDIN_POST_APPROVE_{timestamp}.md"
        filepath = self.pending_approval / filename

        content = f"""---
type: approval_request
action: linkedin_post
post_type: {frontmatter.get('post_type', 'unknown')}
created: {datetime.now().isoformat()}
expires: {(datetime.now() + timedelta(days=1)).isoformat()}
status: pending
priority: low
---

## LinkedIn Post Approval Request

A LinkedIn post has been generated and is ready for your review.

**Post Type:** {frontmatter.get('post_type', 'unknown')}
**Confidence:** {frontmatter.get('confidence', 'medium')}
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}

## Post Content

{draft_content.split('## Post Content')[1].split('---')[0].strip() if '## Post Content' in draft_content else draft_content}

## To Approve

Move this file to `/Approved` folder to publish this post.

## To Reject

Move this file to `/Rejected` folder to discard.

## To Edit

Edit the content above and move back to draft for regeneration.

---
*Created by AI Employee at {datetime.now().isoformat()}*
"""

        filepath.write_text(content, encoding='utf-8')
        return filepath


def main():
    """
    Main entry point for LinkedIn post generation.
    """
    import argparse

    parser = argparse.ArgumentParser(description='LinkedIn Post Generator')
    parser.add_argument(
        '--vault', '-v',
        default=str(Path(__file__).parent.parent / 'AI_Employee_Vault'),
        help='Path to Obsidian vault'
    )
    parser.add_argument(
        '--count', '-c',
        type=int,
        default=3,
        help='Number of posts to generate (default: 3)'
    )
    parser.add_argument(
        '--auto-approve',
        action='store_true',
        help='Automatically create approval requests'
    )

    args = parser.parse_args()

    generator = LinkedInPostGenerator(vault_path=args.vault)

    print("\n📱 LinkedIn Post Generator")
    print(f"📁 Vault: {args.vault}")
    print(f"📝 Generating {args.count} post(s)\n")

    # Generate posts
    posts = generator.generate_posts(count=args.count)

    if not posts:
        print("⚠️  No posts generated - not enough data in vault")
        print("💡 Add completed tasks, revenue data, or projects to vault")
        return

    print(f"✅ Generated {len(posts)} post(s):\n")

    for i, post in enumerate(posts, 1):
        print(f"--- Post {i}: {post['type']} ---")
        print(f"Confidence: {post['confidence']}")
        print(f"Basis: {post['basis']}")
        print(f"\n{post['content']}")

        # Save draft
        draft_path = generator.save_draft(post)
        print(f"\n💾 Draft saved: {draft_path.name}")

        # Create approval request
        if args.auto_approve:
            approval_path = generator.create_approval_request(draft_path)
            print(f"📋 Approval request created: {approval_path.name}")

        print("\n")

    print(f"📁 Drafts location: {generator.drafts_folder}")
    print(f"📝 Review in: {generator.pending_approval if args.auto_approve else generator.drafts_folder}")


if __name__ == '__main__':
    main()

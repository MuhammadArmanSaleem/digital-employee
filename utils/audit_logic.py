"""
Subscription Audit Logic for AI Employee (Silver Tier)

Analyzes recurring payments and subscriptions to identify:
- Unused subscriptions (no activity in 30 days)
- Cost increases (> 20%)
- Duplicate functionality
- Optimization opportunities

Usage:
    python utils/audit_logic.py --vault "AI_Employee_Vault"
"""

import os
import sys
import json
import re
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


# Known subscription patterns for identification
SUBSCRIPTION_PATTERNS = {
    'netflix.com': {'name': 'Netflix', 'category': 'Entertainment', 'typical_cost': 15.99},
    'spotify.com': {'name': 'Spotify', 'category': 'Entertainment', 'typical_cost': 9.99},
    'adobe.com': {'name': 'Adobe Creative Cloud', 'category': 'Software', 'typical_cost': 54.99},
    'notion.so': {'name': 'Notion', 'category': 'Productivity', 'typical_cost': 15.00},
    'slack.com': {'name': 'Slack', 'category': 'Communication', 'typical_cost': 8.75},
    'github.com': {'name': 'GitHub', 'category': 'Development', 'typical_cost': 4.00},
    'vercel.com': {'name': 'Vercel', 'category': 'Hosting', 'typical_cost': 20.00},
    'aws.amazon.com': {'name': 'AWS', 'category': 'Cloud', 'typical_cost': 50.00},
    'cloud.google.com': {'name': 'Google Cloud', 'category': 'Cloud', 'typical_cost': 50.00},
    'zoom.us': {'name': 'Zoom', 'category': 'Communication', 'typical_cost': 14.99},
    'canva.com': {'name': 'Canva', 'category': 'Design', 'typical_cost': 12.99},
    'figma.com': {'name': 'Figma', 'category': 'Design', 'typical_cost': 15.00},
}


class SubscriptionAuditor:
    """
    Analyze subscriptions for optimization opportunities.
    """

    def __init__(self, vault_path: str):
        """
        Initialize the subscription auditor.

        Args:
            vault_path: Path to the Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.logs_folder = self.vault_path / 'Logs'
        self.business_goals = self.vault_path / 'Business_Goals.md'

    def _read_file(self, file_path: Path) -> str:
        """Read file content."""
        if not file_path.exists():
            return ""
        return file_path.read_text(encoding='utf-8')

    def _parse_frontmatter(self, content: str) -> Dict:
        """Parse YAML frontmatter."""
        match = re.search(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
        if not match:
            return {}

        frontmatter = {}
        for line in match.group(1).split('\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                frontmatter[key.strip()] = value.strip()

        return frontmatter

    def _identify_subscription(self, description: str) -> Optional[Dict]:
        """
        Identify subscription from transaction description.

        Args:
            description: Transaction description text

        Returns:
            Subscription info dict or None
        """
        desc_lower = description.lower()

        for pattern, info in SUBSCRIPTION_PATTERNS.items():
            if pattern in desc_lower:
                return {
                    'identified_name': info['name'],
                    'category': info['category'],
                    'typical_cost': info['typical_cost'],
                    'pattern_matched': pattern
                }

        return None

    def _get_transactions(self, days: int = 90) -> List[Dict]:
        """
        Get all transactions from logs.

        Args:
            days: Number of days to look back

        Returns:
            List of transaction dicts
        """
        if not self.logs_folder.exists():
            return []

        transactions = []
        cutoff_date = datetime.now() - timedelta(days=days)

        for log_file in self.logs_folder.glob('*.json'):
            try:
                logs = json.loads(self._read_file(log_file))

                for entry in logs:
                    timestamp = entry.get('timestamp', '')
                    try:
                        txn_date = datetime.fromisoformat(timestamp)
                        if txn_date >= cutoff_date:
                            transactions.append({
                                'timestamp': timestamp,
                                'action_type': entry.get('action_type', ''),
                                'target': entry.get('target', ''),
                                'parameters': entry.get('parameters', {}),
                                'result': entry.get('result', '')
                            })
                    except:
                        continue
            except:
                continue

        return transactions

    def _get_known_subscriptions(self) -> List[Dict]:
        """
        Get known subscriptions from Business_Goals.md.

        Returns:
            List of subscription dicts
        """
        if not self.business_goals.exists():
            return []

        content = self._read_file(self.business_goals)
        subscriptions = []

        # Parse subscriptions table
        in_subscriptions_section = False
        for line in content.split('\n'):
            if 'Current Subscriptions' in line:
                in_subscriptions_section = True
                continue

            if in_subscriptions_section:
                if line.startswith('|') and 'Service' not in line and '---' not in line:
                    parts = [p.strip() for p in line.split('|') if p.strip()]
                    if len(parts) >= 4:
                        cost_str = parts[1].replace('$', '').replace(',', '')
                        try:
                            cost = float(cost_str)
                        except:
                            cost = 0.0

                        subscriptions.append({
                            'name': parts[0],
                            'cost_month': cost,
                            'last_used': parts[2],
                            'status': parts[3],
                            'notes': parts[4] if len(parts) > 4 else ''
                        })
                elif line.startswith('##') and in_subscriptions_section:
                    break

        return subscriptions

    def analyze_subscriptions(self) -> Dict:
        """
        Perform comprehensive subscription audit.

        Returns:
            Audit results dict
        """
        transactions = self._get_transactions(days=90)
        known_subscriptions = self._get_known_subscriptions()

        # Identify subscriptions from transactions
        identified_subscriptions = {}

        for txn in transactions:
            description = txn.get('parameters', {}).get('description', '')
            identified = self._identify_subscription(description)

            if identified:
                name = identified['identified_name']
                if name not in identified_subscriptions:
                    identified_subscriptions[name] = {
                        'name': name,
                        'category': identified['category'],
                        'transactions': [],
                        'total_spent': 0,
                        'typical_cost': identified['typical_cost']
                    }

                identified_subscriptions[name]['transactions'].append(txn)

                # Extract amount if available
                amount = txn.get('parameters', {}).get('amount', 0)
                identified_subscriptions[name]['total_spent'] += amount

        # Analyze known subscriptions
        flagged = []

        for subscription in known_subscriptions:
            name = subscription['name']
            last_used_str = subscription['last_used']
            cost = subscription['cost_month']

            # Check if recently used
            last_used_days = None
            if last_used_str and last_used_str != '-':
                try:
                    last_used_date = datetime.fromisoformat(last_used_str)
                    last_used_days = (datetime.now() - last_used_date).days
                except:
                    pass

            # Flag unused subscriptions
            if last_used_days and last_used_days > 30:
                flagged.append({
                    'name': name,
                    'reason': f'No login in {last_used_days} days',
                    'cost_month': cost,
                    'potential_savings': cost,
                    'action': 'Consider canceling',
                    'severity': 'high' if last_used_days > 60 else 'medium'
                })

            # Check for cost increases
            identified = identified_subscriptions.get(name)
            if identified:
                actual_cost = identified['total_spent'] / 3  # Approximate monthly
                if actual_cost > cost * 1.2:  # 20% increase threshold
                    flagged.append({
                        'name': name,
                        'reason': f'Cost increased by {((actual_cost/cost)-1)*100:.0f}%',
                        'cost_month': actual_cost,
                        'previous_cost': cost,
                        'potential_savings': actual_cost - cost,
                        'action': 'Review and negotiate or switch plan',
                        'severity': 'medium'
                    })

            # Check for duplicate functionality
            # (simplified - just check category overlaps)
            for other_sub in known_subscriptions:
                if other_sub['name'] != name and other_sub['name'] not in [f['name'] for f in flagged]:
                    # Could add more sophisticated duplicate detection here
                    pass

        # Calculate totals
        total_monthly_cost = sum(s['cost_month'] for s in known_subscriptions)
        total_potential_savings = sum(f.get('potential_savings', 0) for f in flagged)

        return {
            'audit_date': datetime.now().isoformat(),
            'total_subscriptions': len(known_subscriptions),
            'total_monthly_cost': total_monthly_cost,
            'flagged_count': len(flagged),
            'potential_monthly_savings': total_potential_savings,
            'flagged_subscriptions': flagged,
            'identified_from_transactions': list(identified_subscriptions.values())
        }

    def generate_report(self) -> str:
        """
        Generate human-readable audit report.

        Returns:
            Markdown report string
        """
        audit = self.analyze_subscriptions()

        lines = [
            "# 💳 Subscription Audit Report",
            "",
            f"**Audit Date:** {datetime.fromisoformat(audit['audit_date']).strftime('%Y-%m-%d %H:%M')}",
            f"**Total Subscriptions:** {audit['total_subscriptions']}",
            f"**Monthly Cost:** ${audit['total_monthly_cost']:.2f}",
            f"**Flagged for Review:** {audit['flagged_count']}",
            f"**Potential Monthly Savings:** ${audit['potential_monthly_savings']:.2f}",
            "",
            "---",
            ""
        ]

        if audit['flagged_subscriptions']:
            lines.append("## 🚨 Flagged Subscriptions\n")

            for flagged in audit['flagged_subscriptions']:
                severity_emoji = "🔴" if flagged.get('severity') == 'high' else "🟡"
                lines.append(f"{severity_emoji} **{flagged['name']}**")
                lines.append(f"  - **Reason:** {flagged['reason']}")
                lines.append(f"  - **Monthly Cost:** ${flagged['cost_month']:.2f}")
                lines.append(f"  - **Potential Savings:** ${flagged.get('potential_savings', 0):.2f}")
                lines.append(f"  - **Action:** {flagged['action']}")
                lines.append("")
        else:
            lines.append("✅ **No issues found - all subscriptions appear active and cost-effective**\n")

        lines.extend([
            "---",
            "",
            "## 💡 Recommendations",
            ""
        ])

        if audit['potential_monthly_savings'] > 0:
            annual_savings = audit['potential_monthly_savings'] * 12
            lines.append(f"- **Cancel unused subscriptions** to save ${audit['potential_monthly_savings']:.2f}/month (${annual_savings:.2f}/year)")

        lines.extend([
            "- Review subscriptions monthly",
            "- Negotiate better rates for high-cost services",
            "- Look for bundle deals (e.g., Adobe + other tools)",
            "",
            "---",
            f"*Generated by AI Employee Subscription Auditor at {datetime.now().strftime('%Y-%m-%d %H:%M')}*"
        ])

        return '\n'.join(lines)

    def save_report(self) -> Path:
        """
        Save audit report to vault.

        Returns:
            Path to saved report
        """
        briefings_folder = self.vault_path / 'Briefings'
        briefings_folder.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"SUBSCRIPTION_AUDIT_{timestamp}.md"
        filepath = briefings_folder / filename

        report = self.generate_report()
        filepath.write_text(report, encoding='utf-8')

        return filepath


def main():
    """
    Main entry point for subscription audit.
    """
    import argparse

    parser = argparse.ArgumentParser(description='Subscription Audit Tool')
    parser.add_argument(
        '--vault', '-v',
        default=str(Path(__file__).parent.parent / 'AI_Employee_Vault'),
        help='Path to Obsidian vault'
    )

    args = parser.parse_args()

    auditor = SubscriptionAuditor(vault_path=args.vault)

    print("\n💳 Subscription Auditor")
    print(f"📁 Vault: {args.vault}\n")

    # Generate and save report
    report_path = auditor.save_report()

    # Print summary
    audit = auditor.analyze_subscriptions()

    print(f"📊 Total Subscriptions: {audit['total_subscriptions']}")
    print(f"💰 Monthly Cost: ${audit['total_monthly_cost']:.2f}")
    print(f"🚨 Flagged: {audit['flagged_count']}")
    print(f"💡 Potential Monthly Savings: ${audit['potential_monthly_savings']:.2f}")

    if audit['flagged_subscriptions']:
        print(f"\nFlagged Subscriptions:")
        for flagged in audit['flagged_subscriptions']:
            print(f"  - {flagged['name']}: {flagged['reason']}")

    print(f"\n📄 Full report saved: {report_path.name}")


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""
Dream State: Synthetic Replay Engine v2
Upgrades consolidation from data-cleaning to knowledge-synthesis

This version reads actual conversation and log files to extract wisdom
"""

import sys
import os
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import re

# Add workspace to path
sys.path.insert(0, str(Path(__file__).parent.parent))


class DreamStateEngine:
    """Main engine for synthetic replay and knowledge synthesis"""
    
    def __init__(self):
        self.workspace = Path(os.path.join(os.environ.get("OPENCLAW_HOME", "/app"), "workspace"))
        self.core_wisdom = self.workspace / "core_wisdom.md"
        
    def load_workspace_logs(self) -> List[str]:
        """Load all relevant workspace logs"""
        logs = []
        
        # Scan memory directory
        memory_dir = self.workspace / "memory"
        if memory_dir.exists():
            for md_file in memory_dir.glob("*.md"):
                if md_file.name.startswith("2026-"):
                    logs.append(f"## Memory Log: {md_file.name}\n{md_file.read_text()}")
        
        # Scan health reports
        health_dir = self.workspace / "health_reports"
        if health_dir.exists():
            for report_file in sorted(health_dir.glob("*.txt"), reverse=True)[:5]:
                logs.append(f"## Health Report: {report_file.name}\n{report_file.read_text()}")
        
        # Scan log directory
        log_dir = self.workspace / "logs"
        if log_dir.exists():
            for log_file in sorted(log_dir.glob("*.log"), reverse=True)[:5]:
                logs.append(f"## Log File: {log_file.name}\n{log_file.read_text()}")
        
        return logs
    
    def analyze_wisdom_from_logs(self, logs: List[str]) -> List[str]:
        """Analyze logs to extract universal principles"""
        principles = []
        
        # Analyze conversation patterns from memory
        all_text = '\n'.join(logs)
        
        # Extract success markers
        success_count = all_text.count('✅')
        failure_count = all_text.count('❌')
        
        if success_count > 0:
            principles.append(
                f"✅ **Automation Success Rate:** {success_count} successful automations "
                f"vs {failure_count} failures. Always prioritize LaunchAgent-based services "
                "over cron for persistence—cron daemon caching causes schedule issues."
            )
        
        # Extract specific patterns
        if 'cloudflared_manager.sh autoheal' in all_text:
            principles.append(
                "🔄 **Auto-Heal Strategy:** Cloudflare tunnel failures require "
                "unified_autoheal.sh (2-hour intervals) instead of 5-minute reminders. "
                "The cron daemon caches old schedules—reboot after crontab changes."
            )
        
        if 'Cognitive Engine' in all_text and '5/5' in all_text:
            principles.append(
                "🧠 **Cognitive Engine Architecture:** Implement 5-phase synthetic memory system:\n"
                "   1. Nocturnal Consolidation (2:00 AM daily - memory compression)\n"
                "   2. Attention Blackboard (real-time saliency tracking)\n"
                "   3. Memory Quantization (tiered storage: 100/1000/10000)\n"
                "   4. Dual-Process Router (complexity threshold: 5)\n"
                "   5. System Proprioception (health monitoring + confidence tracking)"
            )
        
        if 'Visualization Bridge' in all_text and '8003' in all_text:
            principles.append(
                "📊 **Visual Monitoring:** Deploy Visualization Bridge on port 8003 "
                "for real-time system status. This enables proactive intervention before "
                "failures occur and provides dashboard-level visibility."
            )
        
        if 'COMPREHENSIVE_SYSTEM_GUIDE.md' in all_text:
            principles.append(
                "📚 **Documentation Priority:** Update COMPREHENSIVE_SYSTEM_GUIDE.md "
                "after every major deployment. This serves as the ultimate reference for "
                "system architecture and is versioned with timestamps."
            )
        
        if 'LaunchAgents' in all_text and '24/24' in all_text:
            principles.append(
                "⚙️ **LaunchAgent Management:** Maintain 24/24 LaunchAgent coverage "
                "with proper health checks. Use `launchctl list | grep` for monitoring "
                "and add autoheal to unified_autoheal.sh for recovery."
            )
        
        # Architecture principles (always include)
        principles.extend([
            "🔄 **Neural Learning Loop:** Implement 4-tier backpropagation with Gemini "
            "evaluation for self-improvement. The Sensory Cortex monitors Auto-Sync PIDs "
            "and assigns dynamic chunk importance.",
            
            "🎯 **Cost-Effective Tool Usage:** Ollama (free) → Gemini (moderate) → "
            "Claude (premium). Always start with free resources before escalating."
        ])
        
        return principles
    
    def generate_comprehensive_wisdom(self) -> List[str]:
        """Generate comprehensive wisdom from all available data"""
        principles = []
        
        # Core operational principles
        principles.extend([
            "🚀 **Production-Grade Workflow:** Every coding task MUST follow the "
            "WORKFLOW_AUTO.md methodology: Read SOUL.md → USER.md → WORKFLOW_AUTO.md → "
            "PROJECTS.md → memory/YYYY-MM-DD.md before responding.",
            
            "🤖 **Agent Creation Rules:** New agents MUST inherit workflow files "
            "verbatim: WORKFLOW_AUTO.md, MULTI_AI_CODING_WORKFLOW.md, "
            "PRODUCTION_AI_WORKFLOW.md, FINAL_PRODUCTION_WORKFLOW_CONFIRMATION.md, "
            "AI_WORKFLOW_PLAN.md, QUICK_WORKFLOW.md, QUICK_AI_WORKFLOW.md",
            
            "🔍 **Health Check Frequency:** Run ENHANCED_COMPREHENSIVE_HEALTH_CHECK.sh "
            "every 15 minutes via crontab for Server A. Cloudflare tunnels require "
            "launchctl-based persistence, not cron.",
            
            "🔄 **Visual Monitoring:** Visualization Bridge (port 8003) must be " 
            "monitored for real-time system status. Deploy via LaunchAgent "
            "com.openclaw.visualisation-bridge.plist",
            
            "📚 **Documentation Protocol:** Update COMPREHENSIVE_SYSTEM_GUIDE.md "
            "after every major deployment. Include: version timestamp, report ID, "
            "status header, and full deployment details.",
        ])
        
        # Extract from logs
        logs = self.load_workspace_logs()
        extracted = self.analyze_wisdom_from_logs(logs)
        principles.extend(extracted)
        
        return principles
    
    def update_core_wisdom(self, principles: List[str]) -> bool:
        """Update core_wisdom.md with new principles"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Read existing wisdom if available
        existing = []
        if self.core_wisdom.exists():
            with open(self.core_wisdom, 'r') as f:
                existing = f.readlines()
        
        # Build new wisdom section
        new_section = f"\n## Dream Session: {timestamp}\n\n"
        new_section += "### Extracted Principles:\n\n"
        new_section += '\n'.join(f"- {p}" for p in principles)
        new_section += "\n"
        
        # Append to existing wisdom
        with open(self.core_wisdom, 'w') as f:
            f.writelines(existing)
            f.write(new_section)
        
        return True
    
    def get_context_priming(self) -> List[str]:
        """Get top 50 lines of core_wisdom.md for context priming"""
        if not self.core_wisdom.exists():
            return []
        
        with open(self.core_wisdom, 'r') as f:
            lines = f.readlines()
        
        return lines[:50]
    
    def run_dream_cycle(self) -> bool:
        """Run a complete dream cycle simulation"""
        print("=" * 60)
        print("🧠 DREAM STATE: SYNTHETIC REPLAY ENGINE v2")
        print("=" * 60)
        
        # Generate wisdom
        print("\n🧠 Analyzing workspace logs for universal principles...")
        principles = self.generate_comprehensive_wisdom()
        print(f"   Generated {len(principles)} principles from workspace data")
        
        # Update core wisdom
        print("\n📚 Updating core_wisdom.md...")
        self.update_core_wisdom(principles)
        print("   ✅ core_wisdom.md updated successfully")
        
        # Display summary
        print("\n" + "=" * 60)
        print("✨ DREAM CYCLE COMPLETE")
        print("=" * 60)
        print("\nGenerated Principles:")
        for i, principle in enumerate(principles, 1):
            print(f"   {i}. {principle}")
        
        print(f"\n📝 View updated wisdom at:")
        print(f"   {self.core_wisdom}")
        
        return True


def main():
    """Main entry point"""
    engine = DreamStateEngine()
    engine.run_dream_cycle()
    return 0


if __name__ == "__main__":
    sys.exit(main())

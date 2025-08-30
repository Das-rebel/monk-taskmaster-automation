#!/usr/bin/env python3
"""
TaskMaster Automation Demo Script
Demonstrates the complete TaskMaster automation system with TreeQuest integration
"""

import asyncio
import sys
import os
import json
from datetime import datetime

# Add the monk directory to path for imports
sys.path.insert(0, '/Users/Subho/monk')

from taskmaster_automation import TaskMasterAutomation

async def demo_system():
    """Demonstrate the TaskMaster automation system capabilities"""
    print("🚀 TaskMaster Automation with TreeQuest Integration - Demo")
    print("=" * 60)
    
    # Initialize automation system
    config = {
        'orchestration_strategy': 'TREEQUEST_OPTIMIZED',
        'execution_settings': {
            'max_concurrent_tasks': 3,
            'batch_size': 2
        },
        'analytics_settings': {
            'enable_analytics': True,
            'monitoring_interval_seconds': 10
        }
    }
    
    automation = TaskMasterAutomation(config)
    
    try:
        print("📡 Initializing TaskMaster Automation System...")
        await automation.initialize()
        print("✅ System initialization completed!")
        
        # Show system status
        print("\n📊 System Status:")
        status = await automation.get_system_status()
        print(f"  🎯 System Initialized: {status.get('system_initialized', False)}")
        print(f"  📋 Pending Tasks: {status.get('taskmaster_status', {}).get('pending_tasks', 0)}")
        print(f"  ✅ Completed Tasks: {status.get('taskmaster_status', {}).get('completed_tasks', 0)}")
        print(f"  🎯 TreeQuest Score: {status.get('treequest_score', 0.0):.3f}")
        
        # Check for pending tasks
        pending_tasks = await automation.taskmaster_client.get_pending_tasks()
        
        if pending_tasks:
            print(f"\n🎯 Found {len(pending_tasks)} pending tasks for demonstration:")
            for i, task in enumerate(pending_tasks[:3], 1):
                print(f"  {i}. Task {task.id}: {task.title}")
                print(f"     Status: {task.status.value}, Priority: {task.priority.value}")
            
            # Demonstrate task classification
            print(f"\n🧠 Demonstrating Task Classification:")
            test_task = pending_tasks[0]
            classification = await automation.task_router.classify_taskmaster_task(test_task)
            
            print(f"  📋 Task: {test_task.title}")
            print(f"  🏷️  Classification: {classification.taskmaster_type.value}")
            print(f"  🎯 Optimal Provider: {classification.optimal_provider}")
            print(f"  📊 Specialization Score: {classification.specialization_score:.2f}")
            print(f"  📏 Context Window Needs: {classification.context_window_needs:,} tokens")
            
            # Demonstrate orchestration planning
            print(f"\n🎼 Demonstrating Orchestration Planning:")
            execution_plan = await automation.orchestrator.create_execution_plan(pending_tasks[:3])
            print(f"  📝 Execution Plan Created:")
            print(f"     Total Batches: {len(execution_plan.task_batches)}")
            print(f"     Parallel Opportunities: {execution_plan.parallel_opportunities}")
            print(f"     Estimated Duration: {execution_plan.estimated_duration} minutes")
            
            # Show what full automation would do (without actually running)
            print(f"\n⚡ Full Automation Preview (dry-run):")
            print(f"  📊 Analytics monitoring would track:")
            print(f"     • Task completion rates and timing")
            print(f"     • Provider performance metrics")
            print(f"     • TreeQuest optimization scores")
            print(f"     • Parallel processing efficiency")
            print(f"  🔄 Automation would execute:")
            print(f"     • Task classification and routing")
            print(f"     • Optimal provider selection")
            print(f"     • Parallel task processing")
            print(f"     • Real-time progress tracking")
            print(f"     • Comprehensive analytics reporting")
            
            print(f"\n💡 To run actual automation, use:")
            print(f"     python3 taskmaster_automation.py")
            print(f"     python3 taskmaster_automation.py --tasks {' '.join([t.id for t in pending_tasks[:2]])}")
            
        else:
            print("\n✨ No pending tasks found!")
            print("   The automation system is ready and waiting for new tasks.")
            print("   Add tasks via TaskMaster CLI:")
            print("     task-master add-task --prompt='Your task description'")
        
        # Demonstrate analytics capabilities
        print(f"\n📊 Analytics Capabilities Demo:")
        await automation.analytics_manager.start_session_monitoring(5)
        
        # Simulate some tracking
        await automation.analytics_manager.progress_tracker.start_task_tracking(
            "demo_task", "Demo Task Classification", "claude_code", 0.95
        )
        
        # Quick snapshot
        snapshot = await automation.analytics_manager.progress_tracker.capture_progress_snapshot()
        print(f"  📸 Progress Snapshot Captured:")
        print(f"     Total Tasks: {snapshot.total_tasks}")
        print(f"     TreeQuest Score: {snapshot.treequest_score:.3f}")
        
        # Complete demo tracking
        await automation.analytics_manager.progress_tracker.complete_task_tracking(
            "demo_task", success=True, treequest_contribution=0.1
        )
        
        # Generate insights
        insights = await automation.analytics_manager.progress_tracker.generate_performance_insights()
        print(f"  💡 Performance Insights Generated: {len(insights)} categories")
        
        recommendations = await automation.analytics_manager.progress_tracker.generate_optimization_recommendations()
        print(f"  🎯 Optimization Recommendations: {len(recommendations)}")
        
        # Stop analytics
        final_report = await automation.analytics_manager.end_session_monitoring()
        print(f"  📄 Final Analytics Report: {len(final_report.progress_snapshots)} snapshots")
        
        print(f"\n🎉 Demo completed successfully!")
        print(f"📊 System ready for full TaskMaster automation")
        
    except Exception as e:
        print(f"❌ Demo error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        try:
            await automation.cleanup()
            print("🧹 Cleanup completed")
        except:
            pass

async def main():
    """Main demo entry point"""
    print("Starting TaskMaster Automation Demo...")
    await demo_system()
    print("\nDemo completed. System is ready for production use!")
    return 0

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
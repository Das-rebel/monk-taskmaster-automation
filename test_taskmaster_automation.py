#!/usr/bin/env python3
"""
Comprehensive test suite for TaskMaster Automation System
Tests all integrated components and validates system functionality
"""

import asyncio
import sys
import os
import json
import logging
from datetime import datetime

# Add the monk directory to path for imports
sys.path.insert(0, '/Users/Subho/monk')

from taskmaster_automation import TaskMasterAutomation

async def test_system_initialization():
    """Test system initialization and component connectivity"""
    print("🔧 Testing System Initialization...")
    
    try:
        # Initialize automation system
        automation = TaskMasterAutomation()
        await automation.initialize()
        
        # Test system status
        status = await automation.get_system_status()
        
        print("✅ System initialization successful!")
        print(f"   System Initialized: {status['system_initialized']}")
        print(f"   Session ID: {status['session_id']}")
        print(f"   TaskMaster Status: {status['taskmaster_status']}")
        print(f"   TreeQuest Score: {status['treequest_score']}")
        
        return automation, status
        
    except Exception as e:
        print(f"❌ System initialization failed: {e}")
        import traceback
        traceback.print_exc()
        return None, None

async def test_task_discovery():
    """Test task discovery and classification"""
    print("\n🔍 Testing Task Discovery and Classification...")
    
    automation, status = await test_system_initialization()
    if not automation:
        return False
    
    try:
        # Get pending tasks
        pending_tasks = await automation.taskmaster_client.get_pending_tasks()
        print(f"📋 Found {len(pending_tasks)} pending tasks")
        
        # Test task classification on first few tasks
        for i, task in enumerate(pending_tasks[:3]):
            print(f"\n  Task {task.id}: {task.title}")
            print(f"    Status: {task.status.value}")
            print(f"    Priority: {task.priority.value}")
            print(f"    Dependencies: {task.dependencies}")
            print(f"    Description length: {len(task.full_description)} chars")
            
            # Test task classification
            classification = await automation.task_router.classify_taskmaster_task(task)
            print(f"    Classification: {classification.taskmaster_type.value}")
            print(f"    Optimal Provider: {classification.optimal_provider}")
            print(f"    Context Window: {classification.context_window_needs:,} tokens")
            print(f"    Specialization Score: {classification.specialization_score:.2f}")
        
        print("✅ Task discovery and classification successful!")
        await automation.cleanup()
        return True
        
    except Exception as e:
        print(f"❌ Task discovery failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_progress_analytics():
    """Test progress tracking and analytics"""
    print("\n📊 Testing Progress Analytics...")
    
    automation, status = await test_system_initialization()
    if not automation:
        return False
    
    try:
        # Start analytics monitoring
        await automation.analytics_manager.start_session_monitoring(5)  # 5-second interval for testing
        
        # Simulate some task tracking
        await automation.analytics_manager.progress_tracker.start_task_tracking(
            "test_1", "Test Task 1", "claude_code", 0.95
        )
        
        # Wait a moment
        await asyncio.sleep(2)
        
        # Complete the task
        await automation.analytics_manager.progress_tracker.complete_task_tracking(
            "test_1", success=True, validation_success=True, treequest_contribution=0.1
        )
        
        # Capture progress snapshot
        snapshot = await automation.analytics_manager.progress_tracker.capture_progress_snapshot()
        print(f"📸 Progress Snapshot:")
        print(f"    Total Tasks: {snapshot.total_tasks}")
        print(f"    Completion: {snapshot.completion_percentage:.1f}%")
        print(f"    TreeQuest Score: {snapshot.treequest_score:.3f}")
        
        # Generate insights
        insights = await automation.analytics_manager.progress_tracker.generate_performance_insights()
        print(f"🧠 Performance Insights: {len(insights)} categories")
        
        # Generate recommendations
        recommendations = await automation.analytics_manager.progress_tracker.generate_optimization_recommendations()
        print(f"💡 Optimization Recommendations: {len(recommendations)}")
        
        # Stop monitoring
        await automation.analytics_manager.end_session_monitoring()
        
        print("✅ Progress analytics testing successful!")
        await automation.cleanup()
        return True
        
    except Exception as e:
        print(f"❌ Progress analytics testing failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_orchestration_planning():
    """Test task orchestration and dependency planning"""
    print("\n🎼 Testing Orchestration Planning...")
    
    automation, status = await test_system_initialization()
    if not automation:
        return False
    
    try:
        # Get pending tasks for orchestration testing
        pending_tasks = await automation.taskmaster_client.get_pending_tasks()
        
        if not pending_tasks:
            print("⚠️ No pending tasks found for orchestration testing")
            await automation.cleanup()
            return True
        
        print(f"📋 Testing orchestration with {len(pending_tasks)} tasks")
        
        # Create execution plan
        execution_plan = await automation.orchestrator.create_execution_plan(pending_tasks[:5])  # Test with first 5
        
        print(f"📝 Execution Plan Created:")
        print(f"    Total Batches: {len(execution_plan.task_batches)}")
        print(f"    Dependency Resolution Time: {execution_plan.dependency_resolution_time:.3f}s")
        print(f"    Estimated Total Time: {execution_plan.estimated_total_time:.1f}s")
        print(f"    Parallel Opportunities: {execution_plan.parallel_opportunities}")
        
        # Show batch breakdown
        for i, batch in enumerate(execution_plan.task_batches):
            print(f"    Batch {i+1}: {len(batch.tasks)} tasks")
            for task in batch.tasks[:2]:  # Show first 2 tasks per batch
                print(f"      - Task {task.id}: {task.title[:50]}...")
        
        print("✅ Orchestration planning successful!")
        await automation.cleanup()
        return True
        
    except Exception as e:
        print(f"❌ Orchestration planning failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_dry_run_processing():
    """Test dry-run task processing (no actual execution)"""
    print("\n🧪 Testing Dry-Run Task Processing...")
    
    automation, status = await test_system_initialization()
    if not automation:
        return False
    
    try:
        # Get a single task for dry run
        pending_tasks = await automation.taskmaster_client.get_pending_tasks()
        
        if not pending_tasks:
            print("⚠️ No pending tasks found for dry-run testing")
            await automation.cleanup()
            return True
        
        test_task = pending_tasks[0]
        print(f"🎯 Dry-run testing with Task {test_task.id}: {test_task.title}")
        
        # Test task classification
        classification = await automation.task_router.classify_taskmaster_task(test_task)
        print(f"    Classification: {classification.taskmaster_type.value}")
        print(f"    Optimal Provider: {classification.optimal_provider}")
        
        # Test prompt optimization (without actual API call)
        test_prompt = f"Implement: {test_task.title}\n\n{test_task.description}"
        optimized_prompt = await automation.task_router.optimize_prompt_for_provider(
            test_prompt, classification.optimal_provider, classification
        )
        print(f"    Prompt Optimized: {len(test_prompt)} → {len(optimized_prompt)} chars")
        
        # Test task routing (without execution)
        routing_result = await automation.task_router.route_task_to_optimal_llm(classification)
        print(f"    Routing Confidence: {routing_result['routing_confidence']:.2f}")
        print(f"    Expected Performance: {routing_result['optimized_route'].expected_performance}")
        
        print("✅ Dry-run processing successful!")
        await automation.cleanup()
        return True
        
    except Exception as e:
        print(f"❌ Dry-run processing failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_full_system_integration():
    """Test complete system integration with minimal execution"""
    print("\n🚀 Testing Full System Integration...")
    
    try:
        # Initialize automation with test config
        config = {
            'orchestration_strategy': 'TREEQUEST_OPTIMIZED',
            'max_concurrent_tasks': 2,
            'enable_analytics': True
        }
        
        automation = TaskMasterAutomation(config)
        await automation.initialize()
        
        # Get system status
        status = await automation.get_system_status()
        print(f"📊 System Status:")
        print(f"    Initialized: {status['system_initialized']}")
        print(f"    Pending Tasks: {status['taskmaster_status']['pending_tasks']}")
        print(f"    TreeQuest Score: {status['treequest_score']}")
        
        # Test with very limited scope (no actual task execution)
        print("\n🧪 Testing orchestration setup (no execution)...")
        
        # Test orchestration configuration without execution
        pending_tasks = await automation.taskmaster_client.get_pending_tasks()
        if pending_tasks:
            # Test execution plan creation only
            execution_plan = await automation.orchestrator.create_execution_plan(pending_tasks[:1])
            print(f"✅ Execution plan created: {len(execution_plan.task_batches)} batches")
        else:
            print("ℹ️ No pending tasks available for integration testing")
        
        # Test analytics initialization
        await automation.analytics_manager.start_session_monitoring(60)  # Long interval
        analytics_status = automation.analytics_manager.progress_tracker.get_current_status()
        print(f"📊 Analytics Status: {analytics_status['status'] if 'status' in analytics_status else 'active'}")
        
        # Generate final report without actual processing
        final_report = await automation.analytics_manager.end_session_monitoring()
        print(f"📄 Analytics Report Generated: {len(final_report.progress_snapshots)} snapshots")
        
        print("✅ Full system integration test successful!")
        await automation.cleanup()
        return True
        
    except Exception as e:
        print(f"❌ Full system integration failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Main test runner"""
    print("🧪 TaskMaster Automation System - Comprehensive Test Suite")
    print("=" * 60)
    
    # Configure test logging
    logging.basicConfig(
        level=logging.WARNING,  # Reduce noise during testing
        format='%(levelname)s - %(message)s'
    )
    
    test_results = {}
    
    # Run individual tests
    tests = [
        ("System Initialization", test_system_initialization),
        ("Task Discovery", test_task_discovery),
        ("Progress Analytics", test_progress_analytics),
        ("Orchestration Planning", test_orchestration_planning),
        ("Dry-Run Processing", test_dry_run_processing),
        ("Full Integration", test_full_system_integration)
    ]
    
    for test_name, test_func in tests:
        print(f"\n{'='*60}")
        try:
            if test_name == "System Initialization":
                # Special handling for initialization test
                automation, status = await test_func()
                result = automation is not None and status is not None
                if automation:
                    await automation.cleanup()
            else:
                result = await test_func()
            
            test_results[test_name] = result
            
        except Exception as e:
            print(f"❌ Test '{test_name}' encountered error: {e}")
            test_results[test_name] = False
        
        # Small delay between tests
        await asyncio.sleep(1)
    
    # Final results summary
    print(f"\n{'='*60}")
    print("📋 Test Results Summary:")
    print("=" * 60)
    
    passed_tests = 0
    total_tests = len(tests)
    
    for test_name, result in test_results.items():
        status_icon = "✅" if result else "❌"
        status_text = "PASSED" if result else "FAILED"
        print(f"{status_icon} {test_name:<25} {status_text}")
        
        if result:
            passed_tests += 1
    
    print("=" * 60)
    print(f"🎯 Overall Results: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("🎉 All tests passed! System is ready for automation.")
        return 0
    else:
        print("⚠️ Some tests failed. Review the output above.")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
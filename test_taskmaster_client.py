#!/usr/bin/env python3
"""
Quick test of TaskMaster Integration Client
"""

import asyncio
import sys
import os

# Add the monk directory to path
sys.path.insert(0, '/Users/Subho/monk')

from core.taskmaster_client import TaskMasterClient, TaskStatus

async def test_taskmaster_client():
    """Test the TaskMaster client functionality"""
    
    print("🔍 Testing TaskMaster Integration Client...")
    
    client = TaskMasterClient()
    
    try:
        # Test 1: Get pending tasks
        print("\n📋 Test 1: Fetching pending tasks...")
        pending_tasks = await client.get_pending_tasks()
        print(f"Found {len(pending_tasks)} pending tasks:")
        
        for task in pending_tasks[:3]:  # Show first 3
            print(f"  - Task #{task.id}: {task.title} (Status: {task.status.value}, Priority: {task.priority.value})")
        
        # Test 2: Get task details for first pending task
        if pending_tasks:
            first_task = pending_tasks[0]
            print(f"\n📄 Test 2: Getting details for Task #{first_task.id}...")
            
            task_details = await client.get_task_details(first_task.id)
            print(f"Task: {task_details.task_info.title}")
            print(f"Description: {task_details.task_info.description[:100]}...")
            print(f"Dependencies: {task_details.task_info.dependencies}")
            
            # Test 3: Add implementation notes (non-destructive test)
            print(f"\n💬 Test 3: Adding test implementation notes...")
            success = await client.add_implementation_notes(
                first_task.id, 
                "TreeQuest integration test - TaskMaster client is functional and ready for automation"
            )
            print(f"Added notes successfully: {success}")
        
        # Test 4: Get next recommended task
        print(f"\n⚡ Test 4: Getting next recommended task...")
        next_task = await client.get_next_task()
        if next_task:
            print(f"Next task: #{next_task.id} - {next_task.title}")
        else:
            print("No next task found")
        
        # Test 5: Client stats
        print(f"\n📊 Test 5: Client statistics...")
        stats = client.get_client_stats()
        for key, value in stats.items():
            print(f"  {key}: {value}")
        
        print("\n✅ TaskMaster Integration Client test completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_taskmaster_client())
#!/usr/bin/env python3
"""
Simple test of Task-Specific LLM Router using mock data
"""

import asyncio
import sys
import os
from enum import Enum

# Add the monk directory to path
sys.path.insert(0, '/Users/Subho/monk')

from core.taskmaster_client import TaskMasterClient, TaskInfo, TaskStatus, TaskPriority

async def test_simple_router():
    """Test router classification logic with simple mock data"""
    
    print("🧠 Testing Task-Specific Router Classification Logic...")
    
    try:
        # Test 1: TaskMaster client functionality
        print("\n📋 Test 1: TaskMaster Client")
        taskmaster_client = TaskMasterClient()
        
        # Get actual pending tasks
        pending_tasks = await taskmaster_client.get_pending_tasks()
        print(f"✅ Found {len(pending_tasks)} pending tasks from TaskMaster")
        
        # Show first few tasks
        for i, task in enumerate(pending_tasks[:3]):
            print(f"  Task #{task.id}: {task.title}")
            print(f"    Status: {task.status.value}, Priority: {task.priority.value}")
            print(f"    Dependencies: {task.dependencies}")
            print(f"    Description length: {len(task.full_description)} chars")
        
        # Test 2: Simple task type classification logic
        print(f"\n🔍 Test 2: Task Type Analysis")
        
        from core.task_specific_llm_router import TaskMasterTaskType
        
        # Test classification patterns
        task_type_patterns = {
            TaskMasterTaskType.SCALING_OPTIMIZATION: {
                'keywords': ['scale', 'optimization', 'performance', 'enterprise', 'deployment'],
                'complexity_weight': 1.2,
                'parallel_factor': 0.8
            },
            TaskMasterTaskType.INTEGRATION_SETUP: {
                'keywords': ['integrate', 'setup', 'configuration', 'connect', 'fallback'],
                'complexity_weight': 1.0,
                'parallel_factor': 0.6
            },
            TaskMasterTaskType.ANALYTICS_DEVELOPMENT: {
                'keywords': ['analytics', 'ml', 'insights', 'prediction', 'metrics'],
                'complexity_weight': 1.3,
                'parallel_factor': 0.9
            }
        }
        
        # Analyze actual tasks
        for task in pending_tasks[:3]:
            full_text = f"{task.title} {task.description}".lower()
            print(f"\n  Analyzing Task #{task.id}:")
            
            # Score each task type
            for task_type, pattern in task_type_patterns.items():
                score = 0
                matched_keywords = []
                for keyword in pattern['keywords']:
                    if keyword in full_text:
                        score += 1
                        matched_keywords.append(keyword)
                
                if score > 0:
                    print(f"    {task_type.value}: {score}/{len(pattern['keywords'])} keywords matched")
                    print(f"      Matched: {', '.join(matched_keywords)}")
        
        # Test 3: Provider specialization mapping
        print(f"\n🎯 Test 3: Provider Specialization")
        
        provider_specializations = {
            'claude_code': {
                'strengths': ['scaling_optimization', 'architecture', 'integration_setup'],
                'context_window': 200000,
                'cost_tier': 'premium',
                'quality_score': 0.95
            },
            'gpt4': {
                'strengths': ['documentation', 'analytics_development', 'validation_testing'],
                'context_window': 128000,
                'cost_tier': 'premium',
                'quality_score': 0.92
            },
            'gemini': {
                'strengths': ['analytics_development', 'architecture', 'parallel_processing'],
                'context_window': 1000000,
                'cost_tier': 'cheap',
                'quality_score': 0.87
            }
        }
        
        for provider, specs in provider_specializations.items():
            print(f"  {provider}:")
            print(f"    Strengths: {', '.join(specs['strengths'])}")
            print(f"    Context: {specs['context_window']:,} tokens")
            print(f"    Quality: {specs['quality_score']:.2f}")
        
        # Test 4: Context window estimation
        print(f"\n📏 Test 4: Context Window Estimation")
        
        for task in pending_tasks[:3]:
            # Simple estimation logic
            base_tokens = len(task.full_description.split()) * 1.3
            dependency_tokens = len(task.dependencies) * 500
            subtask_tokens = len(task.subtasks) * 300
            
            priority_multiplier = 1.0
            if task.priority == TaskPriority.CRITICAL:
                priority_multiplier = 1.3
            elif task.priority == TaskPriority.HIGH:
                priority_multiplier = 1.2
            
            total_estimate = int((base_tokens + dependency_tokens + subtask_tokens) * priority_multiplier)
            total_estimate = max(min(total_estimate, 150000), 2000)
            
            print(f"  Task #{task.id}: ~{total_estimate:,} tokens needed")
            print(f"    Base: {int(base_tokens)}, Deps: {dependency_tokens}, Subtasks: {subtask_tokens}")
        
        print("\n✅ Simple router logic test completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_simple_router())
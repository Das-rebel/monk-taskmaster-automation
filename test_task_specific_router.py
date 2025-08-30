#!/usr/bin/env python3
"""
Test Task-Specific LLM Router with real TaskMaster tasks
"""

import asyncio
import sys
import os

# Add the monk directory to path
sys.path.insert(0, '/Users/Subho/monk')

from core.taskmaster_client import TaskMasterClient
from core.task_specific_llm_router import TaskSpecificLLMRouter
from core.unified_api import UnifiedModelAPI
from core.model_registrar import ModelRegistrar
from core.model_parser import ModelsRegistry

async def test_task_specific_router():
    """Test the Task-Specific LLM Router with real TaskMaster tasks"""
    
    print("🧠 Testing Task-Specific LLM Router...")
    
    try:
        # Initialize components (mock the API for testing)
        print("\n📡 Initializing router components...")
        
        # Create mock unified API (we won't make actual API calls in test)
        class MockUnifiedAPI:
            async def get_completion(self, messages, **kwargs):
                return "Mock completion response"
        
        api = MockUnifiedAPI()
        router = TaskSpecificLLMRouter(api)
        
        # Get TaskMaster client
        taskmaster_client = TaskMasterClient()
        
        # Test 1: Get pending tasks and classify them
        print("\n📋 Test 1: Fetching and classifying pending tasks...")
        pending_tasks = await taskmaster_client.get_pending_tasks()
        
        print(f"Found {len(pending_tasks)} pending tasks")
        
        # Test classification on first 5 pending tasks
        for i, task in enumerate(pending_tasks[:5]):
            print(f"\n🔍 Analyzing Task #{task.id}: {task.title}")
            
            # Classify the task
            classification = await router.classify_taskmaster_task(task)
            
            print(f"  📊 Task Type: {classification.taskmaster_type.value}")
            print(f"  🎯 Optimal Provider: {classification.optimal_provider}")
            print(f"  🔄 Fallbacks: {', '.join(classification.fallback_providers)}")
            print(f"  📏 Context Window Needs: {classification.context_window_needs:,} tokens")
            print(f"  ⭐ Specialization Score: {classification.specialization_score:.2f}")
            print(f"  🚀 Parallel Opportunity: {classification.parallel_opportunity:.2f}")
            
            # Test prompt optimization
            original_prompt = f"Implement: {task.title}\n\n{task.description}"
            optimized_prompt = await router.optimize_prompt_for_provider(
                original_prompt, classification.optimal_provider, classification
            )
            
            print(f"  📝 Prompt optimized for {classification.optimal_provider}")
            print(f"     Length: {len(original_prompt)} → {len(optimized_prompt)} chars")
            
            # Test routing
            routing_result = await router.route_task_to_optimal_llm(classification)
            print(f"  🎯 Routing Confidence: {routing_result['routing_confidence']:.2f}")
            print(f"  ⚡ Expected Execution Time: {routing_result['optimized_route'].expected_performance['execution_time']:.1f}s")
        
        # Test 2: Router statistics
        print(f"\n📊 Test 2: Router Statistics")
        stats = router.get_router_stats()
        
        print(f"  Providers Available: {stats['total_providers']}")
        print(f"  Task Types Supported: {len(stats['supported_task_types'])}")
        print(f"  Task Type Patterns: {stats['task_type_patterns']}")
        
        print("\n  Provider Capabilities:")
        for provider, caps in stats['provider_capabilities'].items():
            print(f"    {provider}: {caps['context_window']:,} tokens, "
                  f"Quality: {caps['quality_score']:.2f}, "
                  f"Cost: {caps['cost_tier']}")
        
        print("\n  Supported Task Types:")
        for task_type in stats['supported_task_types']:
            print(f"    - {task_type}")
        
        print("\n✅ Task-Specific LLM Router test completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_task_specific_router())
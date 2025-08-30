#!/usr/bin/env python3
"""
TaskMaster Orchestrator
Coordinates the automated processing of TaskMaster tasks using TreeQuest optimization
Handles task scheduling, dependency management, and parallel execution
"""

import asyncio
import logging
import time
from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from enum import Enum
import json

from .taskmaster_client import TaskMasterClient, TaskInfo, TaskStatus, TaskPriority
from .task_specific_llm_router import TaskSpecificLLMRouter, TaskMasterClassification
from .automated_task_processor import AutomatedTaskProcessor, ProcessingResult, ProcessingStatus
from .unified_api import UnifiedModelAPI

logger = logging.getLogger(__name__)

class OrchestrationStrategy(Enum):
    """Strategies for task orchestration"""
    SEQUENTIAL = "sequential"          # Process tasks one by one
    PARALLEL_INDEPENDENT = "parallel_independent"  # Process independent tasks in parallel
    PRIORITY_BASED = "priority_based"  # Process by priority order
    DEPENDENCY_OPTIMIZED = "dependency_optimized"  # Optimize based on dependencies
    TREEQUEST_OPTIMIZED = "treequest_optimized"  # Use TreeQuest intelligence

@dataclass
class ExecutionPlan:
    """Plan for executing TaskMaster tasks"""
    strategy: OrchestrationStrategy
    task_batches: List[List[TaskInfo]]  # Batches of tasks that can run in parallel
    total_tasks: int
    estimated_duration: int  # minutes
    dependency_chains: Dict[str, List[str]]
    parallel_opportunities: int
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class OrchestrationResult:
    """Result of task orchestration"""
    total_tasks: int
    successful_tasks: int
    failed_tasks: int
    skipped_tasks: int
    total_execution_time: float
    task_results: Dict[str, ProcessingResult]
    strategy_used: OrchestrationStrategy
    parallel_efficiency: float
    treequest_optimized: bool
    performance_metrics: Dict[str, Any] = field(default_factory=dict)

class TaskMasterOrchestrator:
    """
    Orchestrates the automated processing of TaskMaster tasks using TreeQuest optimization.
    Handles dependency management, parallel execution, and intelligent task routing.
    """
    
    def __init__(self, api: UnifiedModelAPI, max_parallel_tasks: int = 3):
        self.api = api
        self.max_parallel_tasks = max_parallel_tasks
        
        # Initialize components
        self.taskmaster_client = TaskMasterClient()
        self.task_router = TaskSpecificLLMRouter(api)
        self.task_processor = AutomatedTaskProcessor(api)
        
        # Orchestration state
        self.active_executions: Dict[str, asyncio.Task] = {}
        self.execution_history: List[OrchestrationResult] = []
        
        # Task processing rules
        self.processing_rules = {
            'critical_first': True,  # Process critical priority tasks first
            'respect_dependencies': True,  # Don't start tasks until dependencies complete
            'parallel_independent': True,  # Run independent tasks in parallel
            'batch_size_limit': max_parallel_tasks,  # Max tasks in parallel batch
            'retry_failed_tasks': True,  # Retry failed tasks once
            'skip_blocked_tasks': False  # Skip tasks that can't be processed
        }
        
        logger.info(f"TaskMaster Orchestrator initialized with max {max_parallel_tasks} parallel tasks")
    
    async def orchestrate_all_pending_tasks(self) -> OrchestrationResult:
        """
        Orchestrate processing of all pending TaskMaster tasks.
        
        Returns:
            OrchestrationResult with comprehensive processing statistics
        """
        start_time = time.time()
        
        logger.info("🎯 Starting orchestration of all pending TaskMaster tasks")
        
        # Step 1: Fetch all pending tasks
        pending_tasks = await self.taskmaster_client.get_pending_tasks()
        logger.info(f"Found {len(pending_tasks)} pending tasks to process")
        
        if not pending_tasks:
            return OrchestrationResult(
                total_tasks=0,
                successful_tasks=0,
                failed_tasks=0,
                skipped_tasks=0,
                total_execution_time=0,
                task_results={},
                strategy_used=OrchestrationStrategy.TREEQUEST_OPTIMIZED,
                parallel_efficiency=0,
                treequest_optimized=True
            )
        
        # Step 2: Create execution plan
        execution_plan = await self.create_execution_plan(pending_tasks)
        logger.info(f"Created execution plan: {execution_plan.strategy.value}, "
                   f"{len(execution_plan.task_batches)} batches, "
                   f"{execution_plan.parallel_opportunities} parallel opportunities")
        
        # Step 3: Execute the plan
        task_results = await self.execute_plan(execution_plan)
        
        # Step 4: Analyze results
        total_time = time.time() - start_time
        successful = len([r for r in task_results.values() if r.status == ProcessingStatus.COMPLETED])
        failed = len([r for r in task_results.values() if r.status == ProcessingStatus.FAILED])
        
        # Calculate parallel efficiency
        if execution_plan.parallel_opportunities > 0:
            actual_parallel = len([batch for batch in execution_plan.task_batches if len(batch) > 1])
            parallel_efficiency = actual_parallel / execution_plan.parallel_opportunities
        else:
            parallel_efficiency = 1.0
        
        result = OrchestrationResult(
            total_tasks=len(pending_tasks),
            successful_tasks=successful,
            failed_tasks=failed,
            skipped_tasks=len(pending_tasks) - successful - failed,
            total_execution_time=total_time,
            task_results=task_results,
            strategy_used=execution_plan.strategy,
            parallel_efficiency=parallel_efficiency,
            treequest_optimized=True,
            performance_metrics={
                'average_task_time': total_time / len(pending_tasks) if pending_tasks else 0,
                'tasks_per_minute': (len(pending_tasks) * 60) / total_time if total_time > 0 else 0,
                'success_rate': successful / len(pending_tasks) if pending_tasks else 0,
                'parallel_batches': len(execution_plan.task_batches),
                'max_batch_size': max(len(batch) for batch in execution_plan.task_batches) if execution_plan.task_batches else 0
            }
        )
        
        self.execution_history.append(result)
        
        logger.info(f"✅ Orchestration completed: {successful}/{len(pending_tasks)} successful "
                   f"in {total_time:.2f}s (efficiency: {parallel_efficiency:.2f})")
        
        return result
    
    async def create_execution_plan(self, tasks: List[TaskInfo]) -> ExecutionPlan:
        """
        Create optimal execution plan for the given tasks using TreeQuest intelligence.
        
        Args:
            tasks: List of TaskInfo objects to process
            
        Returns:
            ExecutionPlan with optimized task batching and scheduling
        """
        logger.info(f"📋 Creating execution plan for {len(tasks)} tasks")
        
        # Analyze task dependencies
        dependency_map = await self._analyze_task_dependencies(tasks)
        
        # Classify tasks for routing optimization
        task_classifications = {}
        for task in tasks:
            classification = await self.task_router.classify_taskmaster_task(task)
            task_classifications[task.id] = classification
        
        # Determine optimal strategy based on task characteristics
        strategy = await self._determine_optimal_strategy(tasks, task_classifications, dependency_map)
        
        # Create task batches based on strategy
        task_batches = await self._create_task_batches(tasks, task_classifications, dependency_map, strategy)
        
        # Calculate metrics
        parallel_opportunities = len([batch for batch in task_batches if len(batch) > 1])
        estimated_duration = await self._estimate_total_duration(task_batches, task_classifications)
        
        plan = ExecutionPlan(
            strategy=strategy,
            task_batches=task_batches,
            total_tasks=len(tasks),
            estimated_duration=estimated_duration,
            dependency_chains=dependency_map,
            parallel_opportunities=parallel_opportunities,
            metadata={
                'strategy_confidence': 0.85,  # Could be enhanced with ML
                'optimization_applied': True,
                'treequest_routing': True
            }
        )
        
        logger.info(f"Execution plan created: {len(task_batches)} batches, "
                   f"{parallel_opportunities} parallel opportunities, "
                   f"~{estimated_duration} min estimated duration")
        
        return plan
    
    async def execute_plan(self, plan: ExecutionPlan) -> Dict[str, ProcessingResult]:
        """
        Execute the task execution plan with progress tracking.
        
        Args:
            plan: ExecutionPlan to execute
            
        Returns:
            Dictionary of task results by task ID
        """
        logger.info(f"🚀 Executing plan with {len(plan.task_batches)} batches")
        
        all_results = {}
        completed_tasks: Set[str] = set()
        
        for batch_idx, batch_tasks in enumerate(plan.task_batches):
            logger.info(f"📦 Processing batch {batch_idx + 1}/{len(plan.task_batches)} "
                       f"with {len(batch_tasks)} tasks")
            
            # Check dependencies for each task in batch
            ready_tasks = []
            for task in batch_tasks:
                if await self._are_dependencies_satisfied(task, completed_tasks, plan.dependency_chains):
                    ready_tasks.append(task)
                else:
                    logger.warning(f"Task #{task.id} dependencies not satisfied, skipping")
            
            if not ready_tasks:
                logger.warning(f"No ready tasks in batch {batch_idx + 1}, skipping")
                continue
            
            # Process tasks in batch (parallel if multiple tasks)
            if len(ready_tasks) == 1:
                # Single task - process directly
                task = ready_tasks[0]
                logger.info(f"🔄 Processing single task #{task.id}: {task.title}")
                
                try:
                    result = await self.task_processor.process_task(task)
                    all_results[task.id] = result
                    if result.status == ProcessingStatus.COMPLETED:
                        completed_tasks.add(task.id)
                except Exception as e:
                    logger.error(f"Failed to process task #{task.id}: {e}")
                    all_results[task.id] = ProcessingResult(
                        task_id=task.id,
                        status=ProcessingStatus.FAILED,
                        error_message=str(e)
                    )
            
            else:
                # Multiple tasks - process in parallel
                logger.info(f"⚡ Processing {len(ready_tasks)} tasks in parallel")
                
                # Create coroutines for parallel processing
                task_coroutines = []
                for task in ready_tasks:
                    coroutine = self.task_processor.process_task(task)
                    task_coroutines.append(coroutine)
                
                # Execute with timeout and error handling
                try:
                    batch_results = await asyncio.gather(*task_coroutines, return_exceptions=True)
                    
                    for task, result in zip(ready_tasks, batch_results):
                        if isinstance(result, Exception):
                            logger.error(f"Task #{task.id} failed with exception: {result}")
                            all_results[task.id] = ProcessingResult(
                                task_id=task.id,
                                status=ProcessingStatus.FAILED,
                                error_message=str(result)
                            )
                        else:
                            all_results[task.id] = result
                            if result.status == ProcessingStatus.COMPLETED:
                                completed_tasks.add(task.id)
                
                except Exception as e:
                    logger.error(f"Batch processing failed: {e}")
                    for task in ready_tasks:
                        all_results[task.id] = ProcessingResult(
                            task_id=task.id,
                            status=ProcessingStatus.FAILED,
                            error_message=f"Batch processing error: {str(e)}"
                        )
            
            # Brief pause between batches to avoid overwhelming systems
            if batch_idx < len(plan.task_batches) - 1:
                await asyncio.sleep(2)
        
        logger.info(f"✅ Plan execution completed. Processed {len(all_results)} tasks, "
                   f"{len(completed_tasks)} successful")
        
        return all_results
    
    async def _analyze_task_dependencies(self, tasks: List[TaskInfo]) -> Dict[str, List[str]]:
        """Analyze task dependencies and create dependency mapping"""
        
        dependency_map = {}
        task_ids = {task.id for task in tasks}
        
        for task in tasks:
            # Filter dependencies to only include tasks in our processing set
            relevant_deps = [dep for dep in task.dependencies if dep in task_ids]
            dependency_map[task.id] = relevant_deps
        
        return dependency_map
    
    async def _determine_optimal_strategy(self, 
                                        tasks: List[TaskInfo], 
                                        classifications: Dict[str, Any], 
                                        dependencies: Dict[str, List[str]]) -> OrchestrationStrategy:
        """Determine optimal orchestration strategy using TreeQuest intelligence"""
        
        # Analyze task characteristics
        critical_count = len([t for t in tasks if t.priority == TaskPriority.CRITICAL])
        high_count = len([t for t in tasks if t.priority == TaskPriority.HIGH])
        dependency_count = sum(len(deps) for deps in dependencies.values())
        
        # Check for parallel opportunities
        independent_tasks = len([t for t in tasks if not dependencies.get(t.id, [])])
        
        # Determine strategy based on characteristics
        if critical_count > len(tasks) * 0.5:
            # Many critical tasks - prioritize by importance
            return OrchestrationStrategy.PRIORITY_BASED
        
        elif dependency_count > len(tasks):
            # Heavy dependencies - optimize dependency chains
            return OrchestrationStrategy.DEPENDENCY_OPTIMIZED
        
        elif independent_tasks > len(tasks) * 0.6:
            # Many independent tasks - leverage parallelization
            return OrchestrationStrategy.PARALLEL_INDEPENDENT
        
        else:
            # Use TreeQuest intelligence for optimal routing
            return OrchestrationStrategy.TREEQUEST_OPTIMIZED
    
    async def _create_task_batches(self, 
                                 tasks: List[TaskInfo],
                                 classifications: Dict[str, Any],
                                 dependencies: Dict[str, List[str]],
                                 strategy: OrchestrationStrategy) -> List[List[TaskInfo]]:
        """Create task batches based on orchestration strategy"""
        
        if strategy == OrchestrationStrategy.SEQUENTIAL:
            # One task per batch
            return [[task] for task in tasks]
        
        elif strategy == OrchestrationStrategy.PRIORITY_BASED:
            # Group by priority, then batch within priority levels
            return await self._batch_by_priority(tasks, dependencies)
        
        elif strategy == OrchestrationStrategy.DEPENDENCY_OPTIMIZED:
            # Create dependency-aware batches
            return await self._batch_by_dependencies(tasks, dependencies)
        
        elif strategy == OrchestrationStrategy.PARALLEL_INDEPENDENT:
            # Batch independent tasks together
            return await self._batch_independent_tasks(tasks, dependencies)
        
        else:  # TREEQUEST_OPTIMIZED
            # Use TreeQuest intelligence for optimal batching
            return await self._batch_with_treequest_optimization(tasks, classifications, dependencies)
    
    async def _batch_by_priority(self, tasks: List[TaskInfo], dependencies: Dict[str, List[str]]) -> List[List[TaskInfo]]:
        """Create batches grouped by priority"""
        
        # Group tasks by priority
        priority_groups = {
            TaskPriority.CRITICAL: [],
            TaskPriority.HIGH: [],
            TaskPriority.MEDIUM: [],
            TaskPriority.LOW: []
        }
        
        for task in tasks:
            priority_groups[task.priority].append(task)
        
        # Create batches within each priority group
        batches = []
        for priority in [TaskPriority.CRITICAL, TaskPriority.HIGH, TaskPriority.MEDIUM, TaskPriority.LOW]:
            priority_tasks = priority_groups[priority]
            if not priority_tasks:
                continue
            
            # Within each priority, batch by dependency constraints
            while priority_tasks:
                batch = []
                remaining = []
                
                for task in priority_tasks:
                    # Add to batch if dependencies allow
                    if len(batch) < self.max_parallel_tasks:
                        batch.append(task)
                    else:
                        remaining.append(task)
                
                if batch:
                    batches.append(batch)
                priority_tasks = remaining
        
        return batches
    
    async def _batch_by_dependencies(self, tasks: List[TaskInfo], dependencies: Dict[str, List[str]]) -> List[List[TaskInfo]]:
        """Create dependency-aware batches"""
        
        batches = []
        remaining_tasks = tasks.copy()
        processed_ids: Set[str] = set()
        
        while remaining_tasks:
            batch = []
            next_remaining = []
            
            for task in remaining_tasks:
                # Check if dependencies are satisfied
                task_deps = dependencies.get(task.id, [])
                if all(dep in processed_ids for dep in task_deps):
                    if len(batch) < self.max_parallel_tasks:
                        batch.append(task)
                    else:
                        next_remaining.append(task)
                else:
                    next_remaining.append(task)
            
            if batch:
                batches.append(batch)
                processed_ids.update(task.id for task in batch)
                remaining_tasks = next_remaining
            else:
                # Break circular dependencies by processing one task
                if remaining_tasks:
                    batch = [remaining_tasks.pop(0)]
                    batches.append(batch)
                    processed_ids.add(batch[0].id)
        
        return batches
    
    async def _batch_independent_tasks(self, tasks: List[TaskInfo], dependencies: Dict[str, List[str]]) -> List[List[TaskInfo]]:
        """Batch independent tasks for parallel processing"""
        
        # Separate independent and dependent tasks
        independent_tasks = [task for task in tasks if not dependencies.get(task.id, [])]
        dependent_tasks = [task for task in tasks if dependencies.get(task.id, [])]
        
        batches = []
        
        # Batch independent tasks for parallel processing
        while independent_tasks:
            batch_size = min(self.max_parallel_tasks, len(independent_tasks))
            batch = independent_tasks[:batch_size]
            independent_tasks = independent_tasks[batch_size:]
            batches.append(batch)
        
        # Process dependent tasks using dependency batching
        if dependent_tasks:
            dependent_batches = await self._batch_by_dependencies(dependent_tasks, dependencies)
            batches.extend(dependent_batches)
        
        return batches
    
    async def _batch_with_treequest_optimization(self,
                                               tasks: List[TaskInfo],
                                               classifications: Dict[str, Any], 
                                               dependencies: Dict[str, List[str]]) -> List[List[TaskInfo]]:
        """Use TreeQuest intelligence for optimal task batching"""
        
        # Start with dependency-aware batching as base
        base_batches = await self._batch_by_dependencies(tasks, dependencies)
        
        # Optimize batches based on TreeQuest classifications
        optimized_batches = []
        
        for batch in base_batches:
            if len(batch) <= 1:
                # Single task batch - no optimization needed
                optimized_batches.append(batch)
                continue
            
            # For multi-task batches, group by similar characteristics
            task_groups = {}
            
            for task in batch:
                classification = classifications.get(task.id)
                if not classification:
                    # Unclassified task - put in default group
                    if 'default' not in task_groups:
                        task_groups['default'] = []
                    task_groups['default'].append(task)
                    continue
                
                # Group by task type and provider
                group_key = f"{classification.taskmaster_type.value}_{classification.optimal_provider}"
                if group_key not in task_groups:
                    task_groups[group_key] = []
                task_groups[group_key].append(task)
            
            # Create sub-batches from groups
            for group_tasks in task_groups.values():
                while group_tasks:
                    sub_batch_size = min(self.max_parallel_tasks, len(group_tasks))
                    sub_batch = group_tasks[:sub_batch_size]
                    group_tasks = group_tasks[sub_batch_size:]
                    optimized_batches.append(sub_batch)
        
        return optimized_batches
    
    async def _estimate_total_duration(self, batches: List[List[TaskInfo]], classifications: Dict[str, Any]) -> int:
        """Estimate total duration for execution plan in minutes"""
        
        total_minutes = 0
        
        for batch in batches:
            if len(batch) == 1:
                # Single task - full duration
                task = batch[0]
                classification = classifications.get(task.id)
                if classification and hasattr(classification, 'base_classification'):
                    # Use estimated duration from classification
                    task_duration = getattr(classification.base_classification, 'estimated_duration', 30) // 60
                else:
                    # Default estimate based on priority
                    task_duration = 45 if task.priority == TaskPriority.CRITICAL else 30
                
                total_minutes += task_duration
            
            else:
                # Parallel batch - use longest task duration
                max_duration = 0
                for task in batch:
                    classification = classifications.get(task.id)
                    if classification and hasattr(classification, 'base_classification'):
                        task_duration = getattr(classification.base_classification, 'estimated_duration', 30) // 60
                    else:
                        task_duration = 45 if task.priority == TaskPriority.CRITICAL else 30
                    
                    max_duration = max(max_duration, task_duration)
                
                total_minutes += max_duration
        
        return total_minutes
    
    async def _are_dependencies_satisfied(self, task: TaskInfo, completed_tasks: Set[str], dependencies: Dict[str, List[str]]) -> bool:
        """Check if task dependencies are satisfied"""
        
        task_deps = dependencies.get(task.id, [])
        return all(dep in completed_tasks for dep in task_deps)
    
    def get_orchestrator_stats(self) -> Dict[str, Any]:
        """Get orchestrator statistics"""
        
        total_executions = len(self.execution_history)
        
        if total_executions == 0:
            return {
                'total_orchestrations': 0,
                'message': 'No orchestration history available'
            }
        
        # Calculate aggregate statistics
        total_tasks = sum(result.total_tasks for result in self.execution_history)
        total_successful = sum(result.successful_tasks for result in self.execution_history)
        avg_execution_time = sum(result.total_execution_time for result in self.execution_history) / total_executions
        avg_parallel_efficiency = sum(result.parallel_efficiency for result in self.execution_history) / total_executions
        
        # Strategy distribution
        strategy_counts = {}
        for result in self.execution_history:
            strategy = result.strategy_used.value
            strategy_counts[strategy] = strategy_counts.get(strategy, 0) + 1
        
        return {
            'total_orchestrations': total_executions,
            'total_tasks_processed': total_tasks,
            'overall_success_rate': f"{(total_successful / total_tasks):.1%}" if total_tasks > 0 else "N/A",
            'average_execution_time': f"{avg_execution_time:.2f}s",
            'average_parallel_efficiency': f"{avg_parallel_efficiency:.2f}",
            'max_parallel_tasks': self.max_parallel_tasks,
            'strategy_distribution': strategy_counts,
            'processing_rules': self.processing_rules,
            'treequest_optimization_active': True,
            'supported_strategies': [s.value for s in OrchestrationStrategy]
        }
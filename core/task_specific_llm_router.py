#!/usr/bin/env python3
"""
Task-Specific LLM Router
Advanced routing system for TaskMaster tasks using TreeQuest optimization
Routes each task to the optimal LLM based on task characteristics and content analysis
"""

import asyncio
import logging
import re
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import time

from .task_router import TaskRouter, TaskClassification, TaskComplexity, TaskType
from .route_optimization_engine import RouteOptimizationEngine, OptimizationStrategy, OptimizedRoute
from .taskmaster_client import TaskInfo, TaskStatus, TaskPriority
from .unified_api import UnifiedModelAPI

logger = logging.getLogger(__name__)

class TaskMasterTaskType(Enum):
    """Specific task types for TaskMaster tasks"""
    SCALING_OPTIMIZATION = "scaling_optimization"      # Scaling and optimization tasks
    INTEGRATION_SETUP = "integration_setup"           # Integration and setup tasks
    ANALYTICS_DEVELOPMENT = "analytics_development"   # Analytics and ML tasks
    DOCUMENTATION = "documentation"                   # Documentation and training
    VALIDATION_TESTING = "validation_testing"        # Testing and validation
    COST_TRACKING = "cost_tracking"                  # Cost and budget management
    TERMINAL_INTERFACE = "terminal_interface"        # Terminal and CLI development
    ARCHITECTURE = "architecture"                   # Architecture and infrastructure
    ERROR_RECOVERY = "error_recovery"              # Error handling and resilience

@dataclass
class TaskMasterClassification:
    """Enhanced classification for TaskMaster tasks"""
    task_info: TaskInfo
    taskmaster_type: TaskMasterTaskType
    base_classification: TaskClassification
    optimal_provider: str
    fallback_providers: List[str]
    context_window_needs: int  # Estimated tokens needed
    specialization_score: float  # How specialized this task is (0-1)
    parallel_opportunity: float  # How much this task can benefit from parallel processing (0-1)
    metadata: Dict[str, Any]

class TaskSpecificLLMRouter:
    """
    Task-specific LLM router for TaskMaster tasks using TreeQuest optimization.
    Analyzes task characteristics and routes to optimal LLM providers.
    """
    
    def __init__(self, api: UnifiedModelAPI):
        self.api = api
        self.base_router = TaskRouter(api)
        self.route_optimizer = RouteOptimizationEngine(api)
        
        # Provider specialization mapping
        self.provider_specializations = {
            'claude_code': {
                'strengths': ['scaling_optimization', 'architecture', 'integration_setup', 'error_recovery'],
                'context_window': 200000,
                'cost_tier': 'premium',
                'quality_score': 0.95,
                'parallel_efficiency': 0.9
            },
            'gpt4': {
                'strengths': ['documentation', 'analytics_development', 'validation_testing'],
                'context_window': 128000,
                'cost_tier': 'premium',
                'quality_score': 0.92,
                'parallel_efficiency': 0.8
            },
            'gpt4o': {
                'strengths': ['integration_setup', 'terminal_interface', 'cost_tracking'],
                'context_window': 128000,
                'cost_tier': 'medium',
                'quality_score': 0.90,
                'parallel_efficiency': 0.85
            },
            'gemini': {
                'strengths': ['analytics_development', 'architecture', 'parallel_processing'],
                'context_window': 1000000,
                'cost_tier': 'cheap',
                'quality_score': 0.87,
                'parallel_efficiency': 0.95
            },
            'codestral': {
                'strengths': ['terminal_interface', 'integration_setup', 'architecture'],
                'context_window': 32000,
                'cost_tier': 'cheap',
                'quality_score': 0.88,
                'parallel_efficiency': 0.75
            },
            'perplexity': {
                'strengths': ['documentation', 'validation_testing', 'analytics_development'],
                'context_window': 127000,
                'cost_tier': 'medium',
                'quality_score': 0.85,
                'parallel_efficiency': 0.7
            }
        }
        
        # Task type analysis patterns
        self.task_type_patterns = {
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
            },
            TaskMasterTaskType.DOCUMENTATION: {
                'keywords': ['documentation', 'training', 'guide', 'manual', 'tutorial'],
                'complexity_weight': 0.7,
                'parallel_factor': 0.8
            },
            TaskMasterTaskType.VALIDATION_TESTING: {
                'keywords': ['validate', 'test', 'benchmark', 'verify', 'quality'],
                'complexity_weight': 0.9,
                'parallel_factor': 0.7
            },
            TaskMasterTaskType.COST_TRACKING: {
                'keywords': ['cost', 'budget', 'tracking', 'optimization', 'expense'],
                'complexity_weight': 1.1,
                'parallel_factor': 0.5
            },
            TaskMasterTaskType.TERMINAL_INTERFACE: {
                'keywords': ['terminal', 'cli', 'command', 'interface', 'launcher'],
                'complexity_weight': 1.0,
                'parallel_factor': 0.4
            },
            TaskMasterTaskType.ARCHITECTURE: {
                'keywords': ['architecture', 'design', 'system', 'structure', 'framework'],
                'complexity_weight': 1.4,
                'parallel_factor': 0.3
            },
            TaskMasterTaskType.ERROR_RECOVERY: {
                'keywords': ['error', 'recovery', 'resilience', 'fault', 'handling'],
                'complexity_weight': 1.1,
                'parallel_factor': 0.6
            }
        }
        
        logger.info("Task-Specific LLM Router initialized with TreeQuest optimization")
    
    async def classify_taskmaster_task(self, task_info: TaskInfo) -> TaskMasterClassification:
        """
        Classify a TaskMaster task and determine optimal routing.
        
        Args:
            task_info: TaskInfo object from TaskMaster
            
        Returns:
            TaskMasterClassification with routing recommendations
        """
        logger.info(f"Classifying TaskMaster task #{task_info.id}: {task_info.title}")
        
        # Get base classification using TreeQuest router
        base_classification = await self.base_router.classify_prompt(task_info.full_description)
        
        # Determine TaskMaster-specific task type
        taskmaster_type = await self._analyze_taskmaster_task_type(task_info)
        
        # Calculate context window needs
        context_window_needs = await self._estimate_context_window_needs(task_info)
        
        # Calculate specialization score
        specialization_score = await self._calculate_specialization_score(task_info, taskmaster_type)
        
        # Calculate parallel opportunity
        parallel_opportunity = await self._calculate_parallel_opportunity(task_info, taskmaster_type, base_classification)
        
        # Determine optimal provider using TreeQuest optimization
        optimal_provider, fallback_providers = await self._determine_optimal_providers(
            task_info, taskmaster_type, base_classification, context_window_needs
        )
        
        classification = TaskMasterClassification(
            task_info=task_info,
            taskmaster_type=taskmaster_type,
            base_classification=base_classification,
            optimal_provider=optimal_provider,
            fallback_providers=fallback_providers,
            context_window_needs=context_window_needs,
            specialization_score=specialization_score,
            parallel_opportunity=parallel_opportunity,
            metadata={
                'classification_timestamp': time.time(),
                'treequest_optimized': True,
                'priority_factor': task_info.priority.value,
                'dependency_count': len(task_info.dependencies),
                'has_subtasks': len(task_info.subtasks) > 0
            }
        )
        
        logger.info(f"Task #{task_info.id} classified as {taskmaster_type.value}, "
                   f"routed to {optimal_provider} (specialization: {specialization_score:.2f})")
        
        return classification
    
    async def _analyze_taskmaster_task_type(self, task_info: TaskInfo) -> TaskMasterTaskType:
        """Analyze task content to determine TaskMaster-specific type"""
        
        # Combine all text for analysis
        full_text = f"{task_info.title} {task_info.description} {task_info.details or ''}".lower()
        
        # Score each task type based on keyword presence
        type_scores = {}
        
        for task_type, pattern in self.task_type_patterns.items():
            score = 0
            for keyword in pattern['keywords']:
                if keyword in full_text:
                    score += 1
            
            # Weight by keyword density
            total_words = len(full_text.split())
            if total_words > 0:
                score = score / len(pattern['keywords'])  # Normalize by keyword count
            
            type_scores[task_type] = score
        
        # Special case analysis based on task ID and existing context
        if task_info.id == '6':  # Scale Phase 3&3.5 Advanced Capabilities
            return TaskMasterTaskType.SCALING_OPTIMIZATION
        elif task_info.id == '15':  # Integrate Codex CLI fallback
            return TaskMasterTaskType.INTEGRATION_SETUP
        elif task_info.id == '7':  # Enhance Analytics with ML Insights
            return TaskMasterTaskType.ANALYTICS_DEVELOPMENT
        elif task_info.id == '9':  # Create Comprehensive Documentation
            return TaskMasterTaskType.DOCUMENTATION
        elif task_info.id == '10':  # Validate Production Readiness
            return TaskMasterTaskType.VALIDATION_TESTING
        elif task_info.id == '17':  # Deploy Enterprise Cost Tracking
            return TaskMasterTaskType.COST_TRACKING
        elif task_info.id == '18':  # Create Advanced Terminal Interface
            return TaskMasterTaskType.TERMINAL_INTERFACE
        
        # Return highest scoring type, or default to architecture if tied
        if type_scores:
            best_type = max(type_scores.items(), key=lambda x: x[1])
            if best_type[1] > 0:
                return best_type[0]
        
        return TaskMasterTaskType.ARCHITECTURE  # Default fallback
    
    async def _estimate_context_window_needs(self, task_info: TaskInfo) -> int:
        """Estimate the context window size needed for this task"""
        
        # Base estimate from task content length
        base_tokens = len(task_info.full_description.split()) * 1.3  # rough token estimate
        
        # Add complexity multiplier
        complexity_multiplier = 1.0
        if hasattr(task_info, 'complexity') and task_info.complexity:
            try:
                complexity_score = float(task_info.complexity)
                complexity_multiplier = 1.0 + (complexity_score / 10.0)
            except:
                complexity_multiplier = 1.2
        
        # Add factors for dependencies and subtasks
        dependency_tokens = len(task_info.dependencies) * 500  # Assume 500 tokens per dependency context
        subtask_tokens = len(task_info.subtasks) * 300  # Assume 300 tokens per subtask context
        
        # Add priority factor (critical tasks often need more context)
        priority_multiplier = 1.0
        if task_info.priority == TaskPriority.CRITICAL:
            priority_multiplier = 1.3
        elif task_info.priority == TaskPriority.HIGH:
            priority_multiplier = 1.2
        
        total_estimate = int((base_tokens + dependency_tokens + subtask_tokens) * complexity_multiplier * priority_multiplier)
        
        # Ensure reasonable bounds
        return max(min(total_estimate, 150000), 2000)  # 2K to 150K tokens
    
    async def _calculate_specialization_score(self, task_info: TaskInfo, taskmaster_type: TaskMasterTaskType) -> float:
        """Calculate how specialized/complex this task is (0-1 scale)"""
        
        score = 0.5  # Base score
        
        # Increase based on task type complexity
        complex_types = {
            TaskMasterTaskType.SCALING_OPTIMIZATION: 0.9,
            TaskMasterTaskType.ANALYTICS_DEVELOPMENT: 0.8,
            TaskMasterTaskType.ARCHITECTURE: 0.9,
            TaskMasterTaskType.INTEGRATION_SETUP: 0.7,
            TaskMasterTaskType.ERROR_RECOVERY: 0.8,
            TaskMasterTaskType.COST_TRACKING: 0.6,
            TaskMasterTaskType.TERMINAL_INTERFACE: 0.6,
            TaskMasterTaskType.VALIDATION_TESTING: 0.5,
            TaskMasterTaskType.DOCUMENTATION: 0.4
        }
        
        score = complex_types.get(taskmaster_type, 0.5)
        
        # Adjust based on priority
        if task_info.priority == TaskPriority.CRITICAL:
            score = min(score + 0.2, 1.0)
        elif task_info.priority == TaskPriority.HIGH:
            score = min(score + 0.1, 1.0)
        
        # Adjust based on dependencies (more dependencies = more complexity)
        if len(task_info.dependencies) > 2:
            score = min(score + 0.1, 1.0)
        
        # Adjust based on subtasks
        if len(task_info.subtasks) > 5:
            score = min(score + 0.1, 1.0)
        
        return score
    
    async def _calculate_parallel_opportunity(self, 
                                            task_info: TaskInfo, 
                                            taskmaster_type: TaskMasterTaskType,
                                            base_classification: TaskClassification) -> float:
        """Calculate how much this task can benefit from parallel processing (0-1 scale)"""
        
        # Base parallel opportunity from task type patterns
        base_parallel = self.task_type_patterns.get(taskmaster_type, {}).get('parallel_factor', 0.5)
        
        # Adjust based on base classification
        if base_classification.parallel_capable:
            base_parallel = min(base_parallel + 0.2, 1.0)
        
        # Reduce for tasks with many dependencies (hard to parallelize)
        dependency_penalty = min(len(task_info.dependencies) * 0.1, 0.4)
        base_parallel = max(base_parallel - dependency_penalty, 0.1)
        
        # Increase for tasks with subtasks (can often be parallelized)
        if len(task_info.subtasks) > 3:
            base_parallel = min(base_parallel + 0.2, 1.0)
        
        # Specific adjustments for known parallelizable task types
        if taskmaster_type in [TaskMasterTaskType.ANALYTICS_DEVELOPMENT, TaskMasterTaskType.VALIDATION_TESTING]:
            base_parallel = min(base_parallel + 0.3, 1.0)
        
        return base_parallel
    
    async def _determine_optimal_providers(self,
                                         task_info: TaskInfo,
                                         taskmaster_type: TaskMasterTaskType,
                                         base_classification: TaskClassification,
                                         context_window_needs: int) -> Tuple[str, List[str]]:
        """Determine optimal and fallback providers using TreeQuest optimization"""
        
        # Filter providers by context window capability
        suitable_providers = []
        for provider, specs in self.provider_specializations.items():
            if specs['context_window'] >= context_window_needs:
                suitable_providers.append(provider)
        
        if not suitable_providers:
            logger.warning(f"No providers can handle context window {context_window_needs}, using defaults")
            suitable_providers = ['claude_code', 'gpt4', 'gemini']
        
        # Score providers based on specialization
        provider_scores = {}
        for provider in suitable_providers:
            specs = self.provider_specializations[provider]
            
            # Base score from specialization match
            base_score = 0.5
            if taskmaster_type.value in specs['strengths']:
                base_score = 0.9
            
            # Adjust based on quality score
            quality_factor = specs['quality_score']
            
            # Adjust based on task priority and cost considerations
            priority_factor = 1.0
            if task_info.priority == TaskPriority.CRITICAL:
                # For critical tasks, prefer quality over cost
                if specs['cost_tier'] == 'premium':
                    priority_factor = 1.2
            elif task_info.priority == TaskPriority.LOW:
                # For low priority, prefer cost over quality
                if specs['cost_tier'] == 'cheap':
                    priority_factor = 1.3
            
            # Combine factors
            final_score = base_score * quality_factor * priority_factor
            provider_scores[provider] = final_score
        
        # Sort providers by score
        sorted_providers = sorted(provider_scores.items(), key=lambda x: x[1], reverse=True)
        
        optimal_provider = sorted_providers[0][0]
        fallback_providers = [p[0] for p in sorted_providers[1:4]]  # Top 3 fallbacks
        
        return optimal_provider, fallback_providers
    
    async def optimize_prompt_for_provider(self, prompt: str, provider: str, classification: TaskMasterClassification) -> str:
        """Optimize prompt for specific provider capabilities"""
        
        provider_specs = self.provider_specializations.get(provider, {})
        context_window = provider_specs.get('context_window', 32000)
        
        # Start with base prompt
        optimized_prompt = prompt
        
        # Add provider-specific instructions
        if provider == 'claude_code':
            optimized_prompt = f"""You are an expert system architect working on enterprise-scale TreeQuest optimization. 
Your task requires deep technical analysis and implementation planning.

Task Classification: {classification.taskmaster_type.value}
Specialization Score: {classification.specialization_score:.2f}
Priority: {classification.task_info.priority.value}

{prompt}

Please provide a comprehensive implementation approach with specific technical details, considering TreeQuest optimization principles and enterprise requirements."""

        elif provider in ['gpt4', 'gpt4o']:
            optimized_prompt = f"""You are a technical specialist focusing on {classification.taskmaster_type.value} implementation.

Task Details:
- Type: {classification.taskmaster_type.value}
- Priority: {classification.task_info.priority.value}
- Dependencies: {len(classification.task_info.dependencies)}

{prompt}

Provide detailed implementation steps with clear acceptance criteria and technical specifications."""

        elif provider == 'gemini':
            optimized_prompt = f"""Analyze and implement this {classification.taskmaster_type.value} task with focus on efficiency and scalability.

Context: TaskMaster Task #{classification.task_info.id}
Parallel Opportunity: {classification.parallel_opportunity:.2f}

{prompt}

Focus on practical implementation with consideration for parallel processing opportunities and resource optimization."""

        elif provider == 'codestral':
            optimized_prompt = f"""Code-focused implementation for {classification.taskmaster_type.value}:

{prompt}

Provide specific code implementations, configurations, and technical solutions with emphasis on clean, maintainable code."""

        elif provider == 'perplexity':
            optimized_prompt = f"""Research and analyze this {classification.taskmaster_type.value} task:

{prompt}

Provide research-backed recommendations, best practices, and implementation guidance based on current industry standards."""

        # Ensure prompt fits in context window (leave room for response)
        max_prompt_tokens = int(context_window * 0.7)  # Use 70% of context window for prompt
        if len(optimized_prompt.split()) * 1.3 > max_prompt_tokens:  # Rough token estimate
            # Truncate prompt intelligently
            words = optimized_prompt.split()
            target_words = int(max_prompt_tokens / 1.3)
            if target_words < len(words):
                optimized_prompt = ' '.join(words[:target_words]) + "\n\n[Note: Prompt truncated due to context window limits]"
        
        return optimized_prompt
    
    async def route_task_to_optimal_llm(self, classification: TaskMasterClassification) -> Dict[str, Any]:
        """Create optimized route for TaskMaster task"""
        
        # Get TreeQuest route optimization
        optimized_route = await self.route_optimizer.optimize_route(
            classification.base_classification,
            strategy=OptimizationStrategy.BALANCED
        )
        
        # Override with TaskMaster-specific provider selection
        optimal_route = OptimizedRoute(
            primary_provider=classification.optimal_provider,
            fallback_providers=classification.fallback_providers,
            strategy=OptimizationStrategy.BALANCED,
            confidence=0.85 + (classification.specialization_score * 0.1),
            expected_performance={
                'execution_time': 30.0 + (classification.specialization_score * 60.0),
                'success_rate': 0.85 + (classification.specialization_score * 0.1),
                'quality_score': 0.8 + (classification.specialization_score * 0.15),
                'parallel_efficiency': classification.parallel_opportunity
            },
            parallel_capable=classification.parallel_opportunity > 0.6,
            estimated_cost=0.01 * (1.0 + classification.specialization_score),
            routing_metadata={
                'taskmaster_optimized': True,
                'task_id': classification.task_info.id,
                'task_type': classification.taskmaster_type.value,
                'context_window_needs': classification.context_window_needs,
                'priority': classification.task_info.priority.value
            }
        )
        
        return {
            'classification': classification,
            'optimized_route': optimal_route,
            'routing_confidence': optimal_route.confidence,
            'treequest_optimized': True
        }
    
    def get_router_stats(self) -> Dict[str, Any]:
        """Get task-specific router statistics"""
        
        return {
            'total_providers': len(self.provider_specializations),
            'provider_capabilities': {
                provider: {
                    'strengths': len(specs['strengths']),
                    'context_window': specs['context_window'],
                    'cost_tier': specs['cost_tier'],
                    'quality_score': specs['quality_score']
                }
                for provider, specs in self.provider_specializations.items()
            },
            'task_type_patterns': len(self.task_type_patterns),
            'supported_task_types': [t.value for t in TaskMasterTaskType],
            'treequest_integration': {
                'base_router': 'Enhanced TaskRouter',
                'route_optimizer': 'TreeQuest Route Optimization',
                'optimization_strategies': 4
            }
        }
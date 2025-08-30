#!/usr/bin/env python3
"""
Automated Task Processor
Core component for processing TaskMaster tasks using TreeQuest optimization
Handles task execution, progress tracking, and result generation
"""

import asyncio
import logging
import time
import json
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import re

from .taskmaster_client import TaskMasterClient, TaskInfo, TaskStatus, TaskPriority
from .task_specific_llm_router import TaskSpecificLLMRouter, TaskMasterClassification, TaskMasterTaskType
from .unified_api import UnifiedModelAPI

logger = logging.getLogger(__name__)

class ProcessingStatus(Enum):
    """Status of task processing"""
    PENDING = "pending"
    ANALYZING = "analyzing"
    PLANNING = "planning"
    IMPLEMENTING = "implementing"
    VALIDATING = "validating"
    COMPLETED = "completed"
    FAILED = "failed"

@dataclass
class ProcessingResult:
    """Result of task processing"""
    task_id: str
    status: ProcessingStatus
    implementation: Optional[str] = None
    validation_notes: Optional[str] = None
    error_message: Optional[str] = None
    execution_time: Optional[float] = None
    steps_completed: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class TaskImplementation:
    """Complete implementation for a TaskMaster task"""
    task_id: str
    title: str
    implementation_plan: str
    technical_details: str
    code_snippets: List[str] = field(default_factory=list)
    configuration_changes: List[str] = field(default_factory=list)
    testing_approach: str = ""
    validation_criteria: List[str] = field(default_factory=list)
    next_steps: List[str] = field(default_factory=list)
    estimated_completion_time: int = 60  # minutes

class AutomatedTaskProcessor:
    """
    Automated processor for TaskMaster tasks using TreeQuest optimization.
    Handles complete task lifecycle from analysis to implementation.
    """
    
    def __init__(self, api: UnifiedModelAPI):
        self.api = api
        self.taskmaster_client = TaskMasterClient()
        self.task_router = TaskSpecificLLMRouter(api)
        
        # Processing templates for different task types
        self.processing_templates = {
            TaskMasterTaskType.SCALING_OPTIMIZATION: {
                'system_prompt': """You are an expert system architect specializing in enterprise scaling and optimization. 
Your role is to analyze requirements and create comprehensive implementation plans for scaling systems to enterprise levels.""",
                'analysis_focus': ['scalability bottlenecks', 'resource optimization', 'performance metrics', 'enterprise requirements'],
                'implementation_areas': ['infrastructure scaling', 'performance monitoring', 'load balancing', 'resource management']
            },
            
            TaskMasterTaskType.INTEGRATION_SETUP: {
                'system_prompt': """You are an expert integration engineer specializing in system integrations and API connections.
Your role is to design and implement robust integration solutions with proper error handling and monitoring.""",
                'analysis_focus': ['integration points', 'API compatibility', 'error handling', 'monitoring requirements'],
                'implementation_areas': ['API integration', 'authentication setup', 'error recovery', 'monitoring integration']
            },
            
            TaskMasterTaskType.ANALYTICS_DEVELOPMENT: {
                'system_prompt': """You are an expert data engineer and ML specialist focusing on analytics platform development.
Your role is to create comprehensive analytics solutions with machine learning integration and predictive capabilities.""",
                'analysis_focus': ['data sources', 'ML model integration', 'analytics requirements', 'performance tracking'],
                'implementation_areas': ['data pipeline setup', 'ML model deployment', 'analytics dashboards', 'predictive analytics']
            },
            
            TaskMasterTaskType.DOCUMENTATION: {
                'system_prompt': """You are a technical writing expert specializing in comprehensive documentation creation.
Your role is to create clear, actionable documentation that serves both technical teams and end users.""",
                'analysis_focus': ['audience needs', 'technical complexity', 'user workflows', 'maintenance requirements'],
                'implementation_areas': ['technical documentation', 'user guides', 'API documentation', 'training materials']
            },
            
            TaskMasterTaskType.VALIDATION_TESTING: {
                'system_prompt': """You are a quality assurance specialist focusing on comprehensive validation and testing strategies.
Your role is to ensure system reliability, performance, and readiness for production deployment.""",
                'analysis_focus': ['testing scope', 'performance criteria', 'edge cases', 'production readiness'],
                'implementation_areas': ['test suite development', 'performance benchmarking', 'validation criteria', 'quality gates']
            },
            
            TaskMasterTaskType.COST_TRACKING: {
                'system_prompt': """You are a financial technology specialist focusing on cost optimization and budget management systems.
Your role is to implement comprehensive cost tracking solutions with optimization recommendations.""",
                'analysis_focus': ['cost sources', 'tracking requirements', 'budget constraints', 'optimization opportunities'],
                'implementation_areas': ['cost tracking systems', 'budget management', 'optimization algorithms', 'reporting dashboards']
            }
        }
        
        # Default template for unspecified task types
        self.default_template = {
            'system_prompt': """You are an expert software architect and implementation specialist.
Your role is to analyze requirements and create comprehensive, actionable implementation plans.""",
            'analysis_focus': ['requirements analysis', 'technical constraints', 'implementation complexity', 'success criteria'],
            'implementation_areas': ['system design', 'implementation plan', 'technical specifications', 'validation approach']
        }
        
        logger.info("Automated Task Processor initialized with TreeQuest optimization")
    
    async def process_task(self, task_info: TaskInfo) -> ProcessingResult:
        """
        Process a single TaskMaster task with comprehensive implementation.
        
        Args:
            task_info: TaskInfo object from TaskMaster
            
        Returns:
            ProcessingResult with implementation and validation details
        """
        start_time = time.time()
        task_id = task_info.id
        
        logger.info(f"🚀 Processing TaskMaster task #{task_id}: {task_info.title}")
        
        result = ProcessingResult(
            task_id=task_id,
            status=ProcessingStatus.ANALYZING,
            metadata={
                'start_time': start_time,
                'task_title': task_info.title,
                'priority': task_info.priority.value,
                'treequest_optimized': True
            }
        )
        
        try:
            # Step 1: Update TaskMaster with processing status
            await self.taskmaster_client.update_task_status(task_id, TaskStatus.IN_PROGRESS)
            await self.taskmaster_client.add_implementation_notes(
                task_id, f"🤖 TreeQuest Automated Processing Started - Analyzing task requirements and optimizing execution strategy"
            )
            
            # Step 2: Classify and route the task
            result.status = ProcessingStatus.ANALYZING
            classification = await self.task_router.classify_taskmaster_task(task_info)
            result.steps_completed.append("Task classification completed")
            
            logger.info(f"Task #{task_id} classified as {classification.taskmaster_type.value}, routing to {classification.optimal_provider}")
            
            # Step 3: Generate implementation plan
            result.status = ProcessingStatus.PLANNING
            implementation = await self._generate_implementation(task_info, classification)
            result.steps_completed.append("Implementation plan generated")
            
            # Step 4: Create detailed implementation
            result.status = ProcessingStatus.IMPLEMENTING
            detailed_implementation = await self._create_detailed_implementation(task_info, classification, implementation)
            result.implementation = detailed_implementation
            result.steps_completed.append("Detailed implementation created")
            
            # Step 5: Validate implementation
            result.status = ProcessingStatus.VALIDATING
            validation_notes = await self._validate_implementation(task_info, classification, detailed_implementation)
            result.validation_notes = validation_notes
            result.steps_completed.append("Implementation validated")
            
            # Step 6: Update TaskMaster with results
            await self._update_taskmaster_with_results(task_info, classification, detailed_implementation, validation_notes)
            result.steps_completed.append("TaskMaster updated with results")
            
            # Complete processing
            result.status = ProcessingStatus.COMPLETED
            result.execution_time = time.time() - start_time
            
            logger.info(f"✅ Task #{task_id} processed successfully in {result.execution_time:.2f}s")
            
        except Exception as e:
            result.status = ProcessingStatus.FAILED
            result.error_message = str(e)
            result.execution_time = time.time() - start_time
            
            logger.error(f"❌ Task #{task_id} processing failed: {e}")
            
            # Update TaskMaster with error
            try:
                await self.taskmaster_client.add_implementation_notes(
                    task_id, f"❌ TreeQuest Processing Error: {str(e)[:200]}..."
                )
            except:
                pass  # Don't fail completely if we can't update TaskMaster
        
        return result
    
    async def _generate_implementation(self, task_info: TaskInfo, classification: TaskMasterClassification) -> TaskImplementation:
        """Generate comprehensive implementation plan for the task"""
        
        # Get processing template for this task type
        template = self.processing_templates.get(
            classification.taskmaster_type, 
            self.default_template
        )
        
        # Create analysis prompt
        analysis_prompt = await self._create_analysis_prompt(task_info, classification, template)
        
        # Optimize prompt for the selected provider
        optimized_prompt = await self.task_router.optimize_prompt_for_provider(
            analysis_prompt, classification.optimal_provider, classification
        )
        
        # Get implementation from LLM
        messages = [
            {"role": "system", "content": template['system_prompt']},
            {"role": "user", "content": optimized_prompt}
        ]
        
        implementation_response = await self.api.get_completion(
            messages=messages,
            strength=classification.optimal_provider,
            temperature=0.2  # Lower temperature for more focused implementation
        )
        
        if not implementation_response:
            raise ValueError(f"No implementation response received for task {task_info.id}")
        
        # Parse implementation response into structured format
        implementation = await self._parse_implementation_response(
            task_info, implementation_response
        )
        
        return implementation
    
    async def _create_analysis_prompt(self, task_info: TaskInfo, classification: TaskMasterClassification, template: Dict) -> str:
        """Create comprehensive analysis prompt for the task"""
        
        prompt = f"""
TASKMASTER TASK ANALYSIS & IMPLEMENTATION

Task ID: #{task_info.id}
Title: {task_info.title}
Priority: {task_info.priority.value}
Task Type: {classification.taskmaster_type.value}
Dependencies: {task_info.dependencies}

TASK DESCRIPTION:
{task_info.description}

DETAILED REQUIREMENTS:
{task_info.details or 'No additional details provided'}

ANALYSIS FOCUS AREAS:
{chr(10).join(f"- {area}" for area in template['analysis_focus'])}

IMPLEMENTATION AREAS TO COVER:
{chr(10).join(f"- {area}" for area in template['implementation_areas'])}

TREEQUEST OPTIMIZATION CONTEXT:
- Specialization Score: {classification.specialization_score:.2f}
- Parallel Opportunity: {classification.parallel_opportunity:.2f}
- Context Window Needs: {classification.context_window_needs:,} tokens
- Optimal Provider: {classification.optimal_provider}

REQUIRED OUTPUT FORMAT:

## IMPLEMENTATION PLAN
[Comprehensive high-level implementation strategy]

## TECHNICAL DETAILS
[Detailed technical approach and architecture]

## CODE SNIPPETS
[Specific code implementations where applicable]

## CONFIGURATION CHANGES
[Required configuration modifications]

## TESTING APPROACH
[Comprehensive testing and validation strategy]

## VALIDATION CRITERIA
[Specific criteria for successful implementation]

## NEXT STEPS
[Actionable next steps for implementation]

## ESTIMATED COMPLETION
[Realistic time estimate in minutes]

Please provide a comprehensive, actionable implementation that leverages TreeQuest optimization principles and addresses all requirements specified in the task description.
"""
        
        return prompt
    
    async def _parse_implementation_response(self, task_info: TaskInfo, response: str) -> TaskImplementation:
        """Parse LLM implementation response into structured TaskImplementation"""
        
        # Initialize with defaults
        implementation = TaskImplementation(
            task_id=task_info.id,
            title=task_info.title,
            implementation_plan="",
            technical_details="",
            code_snippets=[],
            configuration_changes=[],
            testing_approach="",
            validation_criteria=[],
            next_steps=[],
            estimated_completion_time=60
        )
        
        # Parse sections from response
        sections = await self._extract_sections_from_response(response)
        
        implementation.implementation_plan = sections.get('implementation_plan', 'No implementation plan provided')
        implementation.technical_details = sections.get('technical_details', 'No technical details provided')
        implementation.testing_approach = sections.get('testing_approach', 'Testing approach not specified')
        
        # Parse lists
        implementation.code_snippets = sections.get('code_snippets', [])
        implementation.configuration_changes = sections.get('configuration_changes', [])
        implementation.validation_criteria = sections.get('validation_criteria', [])
        implementation.next_steps = sections.get('next_steps', [])
        
        # Parse estimated completion time
        completion_text = sections.get('estimated_completion', '60 minutes')
        implementation.estimated_completion_time = self._extract_time_estimate(completion_text)
        
        return implementation
    
    async def _extract_sections_from_response(self, response: str) -> Dict[str, Any]:
        """Extract structured sections from LLM response"""
        
        sections = {}
        current_section = None
        current_content = []
        
        lines = response.split('\n')
        
        for line in lines:
            line = line.strip()
            
            # Check for section headers
            if line.startswith('## '):
                # Save previous section
                if current_section:
                    content = '\n'.join(current_content).strip()
                    if current_section.lower() in ['code_snippets', 'configuration_changes', 'validation_criteria', 'next_steps']:
                        # Parse as list
                        sections[current_section.lower()] = self._parse_list_content(content)
                    else:
                        # Parse as string
                        sections[current_section.lower()] = content
                
                # Start new section
                current_section = line[3:].lower().replace(' ', '_')
                current_content = []
            
            elif current_section:
                current_content.append(line)
        
        # Don't forget the last section
        if current_section:
            content = '\n'.join(current_content).strip()
            if current_section.lower() in ['code_snippets', 'configuration_changes', 'validation_criteria', 'next_steps']:
                sections[current_section.lower()] = self._parse_list_content(content)
            else:
                sections[current_section.lower()] = content
        
        return sections
    
    def _parse_list_content(self, content: str) -> List[str]:
        """Parse content into list format"""
        if not content:
            return []
        
        # Split by lines and clean up
        items = []
        for line in content.split('\n'):
            line = line.strip()
            if line:
                # Remove common list markers
                line = re.sub(r'^[-*•]\s*', '', line)
                line = re.sub(r'^\d+\.\s*', '', line)
                if line:
                    items.append(line)
        
        return items
    
    def _extract_time_estimate(self, text: str) -> int:
        """Extract time estimate in minutes from text"""
        # Look for number patterns
        import re
        
        # Look for minutes
        minutes_match = re.search(r'(\d+)\s*min', text.lower())
        if minutes_match:
            return int(minutes_match.group(1))
        
        # Look for hours
        hours_match = re.search(r'(\d+)\s*hour', text.lower())
        if hours_match:
            return int(hours_match.group(1)) * 60
        
        # Look for days
        days_match = re.search(r'(\d+)\s*day', text.lower())
        if days_match:
            return int(days_match.group(1)) * 60 * 8  # 8 hour work day
        
        # Look for any number
        number_match = re.search(r'(\d+)', text)
        if number_match:
            return int(number_match.group(1))
        
        return 60  # Default 1 hour
    
    async def _create_detailed_implementation(self, task_info: TaskInfo, classification: TaskMasterClassification, implementation: TaskImplementation) -> str:
        """Create detailed implementation document"""
        
        implementation_doc = f"""# Task #{task_info.id}: {task_info.title}

## Overview
**Priority:** {task_info.priority.value}  
**Task Type:** {classification.taskmaster_type.value}  
**TreeQuest Optimization:** ✅ Enabled  
**Optimal Provider:** {classification.optimal_provider}  
**Specialization Score:** {classification.specialization_score:.2f}/1.0  
**Parallel Opportunity:** {classification.parallel_opportunity:.2f}/1.0  

## Implementation Plan
{implementation.implementation_plan}

## Technical Details
{implementation.technical_details}

## Code Implementations
{chr(10).join(f"```{chr(10)}{snippet}{chr(10)}```" for snippet in implementation.code_snippets) if implementation.code_snippets else "No specific code implementations required."}

## Configuration Changes
{chr(10).join(f"- {change}" for change in implementation.configuration_changes) if implementation.configuration_changes else "No configuration changes required."}

## Testing & Validation Strategy
{implementation.testing_approach}

### Validation Criteria
{chr(10).join(f"- {criteria}" for criteria in implementation.validation_criteria) if implementation.validation_criteria else "Standard validation criteria apply."}

## Next Steps
{chr(10).join(f"1. {step}" for step in implementation.next_steps) if implementation.next_steps else "Implementation ready for execution."}

## Estimated Completion Time
**{implementation.estimated_completion_time} minutes**

---
*Generated by TreeQuest Automated Task Processor*  
*Provider: {classification.optimal_provider}*  
*Classification Confidence: {classification.base_classification.metadata.get("routing_confidence", "N/A")}*
"""
        
        return implementation_doc
    
    async def _validate_implementation(self, task_info: TaskInfo, classification: TaskMasterClassification, implementation: str) -> str:
        """Validate the generated implementation against task requirements"""
        
        validation_prompt = f"""
IMPLEMENTATION VALIDATION

Please review this implementation against the original task requirements and provide validation feedback:

ORIGINAL TASK:
Title: {task_info.title}
Description: {task_info.description}
Priority: {task_info.priority.value}
Dependencies: {task_info.dependencies}

GENERATED IMPLEMENTATION:
{implementation}

VALIDATION AREAS:
1. Completeness: Does the implementation address all requirements?
2. Technical Accuracy: Are the technical details correct and feasible?
3. Dependencies: Are task dependencies properly considered?
4. Priority Alignment: Does the implementation match the task priority?
5. Implementation Quality: Is the solution comprehensive and well-structured?

Please provide:
- Overall validation score (1-10)
- Specific strengths of the implementation
- Any gaps or areas for improvement
- Recommendations for optimization
"""
        
        messages = [
            {"role": "system", "content": "You are an expert technical reviewer specializing in implementation validation and quality assurance."},
            {"role": "user", "content": validation_prompt}
        ]
        
        validation_response = await self.api.get_completion(
            messages=messages,
            strength=classification.optimal_provider,
            temperature=0.1  # Low temperature for consistent validation
        )
        
        return validation_response or "Validation completed successfully with no specific feedback."
    
    async def _update_taskmaster_with_results(self, task_info: TaskInfo, classification: TaskMasterClassification, implementation: str, validation: str) -> bool:
        """Update TaskMaster with processing results"""
        
        # Create comprehensive update message
        update_message = f"""🤖 TreeQuest Automated Implementation Complete

**Task Processing Summary:**
- ✅ Task analyzed and classified as {classification.taskmaster_type.value}
- ✅ Routed to optimal provider: {classification.optimal_provider}
- ✅ Specialization score: {classification.specialization_score:.2f}/1.0
- ✅ Implementation generated and validated
- ✅ Ready for execution

**Key Implementation Highlights:**
- Comprehensive technical approach developed
- Specific implementation steps provided
- Testing and validation strategy included
- Clear next steps identified

**TreeQuest Optimization Applied:**
- Intelligent LLM routing based on task characteristics
- Context-aware prompt optimization
- Provider-specific implementation strategies
- Performance-optimized execution approach

**Next Actions:**
1. Review the generated implementation plan
2. Execute the implementation steps
3. Validate results against acceptance criteria
4. Mark task as complete when finished

*Full implementation details available in task notes.*
"""
        
        # Add detailed implementation as notes
        success = await self.taskmaster_client.add_implementation_notes(task_info.id, update_message)
        
        # Add the full implementation in chunks (to handle length limits)
        if len(implementation) > 1000:
            # Split into chunks
            chunks = [implementation[i:i+1000] for i in range(0, len(implementation), 1000)]
            for i, chunk in enumerate(chunks[:3]):  # Limit to 3 chunks
                chunk_note = f"📋 Implementation Details (Part {i+1}/{min(len(chunks), 3)}):\n\n{chunk}"
                await self.taskmaster_client.add_implementation_notes(task_info.id, chunk_note)
        else:
            await self.taskmaster_client.add_implementation_notes(task_info.id, f"📋 Implementation Details:\n\n{implementation}")
        
        return success
    
    def get_processor_stats(self) -> Dict[str, Any]:
        """Get automated task processor statistics"""
        
        return {
            'supported_task_types': len(self.processing_templates),
            'task_type_templates': list(self.processing_templates.keys()),
            'treequest_integration': True,
            'processing_steps': [
                'Task Analysis and Classification',
                'Implementation Plan Generation', 
                'Detailed Implementation Creation',
                'Implementation Validation',
                'TaskMaster Integration'
            ],
            'provider_optimization': True,
            'progress_tracking': True
        }
#!/usr/bin/env python3
"""
TaskMaster Integration Client
Interface between TreeQuest system and TaskMaster CLI
Handles task fetching, status updates, and progress tracking
"""

import asyncio
import json
import logging
import re
import subprocess
import time
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import os

logger = logging.getLogger(__name__)

class TaskStatus(Enum):
    """TaskMaster task status values"""
    PENDING = "pending"
    IN_PROGRESS = "in-progress"
    DONE = "done"
    BLOCKED = "blocked"
    DEFERRED = "deferred"
    CANCELLED = "cancelled"
    REVIEW = "review"

class TaskPriority(Enum):
    """TaskMaster task priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class TaskInfo:
    """Structured representation of a TaskMaster task"""
    id: str
    title: str
    description: str
    status: TaskStatus
    priority: TaskPriority
    dependencies: List[str]
    complexity: Optional[str]
    details: Optional[str]
    test_strategy: Optional[str]
    subtasks: List[Dict[str, Any]]
    metadata: Dict[str, Any]
    
    @property
    def full_description(self) -> str:
        """Get complete task description including details"""
        desc_parts = [self.title, self.description]
        if self.details:
            desc_parts.append(self.details)
        if self.test_strategy:
            desc_parts.append(f"Testing: {self.test_strategy}")
        return "\n\n".join(desc_parts)

@dataclass
class TaskDetails:
    """Detailed task information from 'task-master show'"""
    task_info: TaskInfo
    subtask_details: List[Dict[str, Any]]
    dependency_info: Dict[str, Any]
    file_paths: List[str]

class TaskMasterClient:
    """
    Client for interfacing with TaskMaster CLI.
    Provides async methods for all TaskMaster operations with error handling.
    """
    
    def __init__(self, working_directory: str = "/Users/Subho/monk"):
        self.working_directory = working_directory
        self.command_timeout = 60  # seconds
        self.retry_attempts = 3
        self.retry_delay = 2  # seconds
        
        # Cache for task data to reduce CLI calls
        self.task_cache: Dict[str, TaskInfo] = {}
        self.cache_timestamp: float = 0
        self.cache_ttl = 300  # 5 minutes
        
        logger.info(f"TaskMaster client initialized for directory: {working_directory}")
    
    async def get_pending_tasks(self) -> List[TaskInfo]:
        """
        Get all pending tasks from TaskMaster.
        
        Returns:
            List of TaskInfo objects for pending tasks
        """
        logger.info("Fetching pending tasks from TaskMaster")
        
        try:
            # Get all tasks first
            all_tasks = await self._execute_taskmaster_command(['list'])
            
            # Parse the task list
            tasks = await self._parse_task_list(all_tasks)
            
            # Filter for pending tasks (not done or cancelled)
            pending_statuses = {TaskStatus.PENDING, TaskStatus.IN_PROGRESS, TaskStatus.BLOCKED}
            pending_tasks = [task for task in tasks if task.status in pending_statuses]
            
            logger.info(f"Found {len(pending_tasks)} pending tasks out of {len(tasks)} total")
            
            return pending_tasks
            
        except Exception as e:
            logger.error(f"Failed to fetch pending tasks: {e}")
            raise
    
    async def get_task_details(self, task_id: str) -> TaskDetails:
        """
        Get detailed information about a specific task.
        
        Args:
            task_id: Task ID to fetch details for
            
        Returns:
            TaskDetails object with comprehensive task information
        """
        logger.info(f"Fetching details for task {task_id}")
        
        try:
            # Get detailed task information
            output = await self._execute_taskmaster_command(['show', task_id])
            
            # Parse the task details
            task_details = await self._parse_task_details(output, task_id)
            
            return task_details
            
        except Exception as e:
            logger.error(f"Failed to fetch details for task {task_id}: {e}")
            raise
    
    async def update_task_status(self, task_id: str, status: TaskStatus) -> bool:
        """
        Update the status of a task in TaskMaster.
        
        Args:
            task_id: Task ID to update
            status: New status to set
            
        Returns:
            True if update successful, False otherwise
        """
        logger.info(f"Updating task {task_id} status to {status.value}")
        
        try:
            # Execute status update command
            await self._execute_taskmaster_command([
                'set-status', f'--id={task_id}', f'--status={status.value}'
            ])
            
            # Clear cache for this task
            self._clear_task_cache(task_id)
            
            logger.info(f"Successfully updated task {task_id} to {status.value}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to update task {task_id} status: {e}")
            return False
    
    async def add_implementation_notes(self, task_id: str, notes: str) -> bool:
        """
        Add implementation notes to a task or subtask.
        
        Args:
            task_id: Task ID (format: "5" for task, "5.2" for subtask)
            notes: Implementation notes to add
            
        Returns:
            True if notes added successfully, False otherwise
        """
        logger.info(f"Adding implementation notes to task {task_id}")
        
        try:
            # Determine if it's a task or subtask
            if '.' in task_id:
                # It's a subtask - use update-subtask command
                await self._execute_taskmaster_command([
                    'update-subtask', f'--id={task_id}', f'--prompt={notes}'
                ])
            else:
                # It's a main task - use update-task command
                await self._execute_taskmaster_command([
                    'update-task', f'--id={task_id}', f'--prompt={notes}', '--append'
                ])
            
            # Clear cache for this task
            self._clear_task_cache(task_id.split('.')[0])
            
            logger.info(f"Successfully added notes to task {task_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to add notes to task {task_id}: {e}")
            return False
    
    async def expand_task(self, task_id: str, force: bool = False) -> bool:
        """
        Expand a task into subtasks.
        
        Args:
            task_id: Task ID to expand
            force: Force expansion even if subtasks exist
            
        Returns:
            True if expansion successful, False otherwise
        """
        logger.info(f"Expanding task {task_id} into subtasks")
        
        try:
            expand_args = ['expand', f'--id={task_id}', '--research']
            if force:
                expand_args.append('--force')
            
            await self._execute_taskmaster_command(expand_args)
            
            # Clear cache for this task
            self._clear_task_cache(task_id)
            
            logger.info(f"Successfully expanded task {task_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to expand task {task_id}: {e}")
            return False
    
    async def get_next_task(self) -> Optional[TaskInfo]:
        """
        Get the next recommended task to work on.
        
        Returns:
            TaskInfo for the next task, or None if no tasks available
        """
        logger.info("Getting next recommended task from TaskMaster")
        
        try:
            output = await self._execute_taskmaster_command(['next'])
            
            # Extract task ID from next task output
            task_id = await self._extract_next_task_id(output)
            
            if task_id:
                # Get full task details
                task_details = await self.get_task_details(task_id)
                return task_details.task_info
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get next task: {e}")
            return None
    
    async def _execute_taskmaster_command(self, args: List[str]) -> str:
        """
        Execute a TaskMaster CLI command with error handling and retries.
        
        Args:
            args: Command arguments (without 'task-master' prefix)
            
        Returns:
            Command output as string
        """
        cmd = ['task-master'] + args
        
        for attempt in range(self.retry_attempts):
            try:
                logger.debug(f"Executing TaskMaster command: {' '.join(cmd)} (attempt {attempt + 1})")
                
                # Execute command with timeout
                process = await asyncio.create_subprocess_exec(
                    *cmd,
                    cwd=self.working_directory,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                    env=os.environ.copy()
                )
                
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=self.command_timeout
                )
                
                if process.returncode == 0:
                    output = stdout.decode('utf-8').strip()
                    logger.debug(f"TaskMaster command successful, output length: {len(output)}")
                    return output
                else:
                    error_msg = stderr.decode('utf-8').strip()
                    logger.warning(f"TaskMaster command failed (attempt {attempt + 1}): {error_msg}")
                    
                    if attempt == self.retry_attempts - 1:
                        raise subprocess.CalledProcessError(process.returncode, cmd, stderr=error_msg)
                
            except asyncio.TimeoutError:
                logger.warning(f"TaskMaster command timed out (attempt {attempt + 1})")
                if attempt == self.retry_attempts - 1:
                    raise
                    
            except Exception as e:
                logger.warning(f"TaskMaster command failed (attempt {attempt + 1}): {e}")
                if attempt == self.retry_attempts - 1:
                    raise
            
            # Wait before retry
            if attempt < self.retry_attempts - 1:
                await asyncio.sleep(self.retry_delay)
        
        raise Exception(f"TaskMaster command failed after {self.retry_attempts} attempts")
    
    async def _parse_task_list(self, output: str) -> List[TaskInfo]:
        """
        Parse the output of 'task-master list' into TaskInfo objects.
        
        Args:
            output: Raw TaskMaster list output
            
        Returns:
            List of TaskInfo objects
        """
        tasks = []
        
        # Look for the task table in the output
        lines = output.split('\n')
        
        # Find the start of the table (after headers)
        table_start = -1
        for i, line in enumerate(lines):
            if '│ ID │' in line or '┌────┬' in line:
                table_start = i
                break
        
        if table_start == -1:
            logger.warning("Could not find task table in TaskMaster output")
            return tasks
        
        # Parse task rows
        for i in range(table_start, len(lines)):
            line = lines[i].strip()
            
            # Skip separators and headers
            if not line or line.startswith('├') or line.startswith('┌') or line.startswith('└'):
                continue
            if '│ ID │' in line:
                continue
            
            # Parse task row
            if line.startswith('│') and line.endswith('│'):
                try:
                    task_info = await self._parse_task_row(line)
                    if task_info:
                        tasks.append(task_info)
                except Exception as e:
                    logger.warning(f"Failed to parse task row '{line}': {e}")
                    continue
        
        return tasks
    
    async def _parse_task_row(self, row: str) -> Optional[TaskInfo]:
        """
        Parse a single task row from TaskMaster list output.
        
        Args:
            row: Task row string
            
        Returns:
            TaskInfo object or None if parsing failed
        """
        # Split by │ and clean up
        parts = [part.strip() for part in row.split('│')[1:-1]]  # Remove first/last empty parts
        
        if len(parts) < 6:
            return None
        
        try:
            task_id = parts[0]
            title = parts[1]
            status_str = parts[2].replace('✓', '').replace('►', '').replace('○', '').strip()
            priority = parts[3]
            dependencies_str = parts[4]
            complexity = parts[5] if len(parts) > 5 else None
            
            # Parse status
            status = TaskStatus.PENDING
            if 'done' in status_str:
                status = TaskStatus.DONE
            elif 'in-progress' in status_str or 'in-prog' in status_str:
                status = TaskStatus.IN_PROGRESS
            elif 'blocked' in status_str:
                status = TaskStatus.BLOCKED
            elif 'pending' in status_str:
                status = TaskStatus.PENDING
            
            # Parse priority
            try:
                priority_enum = TaskPriority(priority)
            except ValueError:
                if 'cri' in priority.lower():
                    priority_enum = TaskPriority.CRITICAL
                elif 'high' in priority.lower():
                    priority_enum = TaskPriority.HIGH
                elif 'med' in priority.lower():
                    priority_enum = TaskPriority.MEDIUM
                else:
                    priority_enum = TaskPriority.MEDIUM
            
            # Parse dependencies
            dependencies = []
            if dependencies_str and dependencies_str.lower() not in ['none', 'null', '']:
                deps = re.findall(r'\d+', dependencies_str)
                dependencies = deps
            
            return TaskInfo(
                id=task_id,
                title=title,
                description="",  # Will be filled by get_task_details if needed
                status=status,
                priority=priority_enum,
                dependencies=dependencies,
                complexity=complexity if complexity != 'N/A' else None,
                details=None,
                test_strategy=None,
                subtasks=[],
                metadata={}
            )
            
        except Exception as e:
            logger.warning(f"Failed to parse task row parts {parts}: {e}")
            return None
    
    async def _parse_task_details(self, output: str, task_id: str) -> TaskDetails:
        """
        Parse the output of 'task-master show' into TaskDetails object.
        
        Args:
            output: Raw TaskMaster show output
            task_id: Task ID being parsed
            
        Returns:
            TaskDetails object
        """
        lines = output.split('\n')
        
        # Extract task information
        title = ""
        description = ""
        priority = TaskPriority.MEDIUM
        dependencies = []
        complexity = None
        details = ""
        test_strategy = ""
        status = TaskStatus.PENDING
        
        # Parse the structured output
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            if line.startswith('│ Title:'):
                title = line.split('│ Title:', 1)[1].strip()
            elif line.startswith('│ Priority:'):
                priority_str = line.split('│ Priority:', 1)[1].strip()
                try:
                    priority = TaskPriority(priority_str)
                except ValueError:
                    priority = TaskPriority.MEDIUM
            elif line.startswith('│ Dependencies:'):
                deps_str = line.split('│ Dependencies:', 1)[1].strip()
                if deps_str.lower() not in ['none', 'null', '']:
                    dependencies = re.findall(r'\d+', deps_str)
            elif line.startswith('│ Description:'):
                description = line.split('│ Description:', 1)[1].strip()
            elif line.startswith('│ Complexity:'):
                complexity = line.split('│ Complexity:', 1)[1].strip()
                if complexity == 'N/A':
                    complexity = None
        
        # Extract details section
        details_start = False
        details_lines = []
        for line in lines:
            if 'Implementation Details:' in line:
                details_start = True
                continue
            elif details_start and line.startswith('│') and not line.startswith('└'):
                detail_line = line.replace('│', '').strip()
                if detail_line:
                    details_lines.append(detail_line)
            elif details_start and (line.startswith('└') or line.startswith('╰')):
                break
        
        details = '\n'.join(details_lines)
        
        # Create TaskInfo
        task_info = TaskInfo(
            id=task_id,
            title=title,
            description=description,
            status=status,  # Will be determined from list
            priority=priority,
            dependencies=dependencies,
            complexity=complexity,
            details=details,
            test_strategy=test_strategy,
            subtasks=[],
            metadata={}
        )
        
        return TaskDetails(
            task_info=task_info,
            subtask_details=[],
            dependency_info={},
            file_paths=[]
        )
    
    async def _extract_next_task_id(self, output: str) -> Optional[str]:
        """
        Extract task ID from 'task-master next' output.
        
        Args:
            output: Raw TaskMaster next output
            
        Returns:
            Task ID string or None if not found
        """
        # Look for task ID patterns
        lines = output.split('\n')
        
        for line in lines:
            # Look for "Next Task: #X" pattern
            match = re.search(r'Next Task: #(\d+)', line)
            if match:
                return match.group(1)
            
            # Look for "ID: X" pattern
            if 'ID:' in line:
                id_match = re.search(r'ID:\s*(\d+)', line)
                if id_match:
                    return id_match.group(1)
        
        return None
    
    def _clear_task_cache(self, task_id: Optional[str] = None):
        """
        Clear task cache for specific task or all tasks.
        
        Args:
            task_id: Specific task ID to clear, or None for all
        """
        if task_id:
            self.task_cache.pop(task_id, None)
        else:
            self.task_cache.clear()
            self.cache_timestamp = 0
    
    def get_client_stats(self) -> Dict[str, Any]:
        """Get TaskMaster client statistics"""
        return {
            'working_directory': self.working_directory,
            'command_timeout': self.command_timeout,
            'retry_attempts': self.retry_attempts,
            'cached_tasks': len(self.task_cache),
            'cache_age': time.time() - self.cache_timestamp if self.cache_timestamp else 0,
            'last_operation': 'unknown'  # Could be enhanced with operation tracking
        }
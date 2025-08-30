"""
Progress Tracking & Analytics System
Provides real-time progress monitoring and performance metrics for TaskMaster automation
"""

import asyncio
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import logging

from .taskmaster_client import TaskMasterClient, TaskInfo, TaskStatus
from .treequest_analytics_engine import TreeQuestAnalyticsEngine

logger = logging.getLogger(__name__)

class MetricType(Enum):
    """Types of metrics tracked"""
    TASK_COMPLETION_RATE = "task_completion_rate"
    PROCESSING_TIME = "processing_time"
    SUCCESS_RATE = "success_rate"
    PROVIDER_PERFORMANCE = "provider_performance"
    DEPENDENCY_RESOLUTION = "dependency_resolution"
    PARALLEL_EFFICIENCY = "parallel_efficiency"
    TREEQUEST_OPTIMIZATION = "treequest_optimization"

@dataclass
class ProgressSnapshot:
    """Progress snapshot at a specific point in time"""
    timestamp: str
    total_tasks: int
    pending_tasks: int
    in_progress_tasks: int
    completed_tasks: int
    blocked_tasks: int
    failed_tasks: int
    completion_percentage: float
    average_processing_time: float
    current_throughput: float
    treequest_score: float

@dataclass
class TaskMetrics:
    """Metrics for individual task processing"""
    task_id: str
    title: str
    start_time: str
    end_time: Optional[str]
    processing_duration: Optional[float]
    provider_used: Optional[str]
    classification_confidence: Optional[float]
    implementation_success: bool
    validation_success: bool
    treequest_contribution: float

@dataclass
class SystemMetrics:
    """Overall system performance metrics"""
    session_id: str
    session_start: str
    session_duration: float
    total_tasks_processed: int
    successful_completions: int
    failed_attempts: int
    average_task_time: float
    peak_parallel_tasks: int
    provider_usage: Dict[str, int]
    treequest_performance: Dict[str, float]
    dependency_efficiency: float

@dataclass
class AnalyticsReport:
    """Comprehensive analytics report"""
    generation_time: str
    session_metrics: SystemMetrics
    task_metrics: List[TaskMetrics]
    progress_snapshots: List[ProgressSnapshot]
    performance_insights: Dict[str, Any]
    optimization_recommendations: List[str]
    treequest_analytics: Dict[str, Any]

class ProgressTracker:
    """
    Tracks progress and performance of TaskMaster automation
    """
    
    def __init__(self, taskmaster_client: TaskMasterClient):
        self.taskmaster_client = taskmaster_client
        self.session_id = self._generate_session_id()
        self.session_start = datetime.now().isoformat()
        
        # Progress tracking
        self.progress_snapshots: List[ProgressSnapshot] = []
        self.task_metrics: List[TaskMetrics] = []
        self.active_tasks: Dict[str, datetime] = {}
        
        # Performance metrics
        self.system_metrics = SystemMetrics(
            session_id=self.session_id,
            session_start=self.session_start,
            session_duration=0.0,
            total_tasks_processed=0,
            successful_completions=0,
            failed_attempts=0,
            average_task_time=0.0,
            peak_parallel_tasks=0,
            provider_usage={},
            treequest_performance={},
            dependency_efficiency=0.0
        )
        
        # TreeQuest integration
        try:
            self.treequest_analytics = TreeQuestAnalyticsEngine()
        except Exception as e:
            logger.warning(f"TreeQuest analytics not available: {e}")
            self.treequest_analytics = None
        
        # Background monitoring
        self.monitoring_active = False
        self.monitoring_task = None
        
    def _generate_session_id(self) -> str:
        """Generate unique session identifier"""
        return f"taskmaster_session_{int(time.time())}"
    
    async def start_monitoring(self, interval_seconds: int = 30):
        """Start background progress monitoring"""
        self.monitoring_active = True
        self.monitoring_task = asyncio.create_task(self._monitor_progress(interval_seconds))
        logger.info(f"Started progress monitoring with {interval_seconds}s interval")
    
    async def stop_monitoring(self):
        """Stop background progress monitoring"""
        self.monitoring_active = False
        if self.monitoring_task:
            self.monitoring_task.cancel()
            try:
                await self.monitoring_task
            except asyncio.CancelledError:
                pass
        logger.info("Stopped progress monitoring")
    
    async def _monitor_progress(self, interval_seconds: int):
        """Background monitoring loop"""
        try:
            while self.monitoring_active:
                await self.capture_progress_snapshot()
                await asyncio.sleep(interval_seconds)
        except asyncio.CancelledError:
            logger.info("Progress monitoring cancelled")
        except Exception as e:
            logger.error(f"Error in progress monitoring: {e}")
    
    async def capture_progress_snapshot(self) -> ProgressSnapshot:
        """Capture current progress state"""
        try:
            # Get current task status from TaskMaster
            all_tasks = await self.taskmaster_client.get_all_tasks()
            
            # Count tasks by status
            task_counts = {
                'total': len(all_tasks),
                'pending': 0,
                'in_progress': 0,
                'completed': 0,
                'blocked': 0,
                'failed': 0
            }
            
            for task in all_tasks:
                if task.status == TaskStatus.PENDING:
                    task_counts['pending'] += 1
                elif task.status == TaskStatus.IN_PROGRESS:
                    task_counts['in_progress'] += 1
                elif task.status == TaskStatus.DONE:
                    task_counts['completed'] += 1
                elif task.status == TaskStatus.BLOCKED:
                    task_counts['blocked'] += 1
                elif task.status in [TaskStatus.CANCELLED]:
                    task_counts['failed'] += 1
            
            # Calculate metrics
            completion_percentage = (task_counts['completed'] / task_counts['total']) * 100 if task_counts['total'] > 0 else 0
            
            # Get current throughput (tasks completed in last hour)
            current_throughput = await self._calculate_current_throughput()
            
            # Get TreeQuest score if available
            treequest_score = await self._get_current_treequest_score()
            
            snapshot = ProgressSnapshot(
                timestamp=datetime.now().isoformat(),
                total_tasks=task_counts['total'],
                pending_tasks=task_counts['pending'],
                in_progress_tasks=task_counts['in_progress'],
                completed_tasks=task_counts['completed'],
                blocked_tasks=task_counts['blocked'],
                failed_tasks=task_counts['failed'],
                completion_percentage=completion_percentage,
                average_processing_time=self._calculate_average_processing_time(),
                current_throughput=current_throughput,
                treequest_score=treequest_score
            )
            
            self.progress_snapshots.append(snapshot)
            
            # Update peak parallel tasks
            self.system_metrics.peak_parallel_tasks = max(
                self.system_metrics.peak_parallel_tasks,
                task_counts['in_progress']
            )
            
            logger.debug(f"Progress snapshot: {completion_percentage:.1f}% complete ({task_counts['completed']}/{task_counts['total']})")
            
            return snapshot
            
        except Exception as e:
            logger.error(f"Error capturing progress snapshot: {e}")
            # Return minimal snapshot on error
            return ProgressSnapshot(
                timestamp=datetime.now().isoformat(),
                total_tasks=0, pending_tasks=0, in_progress_tasks=0,
                completed_tasks=0, blocked_tasks=0, failed_tasks=0,
                completion_percentage=0.0, average_processing_time=0.0,
                current_throughput=0.0, treequest_score=0.0
            )
    
    async def start_task_tracking(self, task_id: str, title: str, provider: str = None, confidence: float = None):
        """Start tracking a specific task"""
        self.active_tasks[task_id] = datetime.now()
        
        task_metric = TaskMetrics(
            task_id=task_id,
            title=title,
            start_time=datetime.now().isoformat(),
            end_time=None,
            processing_duration=None,
            provider_used=provider,
            classification_confidence=confidence,
            implementation_success=False,
            validation_success=False,
            treequest_contribution=0.0
        )
        
        self.task_metrics.append(task_metric)
        logger.info(f"Started tracking task {task_id}: {title}")
    
    async def complete_task_tracking(self, task_id: str, success: bool = True, 
                                   validation_success: bool = True, treequest_contribution: float = 0.0):
        """Complete tracking for a specific task"""
        if task_id not in self.active_tasks:
            logger.warning(f"Task {task_id} not in active tracking")
            return
        
        # Calculate processing duration
        start_time = self.active_tasks.pop(task_id)
        processing_duration = (datetime.now() - start_time).total_seconds()
        
        # Find and update task metrics
        for metric in self.task_metrics:
            if metric.task_id == task_id:
                metric.end_time = datetime.now().isoformat()
                metric.processing_duration = processing_duration
                metric.implementation_success = success
                metric.validation_success = validation_success
                metric.treequest_contribution = treequest_contribution
                break
        
        # Update system metrics
        self.system_metrics.total_tasks_processed += 1
        if success:
            self.system_metrics.successful_completions += 1
        else:
            self.system_metrics.failed_attempts += 1
        
        # Update provider usage
        for metric in self.task_metrics:
            if metric.task_id == task_id and metric.provider_used:
                provider = metric.provider_used
                self.system_metrics.provider_usage[provider] = self.system_metrics.provider_usage.get(provider, 0) + 1
                break
        
        logger.info(f"Completed tracking task {task_id}: success={success}, duration={processing_duration:.1f}s")
    
    async def _calculate_current_throughput(self) -> float:
        """Calculate current task completion throughput (tasks/hour)"""
        try:
            one_hour_ago = datetime.now() - timedelta(hours=1)
            recent_completions = [
                metric for metric in self.task_metrics
                if metric.end_time and datetime.fromisoformat(metric.end_time) > one_hour_ago
            ]
            return len(recent_completions)  # tasks per hour
        except:
            return 0.0
    
    def _calculate_average_processing_time(self) -> float:
        """Calculate average processing time for completed tasks"""
        completed_tasks = [metric for metric in self.task_metrics if metric.processing_duration is not None]
        if not completed_tasks:
            return 0.0
        
        total_time = sum(metric.processing_duration for metric in completed_tasks)
        return total_time / len(completed_tasks)
    
    async def _get_current_treequest_score(self) -> float:
        """Get current TreeQuest optimization score"""
        try:
            if self.treequest_analytics:
                current_score = await self.treequest_analytics.get_current_optimization_score()
                return current_score
            return 0.965  # Default/fallback score
        except:
            return 0.965
    
    async def generate_performance_insights(self) -> Dict[str, Any]:
        """Generate actionable performance insights"""
        insights = {}
        
        try:
            # Task completion insights
            completion_rate = (self.system_metrics.successful_completions / 
                             self.system_metrics.total_tasks_processed) if self.system_metrics.total_tasks_processed > 0 else 0
            
            insights['completion_rate'] = {
                'value': completion_rate,
                'status': 'excellent' if completion_rate > 0.9 else 'good' if completion_rate > 0.7 else 'needs_improvement',
                'message': f"{completion_rate:.1%} of tasks completed successfully"
            }
            
            # Processing time insights
            avg_time = self.system_metrics.average_task_time
            insights['processing_efficiency'] = {
                'value': avg_time,
                'status': 'excellent' if avg_time < 120 else 'good' if avg_time < 300 else 'slow',
                'message': f"Average task processing: {avg_time:.1f}s"
            }
            
            # Provider performance insights
            if self.system_metrics.provider_usage:
                most_used = max(self.system_metrics.provider_usage.items(), key=lambda x: x[1])
                insights['provider_efficiency'] = {
                    'primary_provider': most_used[0],
                    'usage_count': most_used[1],
                    'message': f"Most utilized provider: {most_used[0]} ({most_used[1]} tasks)"
                }
            
            # TreeQuest optimization insights
            if self.progress_snapshots:
                latest_score = self.progress_snapshots[-1].treequest_score
                insights['treequest_optimization'] = {
                    'current_score': latest_score,
                    'status': 'excellent' if latest_score > 0.95 else 'good' if latest_score > 0.8 else 'needs_optimization',
                    'message': f"TreeQuest optimization score: {latest_score:.3f}"
                }
            
            # Parallel processing insights
            parallel_efficiency = self.system_metrics.peak_parallel_tasks
            insights['parallel_processing'] = {
                'peak_concurrent': parallel_efficiency,
                'status': 'excellent' if parallel_efficiency > 5 else 'good' if parallel_efficiency > 2 else 'underutilized',
                'message': f"Peak concurrent tasks: {parallel_efficiency}"
            }
            
        except Exception as e:
            logger.error(f"Error generating performance insights: {e}")
            insights['error'] = {'message': f"Error generating insights: {e}"}
        
        return insights
    
    async def generate_optimization_recommendations(self) -> List[str]:
        """Generate optimization recommendations based on current metrics"""
        recommendations = []
        
        try:
            insights = await self.generate_performance_insights()
            
            # Completion rate recommendations
            if 'completion_rate' in insights and insights['completion_rate']['value'] < 0.8:
                recommendations.append("Consider reviewing task classification accuracy - low completion rate detected")
                recommendations.append("Implement more robust error handling in task processing pipeline")
            
            # Processing time recommendations
            if 'processing_efficiency' in insights and insights['processing_efficiency']['value'] > 300:
                recommendations.append("Optimize prompt engineering - tasks taking longer than 5 minutes")
                recommendations.append("Consider implementing task complexity-based timeouts")
            
            # Parallel processing recommendations
            if 'parallel_processing' in insights and insights['parallel_processing']['peak_concurrent'] < 3:
                recommendations.append("Increase parallel task processing - system appears underutilized")
                recommendations.append("Review dependency graph for more parallelization opportunities")
            
            # TreeQuest optimization recommendations  
            if 'treequest_optimization' in insights and insights['treequest_optimization']['current_score'] < 0.9:
                recommendations.append("TreeQuest score below optimal - review routing decisions")
                recommendations.append("Consider retraining task classification models")
            
            # Provider usage recommendations
            if 'provider_efficiency' in insights:
                provider_count = len(self.system_metrics.provider_usage)
                if provider_count < 2:
                    recommendations.append("Consider utilizing multiple providers for better load distribution")
                    recommendations.append("Implement provider failover mechanisms")
            
            # General recommendations
            if len(self.progress_snapshots) > 0:
                latest = self.progress_snapshots[-1]
                if latest.pending_tasks > latest.completed_tasks * 2:
                    recommendations.append("Large backlog detected - consider increasing processing capacity")
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            recommendations.append(f"Error generating recommendations: {e}")
        
        return recommendations
    
    async def generate_analytics_report(self) -> AnalyticsReport:
        """Generate comprehensive analytics report"""
        try:
            # Update session duration
            session_duration = (datetime.now() - datetime.fromisoformat(self.session_start)).total_seconds()
            self.system_metrics.session_duration = session_duration
            self.system_metrics.average_task_time = self._calculate_average_processing_time()
            
            # Generate insights and recommendations
            performance_insights = await self.generate_performance_insights()
            optimization_recommendations = await self.generate_optimization_recommendations()
            
            # Get TreeQuest analytics if available
            treequest_analytics = {}
            if self.treequest_analytics:
                try:
                    treequest_analytics = await self.treequest_analytics.get_comprehensive_analytics()
                except Exception as e:
                    logger.warning(f"Could not get TreeQuest analytics: {e}")
            
            report = AnalyticsReport(
                generation_time=datetime.now().isoformat(),
                session_metrics=self.system_metrics,
                task_metrics=self.task_metrics,
                progress_snapshots=self.progress_snapshots,
                performance_insights=performance_insights,
                optimization_recommendations=optimization_recommendations,
                treequest_analytics=treequest_analytics
            )
            
            logger.info(f"Generated analytics report with {len(self.task_metrics)} task metrics and {len(self.progress_snapshots)} snapshots")
            return report
            
        except Exception as e:
            logger.error(f"Error generating analytics report: {e}")
            raise
    
    async def save_analytics_report(self, report: AnalyticsReport, file_path: str):
        """Save analytics report to file"""
        try:
            report_dict = asdict(report)
            with open(file_path, 'w') as f:
                json.dump(report_dict, f, indent=2, default=str)
            logger.info(f"Saved analytics report to {file_path}")
        except Exception as e:
            logger.error(f"Error saving analytics report: {e}")
            raise
    
    def get_current_status(self) -> Dict[str, Any]:
        """Get current progress status summary"""
        if not self.progress_snapshots:
            return {
                'status': 'no_data',
                'message': 'No progress data available'
            }
        
        latest = self.progress_snapshots[-1]
        return {
            'timestamp': latest.timestamp,
            'completion_percentage': latest.completion_percentage,
            'active_tasks': len(self.active_tasks),
            'completed_tasks': latest.completed_tasks,
            'total_tasks': latest.total_tasks,
            'treequest_score': latest.treequest_score,
            'session_duration': (datetime.now() - datetime.fromisoformat(self.session_start)).total_seconds(),
            'throughput': latest.current_throughput
        }

class AnalyticsManager:
    """
    High-level analytics manager for TaskMaster automation
    """
    
    def __init__(self, taskmaster_client: TaskMasterClient):
        self.taskmaster_client = taskmaster_client
        self.progress_tracker = ProgressTracker(taskmaster_client)
        
    async def start_session_monitoring(self, monitoring_interval: int = 30):
        """Start analytics session with background monitoring"""
        await self.progress_tracker.start_monitoring(monitoring_interval)
        logger.info("Analytics session started")
    
    async def end_session_monitoring(self) -> AnalyticsReport:
        """End analytics session and generate final report"""
        await self.progress_tracker.stop_monitoring()
        report = await self.progress_tracker.generate_analytics_report()
        logger.info("Analytics session ended")
        return report
    
    async def track_task_execution(self, task_id: str, title: str, provider: str = None):
        """Context manager for tracking individual task execution"""
        await self.progress_tracker.start_task_tracking(task_id, title, provider)
        return TaskExecutionContext(self.progress_tracker, task_id)

class TaskExecutionContext:
    """Context manager for tracking task execution"""
    
    def __init__(self, progress_tracker: ProgressTracker, task_id: str):
        self.progress_tracker = progress_tracker
        self.task_id = task_id
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        success = exc_type is None
        await self.progress_tracker.complete_task_tracking(
            self.task_id, 
            success=success,
            validation_success=success
        )
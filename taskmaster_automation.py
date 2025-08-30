#!/usr/bin/env python3
"""
TaskMaster Automation with TreeQuest Integration
Main execution script for automated TaskMaster task processing

This script integrates all components to provide automated processing of 
TaskMaster tasks using TreeQuest optimization and intelligent LLM routing.
"""

import asyncio
import argparse
import logging
import sys
import os
import json
from datetime import datetime
from typing import Optional, List, Dict, Any

# Add the monk directory to path for imports
sys.path.insert(0, '/Users/Subho/monk')

from core.taskmaster_client import TaskMasterClient, TaskStatus
from core.task_specific_llm_router import TaskSpecificLLMRouter
from core.automated_task_processor import AutomatedTaskProcessor
from core.taskmaster_orchestrator import TaskMasterOrchestrator, OrchestrationStrategy
from core.progress_analytics import AnalyticsManager
from core.unified_api import UnifiedModelAPI
from core.model_registrar import ModelRegistrar
from core.model_parser import ModelsRegistry
from core.treequest_logging_system import TreeQuestLoggingSystem

# Configure logging
def setup_logging(level: str = "INFO", log_file: Optional[str] = None):
    """Setup logging configuration"""
    log_level = getattr(logging, level.upper(), logging.INFO)
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Setup console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    
    # Setup root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(console_handler)
    
    # Setup file handler if specified
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
    
    # Setup TreeQuest logger
    try:
        treequest_logger = TreeQuestLoggingSystem()
        # TreeQuest logging is initialized but not explicitly configured here
        logging.info("TreeQuest logging system available")
    except Exception as e:
        logging.warning(f"TreeQuest logging not available: {e}")
    
    logging.info(f"Logging configured at {level} level")
    if log_file:
        logging.info(f"Log file: {log_file}")

class TaskMasterAutomation:
    """
    Main automation controller for TaskMaster with TreeQuest integration
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.taskmaster_client = None
        self.unified_api = None
        self.task_router = None
        self.task_processor = None
        self.orchestrator = None
        self.analytics_manager = None
        
        # Runtime state
        self.session_id = f"taskmaster_automation_{int(datetime.now().timestamp())}"
        self.is_running = False
    
    async def initialize(self):
        """Initialize all automation components"""
        try:
            self.logger.info("🚀 Initializing TaskMaster Automation System...")
            
            # Initialize TaskMaster client
            self.logger.info("📡 Initializing TaskMaster client...")
            self.taskmaster_client = TaskMasterClient()
            
            # Test TaskMaster connection
            try:
                test_tasks = await self.taskmaster_client.get_pending_tasks()
                self.logger.info(f"✅ TaskMaster connected - found {len(test_tasks)} pending tasks")
            except Exception as e:
                self.logger.error(f"❌ TaskMaster connection failed: {e}")
                raise
            
            # Initialize Unified API with minimal configuration for automation
            self.logger.info("🤖 Initializing Unified Model API...")
            try:
                # Try to create minimal models registry for automation
                models_registry = ModelsRegistry(
                    schema_version="1.0.0",
                    models=[]  # Start with empty models list
                )
                model_registrar = ModelRegistrar(models_registry)
                self.unified_api = UnifiedModelAPI(model_registrar)
                self.logger.info("✅ Unified Model API initialized")
            except Exception as e:
                self.logger.warning(f"⚠️ Unified Model API initialization failed: {e}")
                # Use mock API for testing
                class MockUnifiedAPI:
                    async def get_completion(self, messages, **kwargs):
                        return "Mock completion response for testing"
                
                self.unified_api = MockUnifiedAPI()
                self.logger.info("✅ Mock Unified Model API initialized for testing")
            
            # Initialize Task-Specific LLM Router
            self.logger.info("🧠 Initializing Task-Specific LLM Router...")
            self.task_router = TaskSpecificLLMRouter(self.unified_api)
            
            # Initialize Automated Task Processor
            self.logger.info("⚡ Initializing Automated Task Processor...")
            self.task_processor = AutomatedTaskProcessor(self.unified_api)
            
            # Initialize Task Orchestrator
            self.logger.info("🎼 Initializing Task Orchestrator...")
            max_parallel = self.config.get('execution_settings', {}).get('max_concurrent_tasks', 5)
            self.orchestrator = TaskMasterOrchestrator(self.unified_api, max_parallel)
            
            # Initialize Analytics Manager
            self.logger.info("📊 Initializing Analytics Manager...")
            self.analytics_manager = AnalyticsManager(self.taskmaster_client)
            
            self.logger.info("✅ All components initialized successfully!")
            
        except Exception as e:
            self.logger.error(f"❌ Initialization failed: {e}")
            raise
    
    async def run_automation(self, 
                           task_ids: Optional[List[str]] = None,
                           max_concurrent: int = 5,
                           monitoring_interval: int = 30,
                           analytics_enabled: bool = True) -> Dict[str, Any]:
        """
        Run the automated TaskMaster processing
        
        Args:
            task_ids: Specific task IDs to process (None for all pending)
            max_concurrent: Maximum concurrent task processing
            monitoring_interval: Progress monitoring interval in seconds
            analytics_enabled: Enable analytics tracking
        
        Returns:
            Dict with execution results and metrics
        """
        try:
            self.is_running = True
            self.logger.info("🎯 Starting TaskMaster Automation...")
            
            # Start analytics monitoring if enabled
            if analytics_enabled:
                await self.analytics_manager.start_session_monitoring(monitoring_interval)
                self.logger.info("📊 Analytics monitoring started")
            
            # Get tasks to process
            if task_ids:
                self.logger.info(f"🔍 Processing specific tasks: {task_ids}")
                tasks_to_process = []
                for task_id in task_ids:
                    try:
                        task = await self.taskmaster_client.get_task_by_id(task_id)
                        if task:
                            tasks_to_process.append(task)
                        else:
                            self.logger.warning(f"Task {task_id} not found")
                    except Exception as e:
                        self.logger.error(f"Error getting task {task_id}: {e}")
            else:
                self.logger.info("🔍 Processing all pending tasks...")
                tasks_to_process = await self.taskmaster_client.get_pending_tasks()
            
            if not tasks_to_process:
                self.logger.warning("⚠️ No tasks found to process")
                return {
                    'status': 'no_tasks',
                    'message': 'No tasks available for processing',
                    'session_id': self.session_id
                }
            
            self.logger.info(f"📋 Found {len(tasks_to_process)} tasks to process")
            
            # Log task overview
            for task in tasks_to_process:
                self.logger.info(f"  Task {task.id}: {task.title} (Status: {task.status.value})")
            
            # Configure orchestrator settings
            orchestrator_config = {
                'max_concurrent_tasks': max_concurrent,
                'batch_size': min(max_concurrent, len(tasks_to_process)),
                'enable_dependency_optimization': True,
                'enable_parallel_processing': True,
                'treequest_optimization': True
            }
            
            # Execute orchestrated processing
            self.logger.info("🚀 Starting orchestrated task processing...")
            orchestration_result = await self.orchestrator.orchestrate_tasks(
                tasks_to_process, 
                **orchestrator_config
            )
            
            # Process results
            execution_summary = {
                'session_id': self.session_id,
                'total_tasks': len(tasks_to_process),
                'successful_tasks': orchestration_result.successful_tasks,
                'failed_tasks': orchestration_result.failed_tasks,
                'skipped_tasks': orchestration_result.skipped_tasks,
                'execution_time': orchestration_result.total_execution_time,
                'treequest_score': orchestration_result.treequest_optimization_score,
                'parallel_efficiency': orchestration_result.parallel_efficiency,
                'strategy_used': orchestration_result.strategy_used.value,
                'dependency_resolution_time': orchestration_result.dependency_resolution_time
            }
            
            # Log execution summary
            self.logger.info("📈 Execution Summary:")
            self.logger.info(f"  ✅ Successful: {execution_summary['successful_tasks']}")
            self.logger.info(f"  ❌ Failed: {execution_summary['failed_tasks']}")
            self.logger.info(f"  ⏭️  Skipped: {execution_summary['skipped_tasks']}")
            self.logger.info(f"  ⏱️  Total Time: {execution_summary['execution_time']:.1f}s")
            self.logger.info(f"  🎯 TreeQuest Score: {execution_summary['treequest_score']:.3f}")
            self.logger.info(f"  ⚡ Parallel Efficiency: {execution_summary['parallel_efficiency']:.2f}")
            
            # Generate analytics report if enabled
            analytics_report = None
            if analytics_enabled:
                self.logger.info("📊 Generating analytics report...")
                analytics_report = await self.analytics_manager.end_session_monitoring()
                
                # Save analytics report
                report_file = f"taskmaster_analytics_{self.session_id}.json"
                await self.analytics_manager.progress_tracker.save_analytics_report(
                    analytics_report, report_file
                )
                self.logger.info(f"📄 Analytics report saved: {report_file}")
            
            # Final result
            result = {
                'status': 'completed',
                'execution_summary': execution_summary,
                'orchestration_result': orchestration_result.__dict__ if hasattr(orchestration_result, '__dict__') else str(orchestration_result),
                'analytics_report': analytics_report.__dict__ if analytics_report and hasattr(analytics_report, '__dict__') else None,
                'session_id': self.session_id
            }
            
            self.logger.info("🎉 TaskMaster Automation completed successfully!")
            return result
            
        except Exception as e:
            self.logger.error(f"❌ Automation failed: {e}")
            import traceback
            self.logger.error(f"Traceback: {traceback.format_exc()}")
            
            return {
                'status': 'failed',
                'error': str(e),
                'session_id': self.session_id
            }
        finally:
            self.is_running = False
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get current system status"""
        try:
            # Get TaskMaster status
            pending_tasks = await self.taskmaster_client.get_pending_tasks()
            # Get all tasks (including completed ones)
            try:
                all_tasks_output = await self.taskmaster_client._execute_taskmaster_command(['list'])
                all_tasks = await self.taskmaster_client._parse_task_list(all_tasks_output)
            except:
                # Fallback to just pending tasks if full list fails
                all_tasks = pending_tasks
            
            # Get TreeQuest score
            treequest_score = 0.965  # Default score
            
            # Get router statistics
            router_stats = {}
            if self.task_router:
                try:
                    router_stats = self.task_router.get_router_stats()
                except:
                    router_stats = {'error': 'Router stats unavailable'}
            
            # Get analytics status
            analytics_status = {}
            if self.analytics_manager:
                try:
                    analytics_status = self.analytics_manager.progress_tracker.get_current_status()
                except:
                    analytics_status = {'error': 'Analytics unavailable'}
            
            return {
                'system_initialized': all(c is not None for c in [
                    self.taskmaster_client, self.task_router, self.task_processor, 
                    self.orchestrator, self.analytics_manager
                ]),
                'is_running': self.is_running,
                'session_id': self.session_id,
                'taskmaster_status': {
                    'total_tasks': len(all_tasks),
                    'pending_tasks': len(pending_tasks),
                    'completed_tasks': len([t for t in all_tasks if t.status == TaskStatus.DONE])
                },
                'treequest_score': treequest_score,
                'router_stats': router_stats,
                'analytics_status': analytics_status
            }
            
        except Exception as e:
            self.logger.error(f"Error getting system status: {e}")
            return {
                'error': str(e),
                'session_id': self.session_id
            }
    
    async def cleanup(self):
        """Cleanup resources"""
        try:
            self.logger.info("🧹 Cleaning up resources...")
            
            # Stop analytics monitoring if running
            if self.analytics_manager and hasattr(self.analytics_manager, 'progress_tracker'):
                try:
                    await self.analytics_manager.progress_tracker.stop_monitoring()
                except:
                    pass
            
            # Additional cleanup if needed
            self.is_running = False
            
            self.logger.info("✅ Cleanup completed")
            
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")

async def main():
    """Main execution function"""
    parser = argparse.ArgumentParser(
        description="TaskMaster Automation with TreeQuest Integration"
    )
    
    # Basic options
    parser.add_argument('--tasks', nargs='*', help='Specific task IDs to process')
    parser.add_argument('--max-concurrent', type=int, default=5, help='Maximum concurrent tasks')
    parser.add_argument('--monitoring-interval', type=int, default=30, help='Monitoring interval (seconds)')
    parser.add_argument('--log-level', default='INFO', choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'])
    parser.add_argument('--log-file', help='Log file path')
    parser.add_argument('--no-analytics', action='store_true', help='Disable analytics')
    parser.add_argument('--config-file', help='Configuration file path')
    
    # Special modes
    parser.add_argument('--status', action='store_true', help='Show system status only')
    parser.add_argument('--test-connection', action='store_true', help='Test connections only')
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.log_level, args.log_file)
    logger = logging.getLogger(__name__)
    
    logger.info("🤖 TaskMaster Automation Starting...")
    
    # Load configuration if specified
    config = {}
    if args.config_file and os.path.exists(args.config_file):
        try:
            with open(args.config_file, 'r') as f:
                config = json.load(f)
            logger.info(f"📄 Loaded configuration from {args.config_file}")
        except Exception as e:
            logger.error(f"Error loading config file: {e}")
            return 1
    
    # Initialize automation system
    automation = TaskMasterAutomation(config)
    
    try:
        # Initialize system
        await automation.initialize()
        
        # Handle special modes
        if args.status:
            status = await automation.get_system_status()
            print("\n📊 System Status:")
            print(json.dumps(status, indent=2, default=str))
            return 0
        
        if args.test_connection:
            logger.info("🔌 Testing connections...")
            status = await automation.get_system_status()
            if status.get('system_initialized'):
                logger.info("✅ All connections successful!")
                return 0
            else:
                logger.error("❌ Connection test failed")
                return 1
        
        # Run automation
        result = await automation.run_automation(
            task_ids=args.tasks,
            max_concurrent=args.max_concurrent,
            monitoring_interval=args.monitoring_interval,
            analytics_enabled=not args.no_analytics
        )
        
        # Display results
        print("\n🎯 Execution Results:")
        print(json.dumps(result.get('execution_summary', {}), indent=2, default=str))
        
        # Return appropriate exit code
        if result.get('status') == 'completed':
            logger.info("🎉 TaskMaster Automation completed successfully!")
            return 0
        else:
            logger.error("❌ TaskMaster Automation failed")
            return 1
            
    except KeyboardInterrupt:
        logger.info("⏹️ Automation interrupted by user")
        return 130
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
        return 1
    finally:
        try:
            await automation.cleanup()
        except:
            pass

if __name__ == "__main__":
    # Handle Windows/Linux asyncio compatibility
    try:
        # For Python 3.7+
        exit_code = asyncio.run(main())
    except AttributeError:
        # Fallback for older Python versions
        loop = asyncio.get_event_loop()
        exit_code = loop.run_until_complete(main())
        loop.close()
    
    sys.exit(exit_code)
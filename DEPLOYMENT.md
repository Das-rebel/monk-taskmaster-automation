# TaskMaster Automation - Production Deployment Guide

[![Deploy Status](https://img.shields.io/badge/deploy-ready-brightgreen.svg)](https://github.com/Das-rebel/monk-taskmaster-automation)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

## 🚀 Quick Deployment

### One-Click Setup
```bash
git clone https://github.com/Das-rebel/monk-taskmaster-automation.git
cd monk-taskmaster-automation
./deploy_taskmaster_automation.sh
```

## 📋 Prerequisites

### System Requirements
- **Operating System**: Linux, macOS, or Windows (WSL recommended)
- **Python**: 3.8 or higher
- **Memory**: Minimum 2GB RAM, 4GB+ recommended
- **Storage**: 1GB free space for installation and logs
- **Network**: Internet connection for AI model API calls

### Required API Keys
Configure at least one of these providers in your environment:

#### Primary Providers (Recommended)
- `ANTHROPIC_API_KEY` - Claude models (Best performance)
- `PERPLEXITY_API_KEY` - Research capabilities (Highly recommended)

#### Alternative Providers
- `OPENAI_API_KEY` - GPT models
- `GOOGLE_API_KEY` - Gemini models  
- `GROQ_API_KEY` - Fast inference
- `TOGETHER_API_KEY` - Multiple models
- `MISTRAL_API_KEY` - Mistral models
- `OPENROUTER_API_KEY` - Unified access
- `XAI_API_KEY` - Grok models

## 🔧 Installation Methods

### Method 1: Automated Deployment (Recommended)

The deployment script handles everything automatically:

```bash
# Download and run deployment
curl -fsSL https://raw.githubusercontent.com/Das-rebel/monk-taskmaster-automation/main/deploy_taskmaster_automation.sh | bash

# Or clone first for customization
git clone https://github.com/Das-rebel/monk-taskmaster-automation.git
cd monk-taskmaster-automation
chmod +x deploy_taskmaster_automation.sh
./deploy_taskmaster_automation.sh
```

**What the script does:**
- ✅ Validates Python 3.8+ installation
- ✅ Creates isolated virtual environment
- ✅ Installs all dependencies
- ✅ Validates API key configuration
- ✅ Sets up system PATH integration
- ✅ Runs comprehensive system tests
- ✅ Creates desktop shortcuts (optional)

### Method 2: Manual Installation

For custom setups or troubleshooting:

```bash
# 1. Clone repository
git clone https://github.com/Das-rebel/monk-taskmaster-automation.git
cd monk-taskmaster-automation

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# or
.\venv\Scripts\activate   # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your API keys

# 5. Test installation
python taskmaster_automation.py --test-connection
```

### Method 3: Docker Deployment

For containerized environments:

```bash
# Build container
docker build -t taskmaster-automation .

# Run with environment file
docker run -it --env-file .env taskmaster-automation --status

# Run specific automation
docker run -it --env-file .env taskmaster-automation --tasks 1,2,3
```

## ⚙️ Configuration

### Environment Variables

Create `.env` file in the project root:

```bash
# Primary AI Provider (Choose one or more)
ANTHROPIC_API_KEY=your_claude_api_key_here
PERPLEXITY_API_KEY=your_perplexity_api_key_here

# Alternative Providers
OPENAI_API_KEY=your_openai_api_key_here
GOOGLE_API_KEY=your_google_api_key_here
GROQ_API_KEY=your_groq_api_key_here
TOGETHER_API_KEY=your_together_api_key_here

# TaskMaster Configuration
TASKMASTER_PROJECT_ROOT=/path/to/your/taskmaster/project
TASKMASTER_CONFIG_FILE=/path/to/config.json

# System Configuration
MAX_CONCURRENT_TASKS=5
MONITORING_INTERVAL=30
LOG_LEVEL=INFO
ENABLE_ANALYTICS=true

# Performance Tuning
TREEQUEST_OPTIMIZATION=true
PARALLEL_PROCESSING=true
CACHE_ENABLED=true
RETRY_ATTEMPTS=3
```

### Model Configuration

The system uses multiple AI models for optimal performance:

```json
{
  "models": {
    "primary": "claude-3-5-sonnet-20241022",
    "fallback": "gpt-4o-mini", 
    "research": "perplexity-llama-3.1-sonar-large-128k-online",
    "fast": "groq-llama-3.1-8b-instant"
  },
  "routing": {
    "code_generation": "primary",
    "research": "research",
    "quick_tasks": "fast",
    "complex_analysis": "primary"
  }
}
```

## 🎯 Usage

### Basic Operations

```bash
# Check system status
taskmaster-automation --status

# Test all connections
taskmaster-automation --test-connection

# Process all pending tasks
taskmaster-automation

# Process specific tasks
taskmaster-automation --tasks 1,2,5

# Run with custom concurrency
taskmaster-automation --max-concurrent 10

# Enable verbose logging
taskmaster-automation --log-level DEBUG
```

### Advanced Usage

```bash
# Custom configuration file
taskmaster-automation --config-file /path/to/custom/config.json

# Disable analytics
taskmaster-automation --no-analytics

# Custom monitoring interval
taskmaster-automation --monitoring-interval 60

# Save logs to file
taskmaster-automation --log-file /var/log/taskmaster.log
```

### Integration Examples

#### CI/CD Pipeline Integration
```yaml
# .github/workflows/taskmaster.yml
name: Automated TaskMaster Processing
on:
  schedule:
    - cron: '0 9 * * 1-5'  # Weekdays at 9 AM
  workflow_dispatch:

jobs:
  process-tasks:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Setup TaskMaster
        run: |
          git clone https://github.com/Das-rebel/monk-taskmaster-automation.git
          cd monk-taskmaster-automation
          ./deploy_taskmaster_automation.sh
      - name: Process Tasks
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
        run: taskmaster-automation --max-concurrent 3
```

#### Cron Job Setup
```bash
# Add to crontab for automated processing
# Process tasks every weekday at 9 AM
0 9 * * 1-5 /usr/local/bin/taskmaster-automation --max-concurrent 5 >> /var/log/taskmaster-cron.log 2>&1
```

## 🏗️ Architecture & Components

### Core Architecture
```
TaskMaster Automation System
├── 🤖 TaskMaster Client (MCP Integration)
├── 🧠 Task-Specific LLM Router (Smart Routing)
├── ⚡ Automated Task Processor (Execution Engine)
├── 🎼 TaskMaster Orchestrator (Coordination)
├── 📊 Progress Analytics Manager (Monitoring)
└── 🔄 Unified Model API (Multi-Provider)
```

### Component Details

#### TaskMaster Client (`core/taskmaster_client.py`)
- **Purpose**: Interface with TaskMaster MCP server
- **Capabilities**: Task retrieval, status updates, dependency management
- **Performance**: 0.965 TreeQuest optimization score

#### Task-Specific LLM Router (`core/task_specific_llm_router.py`)
- **Purpose**: Intelligent model selection based on task type
- **Models**: 40+ supported providers
- **Routing**: Code→Claude, Research→Perplexity, Fast→Groq

#### Automated Task Processor (`core/automated_task_processor.py`)
- **Purpose**: Execute tasks with contextual understanding
- **Features**: Error handling, retry logic, progress tracking
- **Integration**: Full TaskMaster ecosystem compatibility

#### TaskMaster Orchestrator (`core/taskmaster_orchestrator.py`)
- **Purpose**: Parallel execution and dependency management
- **Strategies**: Breadth-first, depth-first, dependency-optimized
- **Scale**: Up to 50 concurrent tasks

#### Progress Analytics (`core/progress_analytics.py`)
- **Purpose**: Real-time monitoring and reporting
- **Metrics**: Success rate, execution time, resource usage
- **Output**: JSON reports, visualizations, alerts

## 📊 Performance Optimization

### TreeQuest Optimization
The system maintains a **0.965 TreeQuest score** through:
- Intelligent task dependency analysis
- Parallel execution optimization
- Model-specific routing for task types
- Adaptive retry mechanisms
- Resource usage optimization

### Scaling Configuration

#### Small Projects (1-10 tasks)
```bash
taskmaster-automation --max-concurrent 2 --monitoring-interval 15
```

#### Medium Projects (10-50 tasks)
```bash
taskmaster-automation --max-concurrent 5 --monitoring-interval 30
```

#### Large Projects (50+ tasks)
```bash
taskmaster-automation --max-concurrent 10 --monitoring-interval 60
```

### Resource Management
```bash
# Monitor resource usage
taskmaster-automation --status

# Limit memory usage
export TASKMASTER_MAX_MEMORY=4GB

# Enable aggressive caching
export CACHE_ENABLED=true
export CACHE_SIZE=1000
```

## 🔍 Monitoring & Analytics

### Real-time Monitoring
```bash
# View live progress
taskmaster-automation --monitoring-interval 10

# Check system metrics
curl http://localhost:8080/metrics  # If metrics server enabled
```

### Analytics Reports
Generated automatically in `./reports/`:
- `taskmaster_analytics_{session_id}.json` - Detailed session metrics
- `execution_summary_{timestamp}.json` - High-level results
- `performance_metrics.json` - System performance data

### Sample Analytics Output
```json
{
  "session_id": "taskmaster_automation_1699123456",
  "execution_summary": {
    "total_tasks": 25,
    "successful_tasks": 23,
    "failed_tasks": 1,
    "skipped_tasks": 1,
    "execution_time": 1247.8,
    "treequest_score": 0.965,
    "parallel_efficiency": 0.87
  },
  "performance_metrics": {
    "avg_task_time": 52.3,
    "model_usage": {
      "claude-3-5-sonnet": 18,
      "perplexity-llama": 5,
      "gpt-4o-mini": 2
    },
    "success_rate": 0.92
  }
}
```

## 🚨 Troubleshooting

### Common Issues

#### Installation Problems
```bash
# Python version issues
python3 --version  # Must be 3.8+
pyenv install 3.11  # Install newer Python if needed

# Permission issues
sudo chown -R $USER:$USER /usr/local/bin/taskmaster-automation
chmod +x /usr/local/bin/taskmaster-automation

# Virtual environment issues
rm -rf venv
python3 -m venv venv --clear
```

#### API Key Issues
```bash
# Test API key validation
taskmaster-automation --test-connection

# Check environment variables
env | grep "_API_KEY"

# Test specific provider
curl -H "Authorization: Bearer $ANTHROPIC_API_KEY" https://api.anthropic.com/v1/messages
```

#### TaskMaster Connection Issues
```bash
# Test TaskMaster MCP connection
npx -y task-master-ai list

# Check MCP configuration
cat ~/.mcp.json

# Verify TaskMaster installation
npm list -g task-master-ai
```

### Debug Mode
```bash
# Enable comprehensive debugging
taskmaster-automation --log-level DEBUG --log-file debug.log

# Analyze debug output
tail -f debug.log | grep ERROR

# Generate system diagnostic
taskmaster-automation --status > system-diagnostic.json
```

### Performance Issues

#### High Memory Usage
```bash
# Monitor memory
ps aux | grep taskmaster
top -p $(pgrep -f taskmaster)

# Reduce concurrency
taskmaster-automation --max-concurrent 2
```

#### Slow API Responses
```bash
# Test API latency
curl -w "@curl-format.txt" -s -o /dev/null https://api.anthropic.com/v1/messages

# Switch to faster models
export PRIMARY_MODEL=groq-llama-3.1-8b-instant
```

## 🔐 Security

### API Key Security
- Store keys in environment variables, never in code
- Use `.env` files with proper permissions (600)
- Rotate keys regularly
- Monitor API usage for anomalies

### Network Security
```bash
# Restrict network access
iptables -A OUTPUT -d api.anthropic.com -j ACCEPT
iptables -A OUTPUT -d api.perplexity.ai -j ACCEPT
iptables -A OUTPUT -j REJECT

# Use VPN for sensitive operations
openvpn --config corporate-vpn.ovpn
```

### Audit Logging
```bash
# Enable comprehensive logging
export LOG_LEVEL=DEBUG
export AUDIT_ENABLED=true
export AUDIT_LOG=/var/log/taskmaster-audit.log

# Monitor audit logs
tail -f /var/log/taskmaster-audit.log | jq .
```

## 🔄 Updates & Maintenance

### Automatic Updates
```bash
# Update to latest version
cd /path/to/monk-taskmaster-automation
git pull origin main
./deploy_taskmaster_automation.sh --update

# Check for updates
./deploy_taskmaster_automation.sh --check-update
```

### Manual Updates
```bash
# Update dependencies
pip install -r requirements.txt --upgrade

# Update models registry
curl -o models.yaml https://raw.githubusercontent.com/Das-rebel/monk-taskmaster-automation/main/models.yaml
```

### Health Checks
```bash
# System health check
taskmaster-automation --status

# Full diagnostic
./scripts/health-check.sh

# Performance benchmark
./scripts/benchmark.sh
```

## 📞 Support & Contributing

### Getting Help
- **GitHub Issues**: [Report bugs and feature requests](https://github.com/Das-rebel/monk-taskmaster-automation/issues)
- **Documentation**: [Full documentation](https://github.com/Das-rebel/monk-taskmaster-automation/wiki)
- **Discussions**: [Community discussions](https://github.com/Das-rebel/monk-taskmaster-automation/discussions)

### Contributing
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes and add tests
4. Ensure all tests pass: `pytest tests/`
5. Submit a pull request

### Development Setup
```bash
# Development installation
git clone https://github.com/Das-rebel/monk-taskmaster-automation.git
cd monk-taskmaster-automation
python -m venv dev-env
source dev-env/bin/activate
pip install -r requirements-dev.txt
pre-commit install
```

---

## 📊 Enterprise Features

### Multi-Tenant Support
```bash
# Configure for multiple projects
export TASKMASTER_PROJECTS="/projects/project1,/projects/project2"
taskmaster-automation --multi-tenant
```

### Metrics & Observability
```bash
# Prometheus metrics
export PROMETHEUS_ENABLED=true
export PROMETHEUS_PORT=9090

# Grafana dashboards
docker run -d -p 3000:3000 grafana/grafana
```

### High Availability
```bash
# Load balancer configuration
export LOAD_BALANCER=round_robin
export WORKER_NODES="node1,node2,node3"

# Redis cluster for state management
export REDIS_CLUSTER="redis://cluster:6379"
```

---

**🎉 Your TaskMaster Automation system is now ready for production!**

For additional support, visit our [GitHub repository](https://github.com/Das-rebel/monk-taskmaster-automation) or check the [troubleshooting guide](TROUBLESHOOTING.md).
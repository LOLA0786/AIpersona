# 🚀 Persona Market - Production Repository

**The World's First Governed AI Persona Prediction Market**

[![License](https://img.shields.io/badge/License-Apache_2.0-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![Status](https://img.shields.io/badge/Status-Production-success.svg)]()
[![Tests](https://img.shields.io/badge/Tests-Passing-brightgreen.svg)]()

## 📋 Table of Contents

- [Overview](#overview)
- [Quick Start](#quick-start)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Development](#development)
- [Debugging Guide](#debugging-guide)
- [Deployment](#deployment)
- [Monitoring](#monitoring)
- [Contributing](#contributing)
- [License](#license)

---

## 🎯 Overview

Enterprise-grade AI persona prediction market combining:
- **PrivateVault**: Enterprise security & encryption
- **UAAL**: Universal Agent Authorization Layer
- **Intent Engine**: Smart LLM routing & cost optimization
- **India-Specific**: Authentic tier 1/2/3 personas

**Business Value:**
- Replace 6-week research in 48 hours
- 500-1000 authentic personas per test
- ₹5L-1Cr per project pricing
- 75-85% profit margins

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- pip or poetry
- Git

### Installation

```bash
# Clone repository
git clone https://github.com/YOUR_ORG/persona-market.git
cd persona-market

# Install dependencies
make install
# OR
pip install -r requirements/production.txt

# Run health check
make health-check

# Run tests
make test
```

### First Market Test

```bash
# Generate personas
python -m persona_market.cli generate-personas \
  --count 100 \
  --vault-id demo

# Run market
python -m persona_market.cli run-market \
  --product "UPI credit line: 0% for 30 days" \
  --vault-id demo \
  --rounds 3

# View results
python -m persona_market.cli show-results --latest
```

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│              PERSONA MARKET SYSTEM                  │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Client Request                                     │
│       ↓                                             │
│  ┌─────────────────────────────────────┐          │
│  │  API Layer (FastAPI)                │          │
│  │  • Rate limiting                     │          │
│  │  • Authentication                    │          │
│  │  • Request validation                │          │
│  └──────────────┬──────────────────────┘          │
│                 ↓                                   │
│  ┌─────────────────────────────────────┐          │
│  │  Core Engine                        │          │
│  │  • PersonaGenerator                 │          │
│  │  • MarketRunner                     │          │
│  │  • ResultAggregator                 │          │
│  └──────────────┬──────────────────────┘          │
│                 ↓                                   │
│  ┌─────────────────────────────────────┐          │
│  │  Security Layer (PrivateVault)      │          │
│  │  • Encryption                       │          │
│  │  • Vault isolation                  │          │
│  │  • WORM audit                       │          │
│  └──────────────┬──────────────────────┘          │
│                 ↓                                   │
│  ┌─────────────────────────────────────┐          │
│  │  Governance Layer (UAAL)            │          │
│  │  • Policy enforcement               │          │
│  │  • Anomaly detection                │          │
│  │  • Approval workflows               │          │
│  └──────────────┬──────────────────────┘          │
│                 ↓                                   │
│  ┌─────────────────────────────────────┐          │
│  │  Optimization Layer (Intent)        │          │
│  │  • Smart routing                    │          │
│  │  • Cost tracking                    │          │
│  │  • Response caching                 │          │
│  └──────────────┬──────────────────────┘          │
│                 ↓                                   │
│  ┌─────────────────────────────────────┐          │
│  │  Storage Layer                      │          │
│  │  • PostgreSQL (personas)            │          │
│  │  • Redis (cache)                    │          │
│  │  • S3 (audit logs)                  │          │
│  └─────────────────────────────────────┘          │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
persona-market/
├── .github/                    # GitHub configuration
│   ├── workflows/              # CI/CD pipelines
│   │   ├── test.yml           # Run tests on PR
│   │   ├── lint.yml           # Code quality checks
│   │   ├── deploy-staging.yml # Deploy to staging
│   │   └── deploy-prod.yml    # Deploy to production
│   ├── ISSUE_TEMPLATE/        # Issue templates
│   └── PULL_REQUEST_TEMPLATE.md
│
├── docs/                       # Documentation
│   ├── architecture/          # Architecture docs
│   │   ├── overview.md
│   │   ├── security.md
│   │   └── governance.md
│   ├── api/                   # API documentation
│   │   └── openapi.yaml
│   ├── deployment/            # Deployment guides
│   │   ├── docker.md
│   │   ├── kubernetes.md
│   │   └── cloud-run.md
│   ├── debugging/             # Debugging guides
│   │   ├── common-issues.md
│   │   ├── logging.md
│   │   └── troubleshooting.md
│   └── examples/              # Usage examples
│       ├── basic.md
│       ├── enterprise.md
│       └── api.md
│
├── persona_market/            # Main package
│   ├── __init__.py           # Package init
│   ├── __version__.py        # Version info
│   │
│   ├── core/                 # Core business logic
│   │   ├── __init__.py
│   │   ├── persona_generator.py
│   │   ├── market_runner.py
│   │   ├── aggregator.py
│   │   └── models.py         # Pydantic models
│   │
│   ├── security/             # PrivateVault layer
│   │   ├── __init__.py
│   │   ├── vault.py
│   │   ├── encryption.py
│   │   ├── audit.py
│   │   └── compliance.py
│   │
│   ├── governance/           # UAAL layer
│   │   ├── __init__.py
│   │   ├── authorizer.py
│   │   ├── policies.py
│   │   ├── anomaly.py
│   │   └── approval.py
│   │
│   ├── optimization/         # Intent Engine
│   │   ├── __init__.py
│   │   ├── router.py
│   │   ├── cost.py
│   │   ├── cache.py
│   │   └── models_config.py
│   │
│   ├── data/                 # Data access layer
│   │   ├── __init__.py
│   │   ├── repositories/     # Data repositories
│   │   │   ├── persona.py
│   │   │   ├── market.py
│   │   │   └── audit.py
│   │   ├── schemas/          # Database schemas
│   │   │   ├── persona.sql
│   │   │   └── market.sql
│   │   └── migrations/       # DB migrations
│   │       └── versions/
│   │
│   ├── api/                  # FastAPI endpoints
│   │   ├── __init__.py
│   │   ├── app.py           # FastAPI app
│   │   ├── routes/          # API routes
│   │   │   ├── personas.py
│   │   │   ├── markets.py
│   │   │   └── health.py
│   │   ├── middleware/      # Custom middleware
│   │   │   ├── auth.py
│   │   │   ├── logging.py
│   │   │   └── rate_limit.py
│   │   └── dependencies.py  # Shared dependencies
│   │
│   ├── cli/                  # Command-line interface
│   │   ├── __init__.py
│   │   ├── main.py          # CLI entry point
│   │   ├── commands/        # CLI commands
│   │   │   ├── generate.py
│   │   │   ├── market.py
│   │   │   └── admin.py
│   │   └── utils.py
│   │
│   ├── utils/                # Shared utilities
│   │   ├── __init__.py
│   │   ├── logging.py       # Structured logging
│   │   ├── config.py        # Configuration
│   │   ├── errors.py        # Custom exceptions
│   │   ├── metrics.py       # Metrics collection
│   │   └── helpers.py
│   │
│   └── monitoring/           # Observability
│       ├── __init__.py
│       ├── prometheus.py    # Prometheus metrics
│       ├── sentry.py        # Error tracking
│       └── datadog.py       # APM integration
│
├── tests/                    # Test suite
│   ├── __init__.py
│   ├── conftest.py          # Pytest fixtures
│   │
│   ├── unit/                # Unit tests
│   │   ├── test_persona_generator.py
│   │   ├── test_market_runner.py
│   │   ├── test_vault.py
│   │   ├── test_uaal.py
│   │   └── test_intent_engine.py
│   │
│   ├── integration/         # Integration tests
│   │   ├── test_full_market.py
│   │   ├── test_api.py
│   │   └── test_database.py
│   │
│   ├── e2e/                 # End-to-end tests
│   │   ├── test_user_journey.py
│   │   └── test_enterprise_flow.py
│   │
│   └── performance/         # Performance tests
│       ├── test_load.py
│       └── test_stress.py
│
├── scripts/                  # Utility scripts
│   ├── setup_dev.sh         # Dev environment setup
│   ├── run_tests.sh         # Test runner
│   ├── deploy.sh            # Deployment script
│   ├── backup.sh            # Backup script
│   └── generate_docs.sh     # Documentation generator
│
├── deployments/             # Deployment configs
│   ├── docker/
│   │   ├── Dockerfile
│   │   ├── Dockerfile.dev
│   │   └── docker-compose.yml
│   ├── kubernetes/
│   │   ├── deployment.yaml
│   │   ├── service.yaml
│   │   ├── ingress.yaml
│   │   └── configmap.yaml
│   └── terraform/           # Infrastructure as code
│       ├── main.tf
│       ├── variables.tf
│       └── outputs.tf
│
├── config/                  # Configuration files
│   ├── default.yaml        # Default config
│   ├── development.yaml    # Dev config
│   ├── staging.yaml        # Staging config
│   └── production.yaml     # Prod config
│
├── requirements/            # Python dependencies
│   ├── base.txt           # Base requirements
│   ├── development.txt    # Dev dependencies
│   ├── testing.txt        # Test dependencies
│   └── production.txt     # Prod requirements
│
├── .gitignore              # Git ignore rules
├── .dockerignore           # Docker ignore rules
├── .editorconfig           # Editor configuration
├── .pre-commit-config.yaml # Pre-commit hooks
├── pyproject.toml          # Python project config
├── setup.py                # Package setup
├── Makefile                # Build automation
├── README.md               # This file
├── CONTRIBUTING.md         # Contribution guidelines
├── CHANGELOG.md            # Version history
├── LICENSE                 # Apache 2.0 license
└── VERSION                 # Current version
```

---

## 🐛 Debugging Guide

### Quick Diagnosis (< 30 seconds)

```bash
# 1. Check system health
make health-check

# 2. View recent logs
make logs-tail

# 3. Check recent errors
make errors-today

# 4. Run diagnostics
make diagnose
```

### Component-Specific Debugging

#### Persona Generation Issues
```bash
# Check persona generation logs
make logs-component COMPONENT=persona_generator

# Validate persona schema
python -m persona_market.cli validate-personas --vault-id YOUR_VAULT

# Debug specific persona
python -m persona_market.cli debug-persona --persona-id IN-PER-000001
```

#### Market Runner Issues
```bash
# Check market logs
make logs-component COMPONENT=market_runner

# Debug specific market
python -m persona_market.cli debug-market --market-id MKT_20260120

# Replay market with debug mode
python -m persona_market.cli replay-market \
  --market-id MKT_20260120 \
  --debug-level VERBOSE
```

#### Security Layer Issues
```bash
# Verify vault integrity
python -m persona_market.cli verify-vault --vault-id YOUR_VAULT

# Check encryption status
python -m persona_market.cli encryption-status

# Audit trail verification
python -m persona_market.cli verify-audit --vault-id YOUR_VAULT
```

#### Governance Issues
```bash
# Check UAAL policy violations
python -m persona_market.cli uaal-violations --since 24h

# View anomaly reports
python -m persona_market.cli anomalies --vault-id YOUR_VAULT

# Debug specific action
python -m persona_market.cli debug-action --action-id ACT_123
```

#### Cost Optimization Issues
```bash
# Check cost breakdown
python -m persona_market.cli cost-analysis --date 2026-01-20

# View routing decisions
python -m persona_market.cli routing-log --last 100

# Check cache performance
python -m persona_market.cli cache-stats
```

### Log Analysis

All logs include:
- **Timestamp**: Precise nanosecond timestamp
- **Request ID**: Trace across services
- **User ID**: Who triggered action
- **Component**: Which module logged
- **Level**: DEBUG/INFO/WARN/ERROR/CRITICAL
- **Context**: Full context dictionary

Example log entry:
```json
{
  "timestamp": "2026-01-20T10:23:45.123456Z",
  "request_id": "req_abc123",
  "user_id": "user_xyz",
  "vault_id": "client_hdfc",
  "component": "market_runner",
  "level": "ERROR",
  "message": "Market vote rejected by UAAL",
  "context": {
    "market_id": "MKT_20260120",
    "persona_id": "IN-PER-000042",
    "reason": "extreme_confidence",
    "policy": "block_extreme_confidence",
    "confidence_value": 0.99
  },
  "traceback": "...",
  "version": "2.0.5"
}
```

### Error Tracking

Every error includes:
1. **Error ID**: Unique identifier
2. **Root Cause**: Analyzed cause
3. **Component Stack**: Call chain
4. **Related Requests**: Other affected requests
5. **Suggested Fix**: Auto-generated fix suggestion

### Performance Monitoring

```bash
# Check performance metrics
make metrics

# View slow queries
make slow-queries

# Check memory usage
make memory-profile

# CPU profiling
make cpu-profile
```

---

## 📊 Monitoring

### Metrics Collected

- **Request Metrics**: Count, latency, errors
- **Business Metrics**: Markets run, personas generated, revenue
- **Security Metrics**: Policy violations, anomalies detected
- **Cost Metrics**: LLM costs, cache hit rate
- **Infrastructure Metrics**: CPU, memory, disk

### Dashboards

- **Operations**: http://localhost:3000/dashboards/ops
- **Business**: http://localhost:3000/dashboards/business
- **Security**: http://localhost:3000/dashboards/security
- **Costs**: http://localhost:3000/dashboards/costs

### Alerts

Configured alerts for:
- Error rate > 5%
- Latency p95 > 2s
- Policy violations > 10/hour
- Budget exceeded
- Anomalies detected
- Disk usage > 85%

---

## 🔧 Development

### Setup Development Environment

```bash
make dev-setup
```

### Code Style

We use:
- **Black**: Code formatting
- **isort**: Import sorting
- **flake8**: Linting
- **mypy**: Type checking
- **pytest**: Testing

```bash
# Format code
make format

# Run linters
make lint

# Type check
make type-check

# Run all checks
make check
```

### Pre-commit Hooks

```bash
# Install hooks
pre-commit install

# Run manually
pre-commit run --all-files
```

### Running Tests

```bash
# All tests
make test

# Unit tests only
make test-unit

# Integration tests
make test-integration

# With coverage
make test-coverage
```

---

## 🚀 Deployment

### Docker

```bash
# Build image
make docker-build

# Run locally
make docker-run

# Push to registry
make docker-push
```

### Kubernetes

```bash
# Deploy to staging
make deploy-staging

# Deploy to production
make deploy-production

# Rollback
make rollback
```

### Environment Variables

Required:
```bash
# Security
VAULT_MASTER_KEY=...
ENCRYPTION_KEY=...

# APIs
ANTHROPIC_API_KEY=...
OPENAI_API_KEY=...

# Database
DATABASE_URL=postgresql://...
REDIS_URL=redis://...

# Monitoring
SENTRY_DSN=...
DATADOG_API_KEY=...
```

---

## 📚 Documentation

- **API Docs**: `/docs/api/`
- **Architecture**: `/docs/architecture/`
- **Deployment**: `/docs/deployment/`
- **Examples**: `/docs/examples/`
- **Debugging**: `/docs/debugging/`

---

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md)

---

## 📄 License

Apache 2.0 - See [LICENSE](LICENSE)

---

## 🆘 Support

- **Issues**: https://github.com/YOUR_ORG/persona-market/issues
- **Discussions**: https://github.com/YOUR_ORG/persona-market/discussions
- **Email**: support@personamarket.ai
- **Slack**: #persona-market

---

**Built for scale. Ready for production. 🚀**

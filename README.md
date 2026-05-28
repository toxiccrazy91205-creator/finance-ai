# FinanceAI - AI-Powered Accounting Platform

A production-grade multi-agent Finance & Accounting AI Platform built with Django, LangGraph, React, and NVIDIA NIM.

## Architecture

```mermaid
graph TD
    A[Frontend React] --> B[Django REST API]
    B --> C[LangGraph Supervisor]
    C --> D[Invoice Agent]
    C --> E[Expense Agent]
    C --> F[Payroll Agent]
    C --> G[Tax Agent]
    D --> H[PostgreSQL]
    E --> H
    F --> H
    G --> H
    C --> I[ChromaDB Memory]
    C --> J[NVIDIA NIM LLM]
    B --> K[Celery + Redis]
```

## Features

- **AI Agent Console** - Chat with specialized finance AI agents
- **Invoice Management** - Create, send, and track invoices with payment reminders
- **Expense Tracking** - Categorize expenses, analyze spending patterns
- **Payroll Management** - Calculate salaries, deductions, generate payslips
- **GST & Tax Center** - Tax record management, GST returns, compliance tracking
- **Reports & Analytics** - Financial summaries, expense analytics, payroll reports
- **Dashboard** - Real-time financial overview with key metrics
- **Multi-Agent Orchestration** - LangGraph-powered supervisor coordinates between agents
- **Vector Memory** - ChromaDB for persistent conversation memory and context retrieval
- **Dark/Light Mode** - Modern glassmorphism UI with theme support
- **JWT Authentication** - Secure token-based authentication with refresh tokens

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python, Django, Django REST Framework |
| AI Framework | LangChain, LangGraph |
| Frontend | React, React Router, Axios, Recharts |
| Database | PostgreSQL |
| Queue | Celery + Redis |
| Vector DB | ChromaDB |
| LLM Provider | NVIDIA NIM API |
| Auth | JWT (SimpleJWT) |
| Deployment | Docker, Docker Compose |

## Quick Start

### Prerequisites

- Docker and Docker Compose
- NVIDIA API Key (for AI features)

### Setup

1. Clone the repository:
```bash
git clone <repo-url>
cd finance
```

2. Create `.env` file:
```bash
cp backend/.env.example .env
# Edit .env and add your NVIDIA_API_KEY
```

3. Start all services:
```bash
docker compose up --build
```

4. Access the platform:
- Frontend: http://localhost
- API: http://localhost:8000/api/
- API Docs: http://localhost:8000/api/docs/
- Admin: http://localhost:8000/admin/

### Default Credentials

- Email: admin@financeai.com
- Password: admin123

## Project Structure

```
backend/
├── apps/                    # Django applications
│   ├── invoices/            # Invoice management
│   ├── expenses/            # Expense tracking
│   ├── payroll/             # Payroll management
│   ├── tax/                 # GST & Tax management
│   ├── ai_agents/           # AI agent conversations
│   ├── users/               # User management & auth
│   └── common/              # Shared utilities
├── core/                    # Django project configuration
│   ├── settings/            # Settings modules
│   ├── config/              # App configuration
│   └── security/            # Security utilities
├── langgraph_agents/        # AI agent framework
│   ├── graphs/              # LangGraph workflow definitions
│   ├── nodes/               # Agent node implementations
│   ├── tools/               # Agent tools and functions
│   ├── memory/              # Vector memory (ChromaDB)
│   ├── prompts/             # Agent prompt templates
│   └── state/               # State type definitions
├── services/                # Business logic layer
├── repositories/            # Data access layer
└── Dockerfile

frontend/
├── src/
│   ├── pages/               # Route pages
│   ├── components/          # Reusable components
│   ├── layouts/             # Layout components
│   ├── services/            # API client
│   ├── context/             # React context providers
│   ├── hooks/               # Custom hooks
│   └── styles/              # CSS styles
└── Dockerfile
```

## API Endpoints

### Authentication
- `POST /api/auth/register/` - Register new user
- `POST /api/auth/login/` - Login
- `POST /api/auth/refresh/` - Refresh token
- `GET /api/auth/me/` - Current user
- `POST /api/auth/change-password/` - Change password

### Invoices
- `GET/POST /api/invoices/invoices/` - List/Create invoices
- `GET/PUT/DELETE /api/invoices/invoices/{id}/` - Invoice CRUD
- `POST /api/invoices/invoices/{id}/mark_sent/` - Mark as sent
- `POST /api/invoices/invoices/{id}/mark_paid/` - Mark as paid
- `GET /api/invoices/invoices/overdue/` - Overdue invoices
- `GET/POST /api/invoices/clients/` - Client management

### Expenses
- `GET/POST /api/expenses/expenses/` - List/Create expenses
- `GET /api/expenses/expenses/analytics/` - Expense analytics
- `GET /api/expenses/expenses/summary/` - Monthly summary
- `GET/POST /api/expenses/categories/` - Category management

### Payroll
- `GET/POST /api/payroll/payrolls/` - List/Create payroll records
- `GET /api/payroll/payrolls/summary/` - Payroll summary
- `GET/POST /api/payroll/employees/` - Employee management

### Tax
- `GET/POST /api/tax/records/` - Tax records
- `GET/POST /api/tax/gst-returns/` - GST returns
- `GET /api/tax/compliance/` - Compliance checks

### AI Agent
- `POST /api/ai/chat/` - Chat with AI agents
- `GET /api/ai/conversations/` - List conversations
- `GET /api/ai/conversations/{id}/messages/` - Conversation messages
- `GET /api/ai/logs/` - Agent execution logs

### Dashboard & Reports
- `GET /api/common/dashboard/` - Dashboard data
- `GET /api/common/reports/?type={type}` - Reports (financial/expense/payroll/tax)

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Django secret key | - |
| `DEBUG` | Debug mode | True |
| `DB_NAME` | PostgreSQL database name | finance_db |
| `DB_USER` | PostgreSQL user | postgres |
| `DB_PASSWORD` | PostgreSQL password | postgres |
| `DB_HOST` | PostgreSQL host | postgres |
| `DB_PORT` | PostgreSQL port | 5432 |
| `REDIS_URL` | Redis connection URL | redis://redis:6379/0 |
| `NVIDIA_API_KEY` | NVIDIA NIM API key | - |
| `NVIDIA_MODEL` | NVIDIA model name | nvidia/llama-3.1-nemotron-70b-instruct |
| `CORS_ALLOWED_ORIGINS` | CORS origins | http://localhost:3000 |

## Agent Architecture

### Supervisor Agent
Routes queries to specialized agents based on analysis of user intent.

### Invoice Agent
Handles invoice creation, payment tracking, reminders, and billing queries.

### Expense Agent
Manages expense tracking, categorization, receipt analysis, and spending insights.

### Payroll Agent
Processes salary calculations, payslips, deductions, and employee payments.

### Tax Agent
Manages GST calculations, tax filings, compliance tracking, and deadlines.

## Development

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements/base.txt
python manage.py migrate
python manage.py runserver
```

### Frontend
```bash
cd frontend
npm install
npm start
```

## License

MIT

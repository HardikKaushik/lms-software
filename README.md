# Lead Management System (LMS) - CRM

A production-grade Lead Management System with Facebook & Instagram DM integration using Meta APIs.

## 🏗️ Project Structure

```
lms/
├── backend/          # Django REST API
│   ├── config/       # Django project settings
│   ├── users/        # User management & authentication
│   ├── leads/        # Lead management
│   ├── conversations/# Conversation & messaging
│   ├── social_integrations/  # Meta API integration
│   ├── automations/  # Automation rules
│   ├── notifications/  # Notification system
│   └── analytics/    # Analytics & reporting
│
└── frontend/         # React + Vite frontend
    ├── src/
    │   ├── components/  # Reusable components
    │   ├── pages/       # Page components
    │   ├── contexts/    # React contexts
    │   ├── services/    # API services
    │   └── config/       # Configuration
```

## 🚀 Quick Start

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Run migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

6. Create superuser:
```bash
python manage.py createsuperuser
```

7. Run server:
```bash
python manage.py runserver
```

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Create `.env` file:
```bash
cp .env.example .env
# Set VITE_API_BASE_URL=http://localhost:8000/api/v1
```

4. Run development server:
```bash
npm run dev
```

## 🐳 Docker Setup

### Backend with Docker

```bash
cd backend
docker-compose up -d
```

This will start:
- PostgreSQL database on port 5432
- Redis on port 6379
- Django server on port 8000

## 📋 Features

### Core Features
- ✅ User authentication with JWT
- ✅ Role-based access control (Super Admin, Admin, Sales Agent, Support Agent)
- ✅ Lead management with full lifecycle tracking
- ✅ Lead pipeline (New → Contacted → Qualified → Converted)
- ✅ Conversation management
- ✅ Social media DM integration (Facebook & Instagram)
- ✅ Webhook handling for Meta APIs
- ✅ Follow-up scheduling
- ✅ Activity logging & audit trails
- ✅ Analytics dashboard

### Lead Management
- Create, update, delete leads
- Lead assignment to agents
- Lead status tracking
- Lead source tracking
- Tags and notes
- Soft delete functionality
- CSV import support (structure ready)

### Social Integration
- Facebook Messenger integration
- Instagram DM integration
- Auto-create leads from DMs
- Link conversations to leads
- Send messages via Meta API
- Webhook signature verification

### Analytics
- Dashboard statistics
- Lead conversion funnel
- Source ROI tracking
- Agent performance metrics

## 🔐 Authentication

The system uses JWT (JSON Web Tokens) for authentication:
- Access tokens (short-lived)
- Refresh tokens (long-lived)
- Automatic token refresh on expiry

## 🔌 API Endpoints

### Authentication
- `POST /api/auth/token/` - Login
- `POST /api/auth/token/refresh/` - Refresh token

### Leads
- `GET /api/v1/leads/` - List leads
- `POST /api/v1/leads/` - Create lead
- `GET /api/v1/leads/{id}/` - Get lead
- `PATCH /api/v1/leads/{id}/` - Update lead
- `POST /api/v1/leads/{id}/soft_delete/` - Soft delete
- `POST /api/v1/leads/{id}/update_status/` - Update status

### Conversations
- `GET /api/v1/conversations/` - List conversations
- `GET /api/v1/conversations/{id}/` - Get conversation
- `POST /api/v1/conversations/{id}/assign/` - Assign to agent
- `POST /api/v1/conversations/{id}/link_lead/` - Link to lead

### Social Integrations
- `GET /api/v1/social/integrations/` - List integrations
- `POST /api/v1/social/integrations/` - Create integration
- `POST /api/v1/social/integrations/{id}/test_connection/` - Test connection
- `POST /api/v1/social/integrations/{id}/send_message/` - Send message
- `POST /api/v1/social/webhooks/meta/` - Meta webhook endpoint

### Analytics
- `GET /api/v1/analytics/dashboard/` - Dashboard stats
- `GET /api/v1/analytics/agent-performance/` - Agent performance

## 🔧 Configuration

### Backend Environment Variables

```env
DEBUG=True
SECRET_KEY=your-secret-key
DATABASE_URL=postgresql://user:password@localhost:5432/lms_db
REDIS_URL=redis://localhost:6379/0

META_APP_ID=your-meta-app-id
META_APP_SECRET=your-meta-app-secret
META_VERIFY_TOKEN=your-webhook-verify-token

JWT_ACCESS_TOKEN_LIFETIME=60
JWT_REFRESH_TOKEN_LIFETIME=1440
```

### Frontend Environment Variables

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

## 📱 Meta API Setup

1. Create a Meta App at https://developers.facebook.com/
2. Add Messenger and Instagram products
3. Get App ID and App Secret
4. Generate Page Access Token
5. Configure webhook URL: `https://yourdomain.com/api/v1/social/webhooks/meta/`
6. Set webhook verify token
7. Subscribe to webhook events

## 🧪 Testing

### Backend
```bash
cd backend
python manage.py test
```

### Frontend
```bash
cd frontend
npm test
```

## 📦 Deployment

### Backend
- Use Gunicorn for production
- Configure Nginx as reverse proxy
- Set up PostgreSQL database
- Configure environment variables
- Set up SSL certificates

### Frontend
```bash
npm run build
# Deploy dist/ folder to static hosting
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For issues and questions, please open an issue on GitHub.


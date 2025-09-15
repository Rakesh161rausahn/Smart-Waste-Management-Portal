<div align="center">

# ♻️ Smart Waste Management Portal

Sustainable waste tracking, gamification, analytics & administration — built for campuses, corporate parks, events and smart cities.

![Status](https://img.shields.io/badge/status-active-brightgreen) ![License](https://img.shields.io/badge/license-MIT-blue) ![Python](https://img.shields.io/badge/python-3.10%2B-informational) ![Flask](https://img.shields.io/badge/flask-3.x-black)

</div>


## 🔥 What This Solves
Untracked waste + no incentives ⇒ low participation. This portal turns disposal into a measurable, gamified, abuse‑resistant system with data for sustainability teams.

---

## 🌟 Core Feature Matrix

| Area | Capabilities |
|------|--------------|
| Student Engagement | QR / camera scanning, manual fallback, points, leaderboard, achievements (extensible) |
| Waste Logging | Dustbin registry, per‑scan metadata (type, estimated weight, timestamp, location) |
| Gamification | Points engine, rank, planned streaks & diminishing returns |
| Admin Ops | Dustbin CRUD, user insights, scan feeds, export tooling |
| Security | JWT auth, role separation, input validation, future signed QR tokens |
| Observability | Rich server logs, structured scan event logging, (hooks ready for metrics) |
| Extensibility | Service layer, modular routes, QR service abstraction |

---

## � Architecture Overview

```
Browser (HTML/CSS/JS) ──► Flask REST API ──► SQLAlchemy / SQLite (dev) | PostgreSQL (prod)
   ▲                        │
   │                        ├── QR Code Service (generation)
   │                        ├── Auth Service (OTP / password ready)
   │                        └── Email Service (optional)
   └── Event & State (JWT, localStorage, custom events)
```

Planned extensions: IoT fill sensors → event bus → predictive routing / ML.

---

## 🧩 Tech Stack

**Backend**: Flask, SQLAlchemy, Flask-JWT-Extended, Flask-Mail, qrcode, dotenv  
**Frontend**: Vanilla JS (modules), html5-qrcode (camera scanning), semantic HTML5, responsive CSS  
**Auth**: JWT access tokens, (OTP / email path scaffolded), password hashing (where enabled)  
**DB**: SQLite (default) / PostgreSQL ready  
**Ops Ready**: Docker / docker-compose, Nginx reverse proxy template  
**Quality**: pytest, black, isort, flake8 (optional)  

---

## ⚙️ Quick Start

### Option A – Fast Dev Launch
```bash
git clone <repository-url>
cd smart-waste-portal
python -m venv venv
venv\Scripts\activate  # (Windows)  |  source venv/bin/activate  # (macOS/Linux)
pip install -r backend/requirements.txt
cd backend
python app.py  # http://localhost:5000
```

### Option B – Docker
```bash
docker compose up -d
# open http://localhost:5000
```

### Option C – One-off DB Init (if needed)
```bash
python - <<"PY"
from app import app, db; 
app.app_context().push();
db.create_all(); print("DB Ready")
PY
```

Environment sample: copy `.env.example` → `.env` and adjust secrets.

---

## 📁 Structure
```
smart-waste-portal/
├── backend/
│   ├── app.py              # App factory + blueprint registration
│   ├── models.py           # ORM models (Student, Dustbin, WasteScan, Admin, OTP)
│   ├── routes/             # auth, scans, dustbins, leaderboard, admin
│   ├── services/           # qr_service, email_service, auth_service
│   ├── create_sample_data.py
│   └── requirements.txt
├── frontend/
│   ├── public/             # index.html, static assets
│   └── src/                # api.js, auth.js, scanner.js, dashboard.js, etc.
├── tests/                  # (sample tests, extend as needed)
├── scripts/                # QR utilities, future migrations
└── README.md
```

---

## 🔐 Current Security & Integrity Layers

| Layer | Implemented Now | Notes / Next Step |
|-------|-----------------|-------------------|
| JWT Auth | ✅ | 24h expiry, revocable by clearing token client side |
| Role Separation | ✅ | Student vs Admin claims in JWT |
| Input Validation | ✅ | Backend checks for required fields |
| Error Handling | ✅ | Unified JSON errors, toast mapping |
| Rate Friction (Manual) | Partial | Cooldowns & caps design below (implement gradually) |
| Points Integrity | Basic | Future: dynamic rules engine |
| Signed QR (HMAC) | Planned | Prevent offline reuse / screenshot farming |
| Abuse Logging | Partial | IP + UA logging scaffold present |
| CSRF | N/A (pure API + token) | Consider double submit for web forms if sessions added |
| HTTPS | Deploy concern | Use Nginx / certbot in prod |

---

## 🛡 Anti‑Abuse & Fair Play (Design + Partial Impl)

| Risk | Mitigation (Now) | Planned Enhancements |
|------|------------------|----------------------|
| Repeated rapid re‑scan of same bin | Client form validation, future cooldown | Server enforced `SCAN_COOLDOWN_SECONDS` |
| Farming single bin daily | Manual monitoring | Per‑user per‑bin daily cap (`MAX_BIN_SCANS_PER_DAY`) |
| Unlimited daily points | Simple accumulation | Daily point cap (`DAILY_POINTS_CAP`) |
| QR photo reuse | Static code | Rotating signed QR (epoch slot HMAC) |
| Scripted API calls | JWT required | Behavior anomaly flagging (burst detection) |
| Fake weight inflation | Weight optional | Sensor / delta validation (future) |

Planned server variables (not all active yet):
```
SCAN_COOLDOWN_SECONDS=300
DAILY_POINTS_CAP=50
MAX_BIN_SCANS_PER_DAY=3
QR_SIGN_SECRET=change_me
```

---

## 💾 Data Model (Essentials)

| Model | Key Fields | Highlights |
|-------|------------|------------|
| Student | id, email, name, last_login | `total_points` sums `points_awarded` |
| Dustbin | id, location, dustbin_type, qr_code_path | Supports type-based future multipliers |
| WasteScan | id, student_id, dustbin_id, points_awarded, timestamp | Extendable with signature / sensor fields |
| Admin | id, role | For platform governance |
| OTPVerification | email, otp_code, purpose, expires_at | Enables OTP/login flows |

---

## 🔌 API (Representative Subset)

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/auth/register` | Register student |
| POST | `/api/auth/login` | Authenticate / obtain token |
| GET | `/api/auth/profile` | Authenticated user profile |
| POST | `/api/scans` | Log waste scan (JWT required) |
| GET | `/api/scans/stats` | Personal scan + point stats |
| GET | `/api/leaderboard` | Ranking list |
| POST | `/api/dustbins` | Create dustbin (admin) |

All responses are JSON; errors use `{ "error": "message" }` convention.

---

## 🧪 Testing
```bash
pip install -r backend/requirements.txt pytest pytest-cov
pytest -q
pytest --cov=backend --cov-report=term-missing
```
Add scenarios: scan cooldown, invalid dustbin, auth expiry.

---

## 🛠 Dev Tooling
```bash
black backend/
isort backend/
flake8 backend/
```
Optional pre-commit config can be added for consistency.

---

## 🚀 Deployment Notes

| Environment | Action |
|-------------|--------|
| Dev | `python app.py` (auto reload) |
| Docker Dev | `docker compose up -d` |
| Prod (Gunicorn) | `gunicorn app:app --bind 0.0.0.0:5000 --workers 4` |
| Reverse Proxy | Nginx serve static → proxy /api |

Use PostgreSQL in production (adjust `DATABASE_URL`). Enable HTTPS & rotate secrets.

---

## 🌍 Real World Use Cases
- University dorm + inter-department sustainability challenges
- Corporate campus ESG tracking & internal green rewards
- Event / festival temporary bin network with scan metrics
- Municipal ward pilot for citizen engagement
- Shopping mall / airport zone usage analytics

---

## 🧭 Roadmap Snapshot

**Short Term (Now → 3 mo)**: Cooldown + caps backend, signed QR, badge tiers, streak logic, export refinements.  
**Mid Term (3 → 6 mo)**: IoT sensor ingestion, anomaly detection, PWA offline scan queue, GraphQL layer.  
**Long Term (6+ mo)**: ML prediction (fill / route), carbon credit ledger, multi-tenant mode, AI contamination detection.

---

## 🩺 Troubleshooting Quick Sheet

| Symptom | Check |
|---------|-------|
| Cannot scan camera | Browser permission, served over `http://localhost` (HTTPS required on remote) |
| Login fails (attribute error) | Ensure `WasteScan.points_awarded` used (not `points_earned`) |
| Scan 401 errors | JWT expired → re-login; inspect `Authorization` header in dev tools |
| Points not increasing | Daily cap? Duplicate rapid scan? (future cooldown) |
| Static not loading | Confirm `static_folder` path in `app.py` |

**Database peek (SQLite)**:
```bash
sqlite3 waste_management.db "SELECT name FROM sqlite_master WHERE type='table';"
```

---

## 🔒 Security Checklist (Recommended Before Production)
1. Set strong `SECRET_KEY` & `JWT_SECRET_KEY` in `.env`  
2. Switch to PostgreSQL (`DATABASE_URL=postgresql://...`)  
3. Enforce HTTPS (Nginx + certbot)  
4. Activate abuse controls (cooldown, caps)  
5. Add structured access logs & monitoring  
6. Rotate QR signatures daily  
7. Add backup + retention policy  

---

## 🤝 Contributing Flow
```bash
git checkout -b feature/my-improvement
# implement + test
pytest
git commit -m "feat: add X"
git push origin feature/my-improvement
```
Open a PR with context + screenshots (if UI change).

---

## 📄 License
MIT – see `LICENSE`.

---

## ❤️ Acknowledgements
- Contributors & early testers
- Open source ecosystem (Flask, SQLAlchemy, html5-qrcode)

> Built to promote measurable sustainability impact through simple, reliable tooling.

## 🏗️ Technology Stack

### Backend
- **Python 3.10+** with Flask web framework
- **SQLAlchemy** for database ORM
- **Flask-JWT-Extended** for JWT authentication
- **Flask-Mail** for email services
- **SQLite/PostgreSQL** for data storage
- **QR Code generation** with Python qrcode library

### Frontend
- **Vanilla JavaScript** (ES6+)
- **HTML5** with semantic markup
- **CSS3** with modern features and responsive design
- **Font Awesome** for icons
- **Google Fonts** for typography

### DevOps & Deployment
- **Docker** with multi-container setup
- **Nginx** reverse proxy
- **Docker Compose** for orchestration
- **Pre-commit hooks** for code quality
- **GitHub Actions** ready for CI/CD

## 🚀 Quick Start

### Option 1: Automated Setup (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd smart-waste-portal

# Run automated setup
python setup.py

# Start the development server
# Windows:
venv\\Scripts\\activate
cd backend
python app.py

# Linux/Mac:
source venv/bin/activate
cd backend
python app.py
```

### Option 2: Manual Setup

1. **Clone and Setup Environment**
   ```bash
   git clone <repository-url>
   cd smart-waste-portal
   python -m venv venv
   
   # Activate virtual environment
   # Windows: venv\\Scripts\\activate
   # Linux/Mac: source venv/bin/activate
   
   pip install -r backend/requirements.txt
   ```

2. **Configure Environment**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Initialize Database**
   ```bash
   cd backend
   python -c "from app import app, db; app.app_context().push(); db.create_all()"
   ```

4. **Generate Test Data**
   ```bash
   python scripts/generate_qr.py --test
   ```

5. **Start Development Server**
   ```bash
   cd backend
   python app.py
   ```

### Option 3: Docker Deployment

```bash
# Development with Docker
docker-compose up -d

# Production deployment
docker-compose -f docker-compose.prod.yml up -d
```

## 📁 Project Structure

```
smart-waste-portal/
├── backend/                 # Flask API server
│   ├── models.py           # Database models
│   ├── app.py              # Main application
│   ├── routes/             # API route handlers
│   ├── services/           # Business logic services
│   └── requirements.txt    # Python dependencies
├── frontend/               # Client-side application
│   ├── public/             # Static HTML files
│   └── src/                # JavaScript modules
├── scripts/                # Utility scripts
│   └── generate_qr.py      # QR code generation
├── docker-compose.yml      # Docker configuration
├── Dockerfile              # Container definition
├── nginx.conf              # Nginx configuration
├── .env.example            # Environment template
└── setup.py                # Automated setup script
```

## 🔧 Configuration

### Environment Variables

Key configuration options in `.env`:

```bash
# Database
DATABASE_URL=sqlite:///instance/smart_waste.db

# Email (for OTP verification)
MAIL_SERVER=smtp.gmail.com
MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_app_password

# Security
SECRET_KEY=your_secret_key
JWT_SECRET_KEY=your_jwt_secret

# Features
ENABLE_EMAIL_VERIFICATION=True
ENABLE_RATE_LIMITING=False
```

### Database Configuration

**SQLite (Development)**
```bash
DATABASE_URL=sqlite:///instance/smart_waste.db
```

**PostgreSQL (Production)**
```bash
DATABASE_URL=postgresql://user:password@localhost:5432/database
```

## 📡 API Documentation

### Authentication Endpoints

```bash
POST /api/auth/register     # Register new student
POST /api/auth/login        # Request login OTP
POST /api/auth/verify-otp   # Verify OTP and get token
POST /api/auth/refresh      # Refresh JWT token
POST /api/auth/logout       # Logout user
```

### Core Endpoints

```bash
GET  /api/dustbins          # List all dustbins
POST /api/dustbins          # Create dustbin (admin)
GET  /api/scans             # Get user's scans
POST /api/scans             # Log new scan
GET  /api/leaderboard       # Get leaderboard data
GET  /api/dashboard         # Get dashboard stats
```

### Admin Endpoints

```bash
GET  /api/admin/students    # List all students
GET  /api/admin/scans       # List all scans
POST /api/admin/dustbins    # Create dustbin
GET  /api/admin/stats       # System statistics
```

## 🎯 Usage Guide

### For Students

1. **Registration**
   - Visit the application homepage
   - Click "Get Started" or "Register"
   - Enter your name and email
   - Verify your email with the OTP code

2. **Scanning QR Codes**
   - Navigate to the "Scan" section
   - Point your camera at a dustbin QR code
   - Or manually enter the dustbin ID
   - Earn points for each scan!

3. **Tracking Progress**
   - View your dashboard for personal statistics
   - Check the leaderboard to see your ranking
   - Monitor your achievements and badges

### For Administrators

1. **Access Admin Panel**
   - Login with admin credentials
   - Navigate to the "Admin" section

2. **Manage Dustbins**
   - Create new dustbin locations
   - Generate QR codes for dustbins
   - Monitor dustbin usage statistics

3. **Monitor Students**
   - View student registration and activity
   - Export data for analysis
   - Manage system settings

## 🛠️ Development

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=backend --cov-report=html
```

### Code Quality

```bash
# Format code
black backend/

# Lint code
flake8 backend/

# Sort imports
isort backend/

# Run pre-commit hooks
pre-commit run --all-files
```

### Generate QR Codes

```bash
# Generate test QR codes
python scripts/generate_qr.py --test

# Generate single QR code
python scripts/generate_qr.py --dustbin-id "LIB-001"

# Generate batch QR codes
python scripts/generate_qr.py --batch-file dustbin_list.txt

# Get help
python scripts/generate_qr.py --help
```

## 🐳 Docker Deployment

### Development

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f app

# Stop services
docker-compose down
```

### Production

```bash
# Use production configuration
docker-compose -f docker-compose.prod.yml up -d

# Include SSL/HTTPS setup
# Edit nginx.conf for SSL configuration
```

## 🔒 Security Considerations

- **Authentication**: JWT tokens with expiration
- **Input Validation**: Comprehensive data validation
- **Rate Limiting**: API rate limiting (with Redis)
- **CORS**: Configurable CORS settings
- **SQL Injection**: SQLAlchemy ORM prevents injection
- **XSS Protection**: Content Security Policy headers
- **HTTPS**: Ready for SSL/TLS in production

## 📊 Monitoring & Logging

- **Application Logs**: Structured logging to files
- **Health Checks**: Built-in health check endpoints
- **Error Tracking**: Comprehensive error handling
- **Performance Metrics**: Request timing and statistics

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support & Troubleshooting

### Common Issues

**Database Connection Error**
- Check DATABASE_URL in .env
- Ensure database exists and is accessible

**Email OTP Not Working**
- Verify MAIL_* configuration in .env
- Check spam folder for OTP emails
- Ensure app passwords are used for Gmail

**QR Codes Not Generating**
- Install PIL/Pillow: `pip install Pillow`
- Check write permissions for qr_codes directory

**Frontend Not Loading**
- Ensure Flask is serving static files correctly
- Check browser console for JavaScript errors

### Getting Help

1. Check the logs in `logs/app.log`
2. Review the issue tracker on GitHub
3. Consult the API documentation
4. Run the setup script for environment validation

## 🔄 Changelog

### Version 1.0.0
- Initial release with core functionality
- Student registration and authentication
- QR code scanning and point system
- Leaderboard and dashboard features
- Admin management interface
- Docker deployment support

---

**Built with ❤️ for sustainable campus management**

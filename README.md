# AI Candidate Interview Evaluation System

A comprehensive Flask-based web application for processing audio interviews and generating AI-powered candidate evaluations using multiple LLM approaches.

## 🚀 Features

- **Audio Processing**: Upload and transcribe interview audio files
- **AI-Powered Analysis**: Extract candidate information using OpenAI GPT or local LLM
- **Comprehensive Reports**: Generate detailed PDF evaluation reports
- **Candidate Management**: View, search, and manage candidate profiles
- **Interviewer Management**: Add and manage interviewer profiles
- **Database Integration**: MySQL database for persistent storage
- **Responsive UI**: Modern web interface with search and filtering

## 📁 Project Structure

```
candidate-evaluation-system/
├── app.py                          # Main Flask application
├── config.py                       # Configuration settings
├── requirements.txt                # Python dependencies
├── README.md                       # Project documentation
├── __init__.py                     # Package initialization
│
├── routes/                         # Flask route handlers
│   ├── __init__.py
│   ├── main_routes.py             # Authentication & main pages
│   ├── candidate_routes.py        # Candidate management
│   └── interviewer_routes.py      # Interviewer management
│
├── models/                         # Database models
│   ├── __init__.py
│   └── database_models.py         # Database operations
│
├── services/                       # Business logic services
│   ├── __init__.py
│   ├── ai_extraction.py           # AI analysis functions
│   ├── audio_processor.py         # Audio processing
│   └── pdf_generator.py           # PDF report generation
│
├── utils/                          # Utility functions
│   ├── __init__.py
│   └── database.py                # Database connection
│
├── templates/                      # HTML templates
│   ├── home.html
│   ├── adminlogin.html
│   ├── admindash.html
│   ├── candidateadd.html
│   ├── audioadd.html
│   ├── add_interviewer.html
│   └── view_interviewers.html
│
├── static/                         # Static assets
│   ├── css/
│   ├── js/
│   ├── transcripts/               # Generated transcripts
│   └── reports/                   # Generated PDF reports
│
└── uploads/                        # Uploaded audio files
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- MySQL Server
- FFmpeg (for audio processing)

### 1. Clone & Install Dependencies
```bash
# Install Python dependencies
pip install -r requirements.txt

# Install FFmpeg (Windows)
# Download from https://ffmpeg.org/download.html
# Add to system PATH
```

### 2. Database Setup
```sql
CREATE DATABASE candidate_evaluation;
```

### 3. Environment Configuration
Create a `.env` file in the project root:
```env
# Flask Configuration
SECRET_KEY=your-secret-key-here
FLASK_DEBUG=True

# Database Configuration
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your-password
DB_NAME=candidate_evaluation

# AI Configuration
OPENAI_API_KEY=your-openai-api-key
USE_LOCAL_LLM=false

# FFmpeg Path (Windows)
FFMPEG_PATH=C:\path\to\ffmpeg\bin
```

### 4. Run the Application
```bash
# From project root directory
python app.py
```

The application will be available at `http://127.0.0.1:5000`

## 🔧 Configuration Options

### AI Analysis Modes
1. **OpenAI API**: Set `OPENAI_API_KEY` for cloud-based analysis
2. **Local LLM**: Set `USE_LOCAL_LLM=true` for offline analysis
3. **Regex Fallback**: Automatic fallback if AI services fail

### Database
- Supports MySQL databases
- Automatic table creation on first run
- Schema migration for new features

## 📊 Usage

### Admin Login
- Default credentials: Configure in database
- Access dashboard with full system control

### Candidate Management
1. **Upload Audio**: Add interview audio files
2. **AI Processing**: Automatic transcription and analysis
3. **View Profiles**: Search and filter candidates
4. **Generate Reports**: Download PDF evaluations

### Interviewer Management
1. **Add Interviewers**: Create interviewer profiles
2. **Manage Status**: Activate/deactivate interviewers
3. **View Details**: Comprehensive interviewer database

## 🏗️ Architecture

### Service Layer Pattern
- **Routes**: Handle HTTP requests and responses
- **Services**: Contain business logic (AI, audio, PDF)
- **Models**: Database operations and data models
- **Utils**: Helper functions and configurations

### AI Pipeline
1. Audio upload → FFmpeg conversion → Speech recognition
2. Transcript → AI analysis → Structured data extraction
3. Database storage → PDF generation → Report delivery

## 🔒 Security Features

- Environment-based configuration
- Input validation and sanitization
- Secure file upload handling
- Database connection pooling

## 📈 Performance

- Local LLM caching for faster subsequent runs
- Database connection optimization
- Efficient audio processing with FFmpeg
- Responsive web interface

## 🐛 Troubleshooting

### Common Issues
1. **Import Errors**: Ensure all dependencies are installed
2. **Database Connection**: Verify MySQL credentials
3. **Audio Processing**: Check FFmpeg installation and PATH
4. **AI Services**: Confirm API keys or local model availability

### Logs
- Flask debug mode provides detailed error logs
- AI processing status shown in console
- Database operations logged for debugging

## 🤝 Contributing

1. Follow the established project structure
2. Add tests for new features
3. Update documentation
4. Ensure compatibility with existing codebase

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section
2. Review Flask and dependency documentation
3. Ensure all prerequisites are properly installed

## 🗄️ SQL Queries & Database Schema

### Database Creation
```sql
CREATE DATABASE candidate_evaluation;
```

### Candidates Table
```sql
CREATE TABLE IF NOT EXISTS candidates (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255),
    place VARCHAR(255),
    experience VARCHAR(255),
    communication TEXT,
    technical TEXT,
    education TEXT,
    skills TEXT,
    projects TEXT,
    strengths TEXT,
    weaknesses TEXT,
    overall_assessment TEXT,
    recommendation TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Interviewers Table
```sql
CREATE TABLE IF NOT EXISTS interviewers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    department VARCHAR(255),
    experience VARCHAR(255),
    specialization VARCHAR(255),
    status ENUM('active', 'inactive') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Common Queries
```sql
-- Get all candidates
SELECT * FROM candidates ORDER BY created_at DESC;

-- Get candidate by ID
SELECT * FROM candidates WHERE id = ?;

-- Get all active interviewers
SELECT * FROM interviewers WHERE status = 'active';

-- Insert new candidate
INSERT INTO candidates (name, place, experience, communication, technical, education, skills, projects, strengths, weaknesses, overall_assessment, recommendation)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);

-- Update candidate
UPDATE candidates SET name=?, place=?, experience=?, ... WHERE id=?;

-- Delete candidate
DELETE FROM candidates WHERE id=?;

-- Search candidates by name
SELECT * FROM candidates WHERE name LIKE '%search_term%';
```

## 🚀 Running on Another System

### Prerequisites
- Python 3.8 or higher
- MySQL Server 5.7+ or MariaDB 10.0+
- FFmpeg for audio processing
- Git (for cloning the repository)

### Step-by-Step Setup

1. **Clone the Repository**
   ```bash
   git clone <repository-url>
   cd candidate-evaluation-system
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   
   # Activate virtual environment
   # Windows:
   venv\Scripts\activate
   # Linux/Mac:
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install FFmpeg**
   - **Windows**: Download from https://ffmpeg.org/download.html and add to PATH
   - **Linux**: `sudo apt install ffmpeg`
   - **Mac**: `brew install ffmpeg`

5. **Setup MySQL Database**
   ```sql
   CREATE DATABASE candidate_evaluation;
   CREATE USER 'app_user'@'localhost' IDENTIFIED BY 'your_password';
   GRANT ALL PRIVILEGES ON candidate_evaluation.* TO 'app_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

6. **Configure Environment**
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials and API keys
   ```

7. **Initialize Database**
   ```bash
   python -c "from models.database_models import Candidate, Interviewer; Candidate.create_table(); Interviewer.create_table()"
   ```

8. **Run the Application**
   ```bash
   python app.py
   ```

9. **Access the Application**
   - Open browser: `http://127.0.0.1:5000`
   - Default admin login: Configure in database or check adminlogin.py

### Troubleshooting Common Issues
- **Database Connection Error**: Verify MySQL is running and credentials are correct
- **FFmpeg Not Found**: Ensure FFmpeg is installed and in PATH
- **Import Errors**: Activate virtual environment and reinstall requirements
- **Port Already in Use**: Change port in app.py or kill process using port 5000

## 🚢 Deployment on Another System

### Option 1: Manual Server Deployment

1. **Server Requirements**
   - Ubuntu 20.04+ or CentOS 7+
   - Python 3.8+
   - MySQL/MariaDB
   - Nginx (web server)
   - Supervisor (process manager)

2. **Server Setup**
   ```bash
   # Update system
   sudo apt update && sudo apt upgrade -y
   
   # Install Python and pip
   sudo apt install python3 python3-pip python3-venv -y
   
   # Install MySQL
   sudo apt install mysql-server -y
   sudo mysql_secure_installation
   
   # Install FFmpeg
   sudo apt install ffmpeg -y
   
   # Install Nginx
   sudo apt install nginx -y
   
   # Install Supervisor
   sudo apt install supervisor -y
   ```

3. **Deploy Application**
   ```bash
   # Clone repository
   git clone <repository-url> /var/www/candidate-evaluation
   cd /var/www/candidate-evaluation
   
   # Create virtual environment
   python3 -m venv venv
   source venv/bin/activate
   
   # Install dependencies
   pip install -r requirements.txt
   pip install gunicorn  # For production server
   ```

4. **Database Setup**
   ```sql
   mysql -u root -p
   CREATE DATABASE candidate_evaluation;
   CREATE USER 'app_user'@'localhost' IDENTIFIED BY 'secure_password';
   GRANT ALL PRIVILEGES ON candidate_evaluation.* TO 'app_user'@'localhost';
   EXIT;
   ```

5. **Configure Environment**
   ```bash
   cp .env.example .env
   # Edit .env with production settings
   FLASK_DEBUG=False
   SECRET_KEY=your-secure-secret-key
   ```

6. **Supervisor Configuration**
   Create `/etc/supervisor/conf.d/candidate-evaluation.conf`:
   ```ini
   [program:candidate-evaluation]
   directory=/var/www/candidate-evaluation
   command=/var/www/candidate-evaluation/venv/bin/gunicorn -w 4 -b 127.0.0.1:8000 app:app
   user=www-data
   autostart=true
   autorestart=true
   stderr_logfile=/var/log/candidate-evaluation.err.log
   stdout_logfile=/var/log/candidate-evaluation.out.log
   ```

7. **Nginx Configuration**
   Create `/etc/nginx/sites-available/candidate-evaluation`:
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
       
       location /static {
           alias /var/www/candidate-evaluation/static;
           expires 1y;
           add_header Cache-Control "public, immutable";
       }
   }
   ```

8. **Start Services**
   ```bash
   sudo supervisorctl reread
   sudo supervisorctl update
   sudo supervisorctl start candidate-evaluation
   
   sudo ln -s /etc/nginx/sites-available/candidate-evaluation /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

### Option 2: Docker Deployment

1. **Create Dockerfile**
   ```dockerfile
   FROM python:3.9-slim
   
   WORKDIR /app
   
   # Install system dependencies
   RUN apt-get update && apt-get install -y \
       ffmpeg \
       default-libmysqlclient-dev \
       build-essential \
       && rm -rf /var/lib/apt/lists/*
   
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   
   COPY . .
   
   EXPOSE 5000
   
   CMD ["python", "app.py"]
   ```

2. **Create docker-compose.yml**
   ```yaml
   version: '3.8'
   
   services:
     app:
       build: .
       ports:
         - "5000:5000"
       environment:
         - FLASK_DEBUG=False
         - DB_HOST=db
         - DB_USER=root
         - DB_PASSWORD=password
         - DB_NAME=candidate_evaluation
       depends_on:
         - db
       volumes:
         - ./uploads:/app/uploads
         - ./static:/app/static
     
     db:
       image: mysql:8.0
       environment:
         - MYSQL_ROOT_PASSWORD=password
         - MYSQL_DATABASE=candidate_evaluation
       ports:
         - "3306:3306"
       volumes:
         - mysql_data:/var/lib/mysql
         - ./init.sql:/docker-entrypoint-initdb.d/init.sql
   
   volumes:
     mysql_data:
   ```

3. **Deploy with Docker**
   ```bash
   docker-compose up -d
   ```

### Option 3: Cloud Deployment (AWS/Heroku)

#### Heroku Deployment
1. **Install Heroku CLI**
2. **Create Heroku App**
   ```bash
   heroku create your-app-name
   ```
3. **Configure Environment Variables**
   ```bash
   heroku config:set FLASK_DEBUG=False
   heroku config:set SECRET_KEY=your-secret-key
   heroku config:set DB_HOST=your-database-host
   # Add other required env vars
   ```
4. **Deploy**
   ```bash
   git push heroku main
   ```

#### AWS EC2 Deployment
1. **Launch EC2 Instance** (Ubuntu)
2. **Configure Security Groups** (ports 22, 80, 443)
3. **Connect via SSH**
4. **Follow Manual Server Deployment steps above**
5. **Setup SSL with Let's Encrypt** (optional)
   ```bash
   sudo apt install certbot python3-certbot-nginx
   sudo certbot --nginx -d your-domain.com
   ```

### Post-Deployment Checklist
- [ ] Application accessible via domain/IP
- [ ] Database connection working
- [ ] File uploads functional
- [ ] AI processing working
- [ ] Admin login accessible
- [ ] SSL certificate configured (production)
- [ ] Backups configured
- [ ] Monitoring/logging setup#   A I - B a s e d - A u d i o - T r a n s c r i p t i o n - a n d - C o n t e x t - A n a l y s i s - f o r - C a n d i d a t e - I n t e r v i e w - E v a l u a t i o n  
 
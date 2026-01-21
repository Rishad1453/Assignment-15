# Swagger API Documentation & Testing Guide

## 📍 Accessing Swagger UI

### URL
```
http://localhost:8000/api/docs
```

### Alternative Documentation URL
```
http://localhost:8000/redoc
```

---

## 🚀 Getting Started

### Step 1: Start the API Server

**Option A: Using Docker Compose**
```bash
cd /Users/rizon/Desktop/ML/Assignment-15
docker-compose up -d
```

**Option B: Local Development**
```bash
cd /Users/rizon/Desktop/ML/Assignment-15
python src/app.py
```

### Step 2: Open Swagger UI
Open your browser and go to: **http://localhost:8000/api/docs**

You should see the Swagger UI interface with all available endpoints.

---

## 📋 Available Endpoints

### 1️⃣ **GET /health** - Health Check
**Purpose:** Check if the system is running and what tools are available

**URL:** `http://localhost:8000/health`

**Response Example:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "tools_available": {
    "heart_disease_tool": true,
    "cancer_tool": true,
    "diabetes_tool": true,
    "web_search_tool": true
  },
  "database_files": {
    "heart_disease.db": true,
    "cancer.db": true,
    "diabetes.db": true
  }
}
```

**How to Test in Swagger:**
1. Find the `GET /health` endpoint
2. Click "Try it out"
3. Click "Execute"
4. See the response below

---

### 2️⃣ **GET /config** - Get Configuration
**Purpose:** View current system configuration

**URL:** `http://localhost:8000/config`

**Response Example:**
```json
{
  "app_name": "Medical Data Intelligence System",
  "app_version": "1.0.0",
  "environment": "development",
  "debug": true,
  "database_path": "./databases",
  "log_level": "INFO",
  "search_api_type": "serpapi",
  "enable_database_tools": true,
  "enable_web_search": true
}
```

**How to Test in Swagger:**
1. Find the `GET /config` endpoint
2. Click "Try it out"
3. Click "Execute"
4. View the configuration

---

### 3️⃣ **GET /api/v1/status** - System Status
**Purpose:** Get detailed system status and statistics

**URL:** `http://localhost:8000/api/v1/status`

**Response Example:**
```json
{
  "system_status": "operational",
  "uptime_seconds": 125.43,
  "total_queries_processed": 5,
  "success_rate": "100%",
  "total_tools": 4,
  "available_tools": 4,
  "database_records": {
    "heart_disease.db": 1025,
    "cancer.db": 1500,
    "diabetes.db": 768
  }
}
```

**How to Test in Swagger:**
1. Find the `GET /api/v1/status` endpoint
2. Click "Try it out"
3. Click "Execute"

---

### 4️⃣ **GET /api/v1/examples** - Get Example Questions
**Purpose:** See example questions you can ask the system

**URL:** `http://localhost:8000/api/v1/examples`

**Response Example:**
```json
{
  "database_questions": [
    "How many patients have heart disease?",
    "What's the average age of heart disease patients?",
    "How many cancer patients are in the database?",
    "What percentage of patients have diabetes?"
  ],
  "web_search_questions": [
    "What is diabetes?",
    "What are symptoms of heart disease?",
    "How is cancer treated?"
  ],
  "hybrid_questions": [
    "How many heart disease patients are there and what causes it?",
    "What percentage have diabetes and what treatment options exist?"
  ]
}
```

**How to Test in Swagger:**
1. Find the `GET /api/v1/examples` endpoint
2. Click "Try it out"
3. Click "Execute"

---

### 5️⃣ **POST /api/v1/ask** - Main Question Answering
**Purpose:** Ask a medical question and get intelligent answer with agent routing

**URL:** `http://localhost:8000/api/v1/ask`

**Request Body:**
```json
{
  "question": "How many patients have heart disease?"
}
```

**Response Example:**
```json
{
  "success": true,
  "question": "How many patients have heart disease?",
  "classification": "database",
  "confidence": 0.92,
  "tools_used": ["heart_disease_tool"],
  "final_answer": "Based on the database analysis, 557 patients (54.3%) have been diagnosed with heart disease.",
  "execution_log": [
    "Classification: database (0.92)",
    "Recommended tools: ['heart_disease_tool']",
    "Executing HeartDiseaseDBTool...",
    "Query executed successfully"
  ]
}
```

**How to Test in Swagger:**
1. Find the `POST /api/v1/ask` endpoint
2. Click "Try it out"
3. In the "Request body" section, enter your question:
```json
{
  "question": "How many patients have heart disease?"
}
```
4. Click "Execute"
5. View the response below

**Example Questions to Try:**

📊 **Database Questions:**
- "How many patients have heart disease?"
- "What's the average glucose level of diabetes patients?"
- "How many cancer patients are in the database?"

🔍 **Web Search Questions:**
- "What is diabetes?"
- "What are symptoms of heart disease?"
- "How is cancer treated?"

🔀 **Hybrid Questions:**
- "How many heart disease patients and what causes it?"
- "What percentage have diabetes and what's the treatment?"

---

### 6️⃣ **GET /api/v1/classify** - Classify Question
**Purpose:** Classify a question without executing it

**URL:** `http://localhost:8000/api/v1/classify?question=How%20many%20patients%20have%20heart%20disease?`

**Response Example:**
```json
{
  "success": true,
  "question": "How many patients have heart disease?",
  "classification": "database",
  "confidence": 0.92,
  "explanation": "Question matches database keywords (how many, count, statistics)"
}
```

**How to Test in Swagger:**
1. Find the `GET /api/v1/classify` endpoint
2. Click "Try it out"
3. In the "question" parameter field, enter: `How many patients have heart disease?`
4. Click "Execute"

---

## 🧪 Step-by-Step Testing Guide

### Test 1: Verify System Health
```
1. Open http://localhost:8000/api/docs
2. Find "GET /health"
3. Click "Try it out" → "Execute"
4. Check: All database_files show "true"
```

### Test 2: Get Example Questions
```
1. Find "GET /api/v1/examples"
2. Click "Try it out" → "Execute"
3. Copy one of the example questions
```

### Test 3: Ask a Database Question
```
1. Find "POST /api/v1/ask"
2. Click "Try it out"
3. Paste this in the body:
{
  "question": "How many patients have heart disease?"
}
4. Click "Execute"
5. Verify you get a response with classification="database"
```

### Test 4: Ask a Web Search Question
```
1. Find "POST /api/v1/ask"
2. Click "Try it out"
3. Paste this in the body:
{
  "question": "What is diabetes?"
}
4. Click "Execute"
5. Verify you get a response with classification="web_search"
```

### Test 5: Classify a Question
```
1. Find "GET /api/v1/classify"
2. Click "Try it out"
3. In the question parameter, enter: "How many cancer patients?"
4. Click "Execute"
5. Should return classification="database"
```

---

## 📊 Response Status Codes

| Code | Meaning | Example |
|------|---------|---------|
| 200 | Success | Question answered successfully |
| 400 | Bad Request | Empty question submitted |
| 500 | Server Error | Database connection failed |

---

## 🔧 Testing with cURL (Alternative to Swagger)

### Health Check
```bash
curl -X GET "http://localhost:8000/health"
```

### Get Configuration
```bash
curl -X GET "http://localhost:8000/config"
```

### Ask a Question
```bash
curl -X POST "http://localhost:8000/api/v1/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "How many patients have heart disease?"
  }'
```

### Classify a Question
```bash
curl -X GET "http://localhost:8000/api/v1/classify?question=What%20is%20diabetes%3F"
```

### Get Examples
```bash
curl -X GET "http://localhost:8000/api/v1/examples"
```

### Get Status
```bash
curl -X GET "http://localhost:8000/api/v1/status"
```

---

## 🐛 Troubleshooting

### Issue: "Connection refused" 
**Solution:** Make sure Docker is running or Python server is started
```bash
# Check if Docker is running
docker ps

# Or check Python server
lsof -i :8000
```

### Issue: "Database files not found"
**Solution:** Create databases first
```bash
python src/db_creation/csv_to_db.py
```

### Issue: "Empty response" or "500 error"
**Solution:** Check logs
```bash
# Docker logs
docker-compose logs api

# Or Python logs
tail -f logs/app.log
```

### Issue: Web search tool not working
**Solution:** Ensure API keys are configured in `.env`
```bash
# Check .env file
cat .env
```

---

## ✅ Quick Checklist for Testing

- [ ] Server is running (Docker or Python)
- [ ] Can access http://localhost:8000/api/docs
- [ ] Health check returns 200 status
- [ ] Can see all 7 endpoints in Swagger
- [ ] Database files are available
- [ ] Can ask a database question
- [ ] Can ask a web search question
- [ ] Can classify a question
- [ ] Response includes classification and confidence
- [ ] Execution log shows tool usage

---

## 📝 Example Complete Flow

```
1. Start Server
   docker-compose up -d

2. Open Swagger
   http://localhost:8000/api/docs

3. Check Health
   GET /health → Status: "healthy" ✓

4. Get Examples
   GET /api/v1/examples → Copy a question

5. Ask Question
   POST /api/v1/ask 
   {"question": "How many heart disease patients?"}
   
6. View Response
   {
     "success": true,
     "classification": "database",
     "confidence": 0.92,
     "tools_used": ["heart_disease_tool"],
     "final_answer": "557 patients (54.3%)..."
   }

7. Try Another
   GET /api/v1/classify?question=What%20is%20diabetes?
   Returns: "web_search" classification
```

---

## 🎓 Key Concepts

**Classification Types:**
- **database** - Questions about patient statistics and data
- **web_search** - Questions about medical knowledge
- **hybrid** - Questions requiring both database and knowledge

**Response Fields:**
- `success` - Whether the request was successful
- `classification` - Type of question (database/web_search/hybrid)
- `confidence` - Confidence score (0.0-1.0)
- `tools_used` - Which tools were executed
- `final_answer` - The actual answer to the question
- `execution_log` - Step-by-step execution details

---

**Last Updated:** January 2026  
**API Version:** 1.0.0  
**Status:** Production Ready ✅

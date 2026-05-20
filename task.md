# research_agent/task.md

# Project Name: research_agent

---

# 1. Objective

Build an AI-powered Research Agent system using:

- Flask (Backend)
- ReactJS (Frontend)
- ChromaDB (Knowledge Base)
- LLM Integration
- Human-in-the-loop workflow
- Confidence scoring system
- Retry engine
- PDF/DOCX generation

The system should:

- Accept documents or manual text
- Analyze requirements
- Retrieve company knowledge from ChromaDB
- Detect technology stack
- Ask intelligent clarification questions
- Validate against company-supported tech stack
- Trigger human approval if required
- Generate questionnaire documents
- Export final documents in PDF and DOCX format

---

# 2. Input Module

## Features

- Upload:
  - PDF
  - DOCX
  - TXT
- Manual text input
- File validation
- File size validation

## Tasks

- Build upload APIs in Flask
- Create React drag-and-drop uploader
- Extract text from uploaded files
- Store uploaded metadata

## Suggested Libraries

### Backend

- PyPDF2
- pdfplumber
- python-docx
- werkzeug

---

# 3. Requirement Analysis Engine

## Features

Analyze uploaded content and identify:

- Business requirements
- Functional requirements
- Non-functional requirements
- Missing information
- Ambiguities
- Dependencies
- Technology stack

## Tasks

- Build requirement analyzer service
- Create structured JSON output
- Extract keywords and entities

## Output Example

```json
{
  "project_type": "Ecommerce Platform",
  "frontend": "React",
  "backend": "Node.js",
  "database": "PostgreSQL",
  "cloud": "AWS",
  "missing_information": [
    "Authentication strategy",
    "Payment gateway"
  ]
}
4. ChromaDB Knowledge Base Integration
Features

Store company-specific knowledge:

Supported technologies
Previous projects
Security standards
Internal workflows
Architecture standards
Development guidelines
Tasks
Setup ChromaDB
Create embedding pipeline
Implement semantic search
Store and retrieve documents
Retrieval Flow
User uploads document
Requirements extracted
Query ChromaDB
Retrieve:
Similar projects
Supported technologies
Standard questions
Generate intelligent questions
Suggested Libraries
chromadb
sentence-transformers
langchain

5. Dynamic Question Generation Agent
Features

Generate intelligent questions based on:

Missing information
Company standards
Tech stack gaps
Security concerns
Infrastructure requirements
Deployment requirements
Scalability concerns
Example
React Project

Ask:

State management preference?
SSR required?
Authentication method?
Component library?
AI Project

Ask:

GPU requirement?
Model hosting preference?
Dataset availability?
Vector DB requirement?
6. Tech Stack Validation
Features

Compare:

Customer tech stack
VS
Company-supported stack

Logic
Supported Stack
Continue automatically
Unsupported Stack
Trigger human approval workflow
7. Human-in-the-Loop Workflow
Trigger Conditions

Human approval required when:

Unsupported technology detected
Confidence score below threshold
Retry limit exceeded
Ambiguous requirements found
Sensitive/security-critical project found
Features
Approval dashboard
Approve/reject workflow
Reviewer comments
Manual editing capability
8. Confidence Scoring System
Features

Every AI response should contain:

Confidence score
Retry count
Validation reason
Rules
Confidence >= 0.9
Continue automatically
Confidence < 0.9
Retry analysis
Maximum Retry Limit
3 retries
Retry Failure
Send for human approval
Example
{
  "confidence_score": 0.82,
  "retry_count": 2,
  "status": "retrying"
}
9. Retry Engine
Features

Retries should improve results by:

Re-querying ChromaDB
Expanding context
Reframing prompts
Using fallback prompt templates
Tasks
Create retry manager
Maintain retry history
Store retry logs
10. Questionnaire Generation
Features

Generate structured questionnaire containing:

Business requirements
Technical requirements
Infrastructure requirements
Security requirements
Scalability requirements
Integration requirements
Compliance requirements
Missing clarifications
11. PDF & DOCX Generation
Features

Export questionnaire into:

PDF
DOCX
Tasks
PDF
Styled PDF generation
Headers/footers
Branding support
DOCX
Structured headings
Tables
Formatting support
Suggested Libraries
reportlab
python-docx
12. Research History & Logging
Features

Store:

Uploaded documents
AI responses
Retry attempts
Confidence scores
Human approvals
Generated questionnaires
Tasks
Create logging service
Create audit trail
Store historical research sessions
13. Authentication & Authorization
Roles
Admin
Manage KB
Review approvals
View analytics
Researcher
Upload requirements
Generate questions
Reviewer
Approve/reject workflows
Features
JWT Authentication
Role-based access
14. API Design
Upload API
POST /api/upload
Requirement Analysis
POST /api/analyze
Question Generation
POST /api/questions/generate
Confidence Validation
POST /api/confidence/check
Human Approval
POST /api/approval
Export PDF
GET /api/export/pdf/{id}
Export DOCX
GET /api/export/docx/{id}
15. AI Workflow Architecture
Workflow
User Input
   ↓
Document Extraction
   ↓
Requirement Analyzer
   ↓
ChromaDB Retrieval
   ↓
Tech Stack Validator
   ↓
Question Generator
   ↓
Confidence Scoring
   ↓
Retry Engine
   ↓
Human Approval (if needed)
   ↓
Questionnaire Generator
   ↓
PDF/DOCX Export
16. Project Structure
research_agent/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── routes/
│   │   │   └── controllers/
│   │   │
│   │   ├── agents/
│   │   │   ├── requirement_agent/
│   │   │   ├── question_agent/
│   │   │   ├── confidence_agent/
│   │   │   └── retry_agent/
│   │   │
│   │   ├── services/
│   │   │   ├── chromadb_service/
│   │   │   ├── extraction_service/
│   │   │   ├── approval_service/
│   │   │   ├── export_service/
│   │   │   └── validation_service/
│   │   │
│   │   ├── prompts/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── utils/
│   │   ├── config/
│   │   └── main.py
│   │
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── context/
│   │   ├── layouts/
│   │   └── utils/
│   │
│   ├── public/
│   └── package.json
│
├── chromadb/
│   ├── embeddings/
│   ├── collections/
│   └── ingestion/
│
├── docs/
│
├── tests/
│   ├── backend/
│   └── frontend/
│
├── scripts/
│
├── README.md
│
└── task.md
17. Database Design
users
id
name
email
role
password
created_at
research_sessions
id
user_id
document_name
status
confidence_score
retry_count
created_at
generated_questions
id
research_session_id
question
category
confidence
approvals
id
research_session_id
reviewer_id
status
comments
approved_at
18. Frontend Pages
Authentication
Login
Signup
Dashboard
Research history
Upload statistics
Approval statistics
Upload Page
Drag-and-drop upload
Manual text input
Analysis Page
Requirement analysis
Confidence score
Retry status
Questions Page
Generated questions
Editable questionnaire
Approval Page
Human approval workflow
Export Page
Download PDF
Download DOCX
19. Suggested Tech Stack
Frontend
ReactJS
TailwindCSS
Axios
React Query
Zustand/Redux
Backend
Flask
Flask-RESTX
SQLAlchemy
Celery
Redis
AI/ML
OpenAI / Claude / Ollama
LangChain
ChromaDB
Sentence Transformers
Database
PostgreSQL
20. Security Requirements
Features
JWT Authentication
Secure file uploads
Input sanitization
API validation
Rate limiting
Secure prompt handling
Audit logging
22. Development Phases
Phase 1
Project setup
Authentication
Upload module
Text extraction
Phase 2
Requirement analyzer
ChromaDB integration
Dynamic question generation
Phase 3
Confidence scoring
Retry engine
Human approval workflow
Phase 4
PDF/DOCX generation
Logging system
Dashboard
Phase 5
Optimization
Testing
Performance improvements
23. Testing Strategy
Backend Testing
Unit testing
API testing
Service testing
Frontend Testing
Component testing
Integration testing
E2E testing
AI Validation
Prompt testing
Hallucination testing
Confidence validation
24. Success Criteria

The project is considered successful if:

Requirements are extracted accurately
Questions are context-aware
ChromaDB retrieval improves output quality
Confidence scoring works properly
Retry engine improves weak responses
Human approval workflow triggers correctly
PDF export works correctly
DOCX export works correctly
Full workflow operates end-to-end successfully
System is scalable and maintainable
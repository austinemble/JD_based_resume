# Technical Specification - JD-Based Resume Editor

## 1. Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend (React)                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │  JD Input   │  │   Resume    │  │    Change Management    │  │
│  │  Component  │  │   Viewer    │  │       Component         │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Backend (FastAPI)                           │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │ JD Scraper  │  │   Resume    │  │     Change Engine       │  │
│  │   Service   │  │   Parser    │  │       Service           │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
│                                                                  │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │  Change Log │  │   Resume    │  │      AI Service         │  │
│  │    Store    │  │  Generator  │  │   (OpenAI/Local LLM)    │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Technology Stack

### 2.1 Backend
- **Framework**: FastAPI (Python 3.11+)
- **JD Scraping**: Playwright
- **DOCX Parsing**: python-docx
- **AI Integration**: OpenAI API / Local LLM
- **Testing**: pytest

### 2.2 Frontend
- **Framework**: React 18+ with TypeScript
- **Styling**: Tailwind CSS
- **State Management**: React Context + useReducer
- **HTTP Client**: Axios
- **Testing**: Jest + React Testing Library

### 2.3 Development Tools
- **Package Manager**: pip (backend), npm (frontend)
- **Linting**: ruff (Python), ESLint (TypeScript)
- **Formatting**: black (Python), Prettier (TypeScript)

---

## 3. Data Schemas

### 3.1 Job Description Schema
```json
{
  "id": "string (UUID)",
  "url": "string",
  "title": "string",
  "company": "string (optional)",
  "responsibilities": ["string"],
  "required_skills": ["string"],
  "preferred_skills": ["string"],
  "keywords": ["string"],
  "raw_text": "string",
  "extracted_at": "datetime"
}
```

### 3.2 Resume Schema
```json
{
  "id": "string (UUID)",
  "filename": "string",
  "sections": {
    "contact": {
      "name": "string",
      "email": "string (optional)",
      "phone": "string (optional)",
      "location": "string (optional)",
      "linkedin": "string (optional)"
    },
    "summary": "string",
    "experience": [
      {
        "id": "string (UUID)",
        "title": "string",
        "company": "string",
        "start_date": "string",
        "end_date": "string (optional)",
        "bullets": ["string"]
      }
    ],
    "skills": ["string"],
    "projects": [
      {
        "id": "string (UUID)",
        "name": "string",
        "description": "string",
        "technologies": ["string"],
        "bullets": ["string"]
      }
    ],
    "education": [
      {
        "id": "string (UUID)",
        "degree": "string",
        "institution": "string",
        "graduation_date": "string (optional)",
        "gpa": "string (optional)"
      }
    ],
    "certifications": ["string"]
  },
  "parsed_at": "datetime"
}
```

### 3.3 Change Object Schema
```json
{
  "id": "string (UUID)",
  "type": "add | modify | remove",
  "section": "string",
  "target_id": "string (UUID, optional)",
  "path": "string (JSON path)",
  "original_value": "any",
  "suggested_value": "any",
  "reason": "string",
  "jd_reference": "string (quote from JD)",
  "confidence": "number (0-1)",
  "status": "pending | accepted | rejected | reverted",
  "created_at": "datetime",
  "applied_at": "datetime (optional)"
}
```

### 3.4 Change Log Schema
```json
{
  "session_id": "string (UUID)",
  "resume_id": "string (UUID)",
  "jd_id": "string (UUID)",
  "changes": ["ChangeObject"],
  "created_at": "datetime",
  "last_modified": "datetime"
}
```

---

## 4. API Endpoints

### 4.1 Health Check
```
GET /api/health
Response: { "status": "healthy", "version": "string" }
```

### 4.2 Job Description
```
POST /api/jd/scrape
Body: { "url": "string" }
Response: JobDescription

GET /api/jd/{id}
Response: JobDescription
```

### 4.3 Resume
```
POST /api/resume/parse
Body: multipart/form-data (file)
Response: Resume

GET /api/resume/{id}
Response: Resume
```

### 4.4 Changes
```
POST /api/changes/generate
Body: { "resume_id": "string", "jd_id": "string" }
Response: { "changes": [ChangeObject] }

POST /api/changes/{id}/accept
Response: { "success": boolean, "resume": Resume }

POST /api/changes/{id}/reject
Response: { "success": boolean }

POST /api/changes/{id}/revert
Response: { "success": boolean, "resume": Resume }
```

### 4.5 Export
```
POST /api/resume/{id}/export
Body: { "format": "docx", "template": "string (optional)" }
Response: binary (DOCX file)
```

---

## 5. Directory Structure

```
jd-based-resume-editor/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── routes/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── health.py
│   │   │   │   ├── jd.py
│   │   │   │   ├── resume.py
│   │   │   │   ├── changes.py
│   │   │   │   └── export.py
│   │   │   └── dependencies.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── jd.py
│   │   │   ├── resume.py
│   │   │   └── change.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── jd_scraper.py
│   │   │   ├── resume_parser.py
│   │   │   ├── change_engine.py
│   │   │   ├── change_log.py
│   │   │   └── resume_generator.py
│   │   └── utils/
│   │       ├── __init__.py
│   │       └── helpers.py
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── test_health.py
│   │   ├── test_jd_scraper.py
│   │   ├── test_resume_parser.py
│   │   ├── test_change_engine.py
│   │   └── fixtures/
│   │       └── sample_resume.docx
│   ├── requirements.txt
│   └── pytest.ini
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── types/
│   │   ├── utils/
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── tsconfig.json
├── docs/
│   ├── FUNCTIONAL_SPECIFICATION.md
│   ├── TECHNICAL_SPECIFICATION.md
│   └── TASKS.md
└── README.md
```

---

## 6. Security Considerations

- No authentication required (per specification)
- Input validation on all endpoints
- URL validation for JD scraping (allowlist of domains)
- File type validation for resume upload
- Rate limiting on scraping endpoints
- Sanitize all AI-generated content

---

## 7. Error Handling

### 7.1 Standard Error Response
```json
{
  "error": {
    "code": "string",
    "message": "string",
    "details": "object (optional)"
  }
}
```

### 7.2 Error Codes
- `INVALID_URL`: URL format invalid or unsupported
- `SCRAPE_FAILED`: Could not scrape JD from URL
- `INVALID_FILE`: File is not a valid DOCX
- `PARSE_FAILED`: Could not parse resume
- `CHANGE_NOT_FOUND`: Change ID not found
- `CHANGE_ALREADY_APPLIED`: Change already accepted/rejected
- `AI_ERROR`: AI service error


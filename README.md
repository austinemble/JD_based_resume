# JD-Based Resume Editor

A web application that helps users tailor their resumes to specific job descriptions using AI-powered analysis and suggestions.

## Features

- **JD Analysis**: Paste a job posting URL to extract key requirements, skills, and keywords
- **Resume Parsing**: Upload your resume (DOCX format) for structured analysis
- **Gap Analysis**: AI-powered comparison between JD requirements and your resume
- **Smart Suggestions**: Get specific, actionable changes tied to job requirements
- **Change Tracking**: Every modification is tracked and can be reverted individually
- **Visual Diff**: See exactly what's being added, modified, or removed
- **Export**: Download your tailored resume as a DOCX file

## Tech Stack

### Backend

- Python 3.11+
- FastAPI
- Playwright (for JD scraping)
- python-docx (for resume parsing)
- OpenAI API (for AI-powered suggestions)

### Frontend

- React 18 with TypeScript
- Tailwind CSS
- Axios

## Getting Started

### Prerequisites

- Python 3.11 or higher
- Node.js 18 or higher
- npm or yarn

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
uvicorn app.main:app --reload
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

### Running Tests

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/routes/      # API endpoints
│   │   ├── models/          # Pydantic models
│   │   ├── services/        # Business logic
│   │   └── utils/           # Helper functions
│   └── tests/               # Backend tests
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── hooks/           # Custom hooks
│   │   ├── services/        # API services
│   │   └── types/           # TypeScript types
│   └── tests/               # Frontend tests
└── docs/                    # Documentation
```

## Documentation

- [Functional Specification](docs/FUNCTIONAL_SPECIFICATION.md)
- [Technical Specification](docs/TECHNICAL_SPECIFICATION.md)
- [Tasks](docs/TASKS.md)

## Key Principles

1. **No Content Fabrication**: The system only reorganizes and optimizes existing resume content
2. **Full Transparency**: Every change shows its reason tied to the JD
3. **Reversibility**: Any change can be reverted without side effects
4. **User Control**: No automatic changes without user approval

## License

MIT

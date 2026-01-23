# Functional Specification - JD-Based Resume Editor

## 1. Overview

The JD-Based Resume Editor is a web application that helps users tailor their resumes to specific job descriptions. The system analyzes job postings, compares them against the user's resume, and suggests targeted modifications to improve job-resume alignment.

---

## 2. Core Features

### 2.1 Job Description Input

- **Input Method**: URL only (LinkedIn, Indeed, or similar job sites)
- **Processing**:
  - Fetch page content via headless browser
  - Extract relevant information:
    - Job title/Role
    - Responsibilities
    - Required skills
    - Preferred skills
    - Keywords
  - Ignore irrelevant content (ads, navigation, UI elements)
- **Output**: Structured JSON object

### 2.2 Resume Input

- **Input Method**: DOCX file upload only
- **Processing**:
  - Parse DOCX structure
  - Extract sections:
    - Contact Information
    - Summary/Objective
    - Experience
    - Skills
    - Projects
    - Education
    - Certifications
  - Preserve formatting metadata
- **Output**: Structured JSON object

### 2.3 Gap Analysis

- Compare JD requirements against resume content
- Identify:
  - Missing skills
  - Weak keyword alignment
  - Experience gaps
  - Optimization opportunities

### 2.4 Change Suggestions

- Generate explicit change objects containing:
  - Change type (Add/Modify/Remove)
  - Target section
  - Original content
  - Suggested content
  - Reason (tied to JD)
  - Confidence score

### 2.5 Change Application

- User can:
  - Accept individual changes
  - Reject individual changes
  - Modify suggested changes
  - Revert applied changes
- All changes are tracked in a change log

### 2.6 Resume Export

- Export modified resume as DOCX
- Options:
  - Edit original resume
  - Generate new resume from template

---

## 3. User Interface

### 3.1 Main Layout

- **Left Panel**: JD URL input and extracted information
- **Center Panel**: Resume preview with diff highlighting
- **Right Panel**: Change suggestions list

### 3.2 Visual Indicators

- **Green highlight**: Added content
- **Red highlight**: Removed content
- **Yellow highlight**: Modified content
- **Hover**: Shows change reason

### 3.3 Controls

- URL input field with "Analyze" button
- File upload for DOCX
- Per-change accept/reject/revert buttons
- Export button with format options

---

## 4. Constraints

### 4.1 Prohibited Features

- No user authentication
- No user accounts
- No data persistence beyond session
- No content fabrication

### 4.2 Data Integrity

- Original resume content must be preserved
- No automatic changes without user visibility
- All modifications must be reversible

---

## 5. Non-Functional Requirements

### 5.1 Performance

- JD scraping: < 10 seconds
- Resume parsing: < 5 seconds
- Change generation: < 15 seconds

### 5.2 Compatibility

- Modern browsers (Chrome, Firefox, Edge, Safari)
- DOCX files from Microsoft Word, Google Docs, LibreOffice

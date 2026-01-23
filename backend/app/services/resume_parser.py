"""Resume parsing service using python-docx."""

import re
from io import BytesIO
from typing import Optional
from uuid import uuid4

from docx import Document
from docx.document import Document as DocxDocument
from docx.text.paragraph import Paragraph

from app.models.resume import (
    Resume,
    ResumeSection,
    ContactInfo,
    Experience,
    Project,
    Education,
)


class ResumeParserError(Exception):
    """Custom exception for resume parsing errors."""
    pass


class InvalidFileError(ResumeParserError):
    """Raised when file is not a valid DOCX."""
    pass


class ParseFailedError(ResumeParserError):
    """Raised when parsing fails."""
    pass


# Section header patterns
SECTION_PATTERNS = {
    'summary': [
        r'^(?:professional\s+)?summary',
        r'^(?:career\s+)?objective',
        r'^profile',
        r'^about\s*(?:me)?',
    ],
    'experience': [
        r'^(?:work\s+)?experience',
        r'^employment(?:\s+history)?',
        r'^work\s+history',
        r'^professional\s+experience',
    ],
    'education': [
        r'^education',
        r'^academic(?:\s+background)?',
        r'^qualifications',
    ],
    'skills': [
        r'^(?:technical\s+)?skills',
        r'^competenc(?:ies|e)',
        r'^expertise',
        r'^technologies',
    ],
    'projects': [
        r'^projects',
        r'^personal\s+projects',
        r'^portfolio',
    ],
    'certifications': [
        r'^certifications?',
        r'^licenses?(?:\s+(?:and|&)\s+certifications?)?',
        r'^credentials',
    ],
}


def detect_section(text: str) -> Optional[str]:
    """
    Detect which section a heading belongs to.
    
    Args:
        text: The heading text
        
    Returns:
        Section name or None if not recognized
    """
    text_clean = text.strip().lower()
    
    for section, patterns in SECTION_PATTERNS.items():
        for pattern in patterns:
            if re.match(pattern, text_clean, re.IGNORECASE):
                return section
    
    return None


def is_heading(paragraph: Paragraph) -> bool:
    """
    Determine if a paragraph is likely a section heading.
    
    Args:
        paragraph: The paragraph to check
        
    Returns:
        True if likely a heading
    """
    text = paragraph.text.strip()
    
    if not text or len(text) > 50:
        return False
    
    # Check if it's a heading style
    if paragraph.style and paragraph.style.name:
        style_name = paragraph.style.name.lower()
        if 'heading' in style_name or 'title' in style_name:
            return True
    
    # Check if it's bold and short
    if paragraph.runs:
        all_bold = all(run.bold for run in paragraph.runs if run.text.strip())
        if all_bold and len(text) < 30:
            return True
    
    # Check if it's all caps
    if text.isupper() and len(text) < 30:
        return True
    
    return False


def extract_contact_info(paragraphs: list[str]) -> ContactInfo:
    """
    Extract contact information from the beginning of the resume.
    
    Args:
        paragraphs: List of paragraph texts
        
    Returns:
        ContactInfo object
    """
    name = ""
    email = None
    phone = None
    location = None
    linkedin = None
    
    # First non-empty line is usually the name
    for para in paragraphs[:5]:
        text = para.strip()
        if text and not any(char in text for char in ['@', '(', ')', '-', '/']):
            # Likely a name
            if not name and len(text) < 50:
                name = text
                continue
        
        # Email pattern
        email_match = re.search(r'[\w.+-]+@[\w-]+\.[\w.-]+', text)
        if email_match and not email:
            email = email_match.group()
        
        # Phone pattern
        phone_match = re.search(r'[\+]?[(]?[0-9]{1,3}[)]?[-\s\.]?[(]?[0-9]{1,4}[)]?[-\s\.]?[0-9]{1,4}[-\s\.]?[0-9]{1,9}', text)
        if phone_match and not phone:
            phone = phone_match.group()
        
        # LinkedIn pattern
        linkedin_match = re.search(r'(?:linkedin\.com/in/|linkedin:?\s*)([a-zA-Z0-9_-]+)', text, re.IGNORECASE)
        if linkedin_match and not linkedin:
            linkedin = f"linkedin.com/in/{linkedin_match.group(1)}"
        
        # Location pattern (City, State or City, Country)
        location_match = re.search(r'([A-Z][a-zA-Z\s]+),\s*([A-Z]{2}|[A-Z][a-zA-Z]+)', text)
        if location_match and not location:
            location = location_match.group()
    
    return ContactInfo(
        name=name or "Unknown",
        email=email,
        phone=phone,
        location=location,
        linkedin=linkedin
    )


def parse_experience_entry(lines: list[str]) -> Optional[Experience]:
    """
    Parse a single experience entry from lines of text.
    
    Args:
        lines: Lines belonging to this experience entry
        
    Returns:
        Experience object or None if parsing fails
    """
    if not lines:
        return None
    
    title = ""
    company = ""
    start_date = ""
    end_date = None
    bullets = []
    
    # First line usually contains title and/or company
    first_line = lines[0].strip()
    
    # Try to extract title and company
    # Common patterns: "Title at Company" or "Title | Company" or "Title - Company"
    title_company_match = re.match(r'^([^|@\-–]+?)\s*(?:at|@|\||–|-)\s*(.+)$', first_line)
    if title_company_match:
        title = title_company_match.group(1).strip()
        company = title_company_match.group(2).strip()
    else:
        title = first_line
    
    # Look for dates in first few lines
    for line in lines[:3]:
        date_match = re.search(
            r'((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s*\d{4}|\d{1,2}/\d{4}|\d{4})'
            r'\s*(?:–|-|to)\s*'
            r'((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s*\d{4}|\d{1,2}/\d{4}|\d{4}|[Pp]resent|[Cc]urrent)',
            line
        )
        if date_match:
            start_date = date_match.group(1)
            end_date = date_match.group(2)
            # Clean up the line from dates
            if not company:
                company_line = re.sub(date_match.group(), '', line).strip(' |-–')
                if company_line:
                    company = company_line
            break
    
    # Remaining lines are usually bullet points
    for line in lines[1:]:
        line = line.strip()
        # Skip date lines
        if re.search(r'\d{4}', line) and len(line) < 30:
            continue
        # Skip company line if we haven't parsed it
        if line == company:
            continue
        # Remove bullet markers
        line = re.sub(r'^[\•\-\*\▪\◦\›]\s*', '', line)
        if line and len(line) > 10:
            bullets.append(line)
    
    if not title or title == "Unknown":
        return None
    
    return Experience(
        id=uuid4(),
        title=title,
        company=company or "Unknown Company",
        start_date=start_date or "Unknown",
        end_date=end_date,
        bullets=bullets[:10]  # Limit bullets
    )


def parse_education_entry(lines: list[str]) -> Optional[Education]:
    """
    Parse a single education entry from lines of text.
    
    Args:
        lines: Lines belonging to this education entry
        
    Returns:
        Education object or None if parsing fails
    """
    if not lines:
        return None
    
    degree = ""
    institution = ""
    graduation_date = None
    gpa = None
    
    for line in lines:
        line = line.strip()
        
        # Look for degree patterns
        degree_patterns = [
            r'((?:Bachelor|Master|Doctor|Ph\.?D|B\.?S\.?|M\.?S\.?|B\.?A\.?|M\.?A\.?|MBA|Associate)[^,\n]*)',
        ]
        for pattern in degree_patterns:
            match = re.search(pattern, line, re.IGNORECASE)
            if match and not degree:
                degree = match.group(1).strip()
        
        # Look for institution (usually has University, College, Institute)
        if re.search(r'(?:University|College|Institute|School)', line, re.IGNORECASE):
            if not institution:
                institution = line
        
        # Look for graduation date
        date_match = re.search(r'((?:19|20)\d{2})', line)
        if date_match and not graduation_date:
            graduation_date = date_match.group(1)
        
        # Look for GPA
        gpa_match = re.search(r'GPA[:\s]*([0-4]\.\d{1,2})', line, re.IGNORECASE)
        if gpa_match and not gpa:
            gpa = gpa_match.group(1)
    
    if not degree and not institution:
        # Use first line as degree
        if lines:
            degree = lines[0].strip()
    
    if not degree:
        return None
    
    return Education(
        id=uuid4(),
        degree=degree,
        institution=institution or "Unknown Institution",
        graduation_date=graduation_date,
        gpa=gpa
    )


def parse_project_entry(lines: list[str]) -> Optional[Project]:
    """
    Parse a single project entry from lines of text.
    
    Args:
        lines: Lines belonging to this project entry
        
    Returns:
        Project object or None if parsing fails
    """
    if not lines:
        return None
    
    name = lines[0].strip()
    # Remove bullet markers from name
    name = re.sub(r'^[\•\-\*\▪\◦\›]\s*', '', name)
    
    description = ""
    technologies = []
    bullets = []
    
    for line in lines[1:]:
        line = line.strip()
        line = re.sub(r'^[\•\-\*\▪\◦\›]\s*', '', line)
        
        if not line:
            continue
        
        # Check for technologies line
        tech_match = re.search(r'(?:Technologies?|Tech\s*Stack|Built\s+with)[:\s]*(.+)', line, re.IGNORECASE)
        if tech_match:
            tech_str = tech_match.group(1)
            technologies = [t.strip() for t in re.split(r'[,|]', tech_str) if t.strip()]
            continue
        
        # First substantial line after name is usually description
        if not description and len(line) > 20:
            description = line
        else:
            bullets.append(line)
    
    if not name:
        return None
    
    return Project(
        id=uuid4(),
        name=name,
        description=description,
        technologies=technologies[:10],
        bullets=bullets[:5]
    )


def extract_skills(paragraphs: list[str]) -> list[str]:
    """
    Extract skills from skills section paragraphs.
    
    Args:
        paragraphs: Paragraphs from skills section
        
    Returns:
        List of skills
    """
    skills = []
    
    for para in paragraphs:
        # Split by common delimiters
        items = re.split(r'[,•\-\*\|\n]', para)
        for item in items:
            skill = item.strip()
            # Filter out empty or too long items
            if skill and 2 < len(skill) < 50:
                # Skip if it looks like a sentence
                if skill.count(' ') < 5:
                    skills.append(skill)
    
    return list(set(skills))[:50]  # Remove duplicates and limit


def extract_certifications(paragraphs: list[str]) -> list[str]:
    """
    Extract certifications from certifications section paragraphs.
    
    Args:
        paragraphs: Paragraphs from certifications section
        
    Returns:
        List of certifications
    """
    certs = []
    
    for para in paragraphs:
        lines = para.split('\n')
        for line in lines:
            line = line.strip()
            line = re.sub(r'^[\•\-\*\▪\◦\›]\s*', '', line)
            if line and len(line) > 5:
                certs.append(line)
    
    return certs[:20]  # Limit


class ResumeParserService:
    """Service for parsing resume DOCX files."""
    
    def parse(self, file_content: bytes, filename: str) -> Resume:
        """
        Parse a DOCX file into structured Resume data.
        
        Args:
            file_content: The DOCX file content as bytes
            filename: The original filename
            
        Returns:
            Structured Resume object
            
        Raises:
            InvalidFileError: If file is not a valid DOCX
            ParseFailedError: If parsing fails
        """
        try:
            doc: DocxDocument = Document(BytesIO(file_content))
        except Exception as e:
            raise InvalidFileError(f"Could not read DOCX file: {str(e)}")
        
        try:
            return self._parse_document(doc, filename)
        except InvalidFileError:
            raise
        except Exception as e:
            raise ParseFailedError(f"Failed to parse resume: {str(e)}")
    
    def _parse_document(self, doc: DocxDocument, filename: str) -> Resume:
        """Parse the document content."""
        # Extract all paragraphs
        paragraphs = [p for p in doc.paragraphs]
        
        # Organize content by sections
        sections: dict[str, list[str]] = {
            'header': [],
            'summary': [],
            'experience': [],
            'education': [],
            'skills': [],
            'projects': [],
            'certifications': [],
        }
        
        current_section = 'header'
        
        for para in paragraphs:
            text = para.text.strip()
            if not text:
                continue
            
            # Check if this is a section heading
            if is_heading(para):
                detected = detect_section(text)
                if detected:
                    current_section = detected
                    continue
            
            sections[current_section].append(text)
        
        # Extract contact info from header
        contact = extract_contact_info(sections['header'])
        
        # Extract summary
        summary = ' '.join(sections['summary'])[:2000]
        
        # Parse experience entries
        experiences = self._parse_experience_section(sections['experience'])
        
        # Parse education entries
        education = self._parse_education_section(sections['education'])
        
        # Extract skills
        skills = extract_skills(sections['skills'])
        
        # Parse projects
        projects = self._parse_projects_section(sections['projects'])
        
        # Extract certifications
        certifications = extract_certifications(sections['certifications'])
        
        return Resume(
            id=uuid4(),
            filename=filename,
            sections=ResumeSection(
                contact=contact,
                summary=summary,
                experience=experiences,
                skills=skills,
                projects=projects,
                education=education,
                certifications=certifications
            )
        )
    
    def _parse_experience_section(self, paragraphs: list[str]) -> list[Experience]:
        """Parse experience section into Experience objects."""
        experiences = []
        current_entry_lines: list[str] = []
        
        for para in paragraphs:
            # Check if this looks like a new entry (has a job title pattern)
            is_new_entry = bool(
                re.search(r'(?:at|@|\||–|-)\s*.+$', para) or
                (re.search(r'(?:Engineer|Developer|Manager|Director|Lead|Analyst|Designer|Specialist|Consultant)', para, re.IGNORECASE) and
                 not para.startswith(('•', '-', '*', '▪', '◦', '›')))
            )
            
            if is_new_entry and current_entry_lines:
                # Parse previous entry
                exp = parse_experience_entry(current_entry_lines)
                if exp:
                    experiences.append(exp)
                current_entry_lines = [para]
            else:
                current_entry_lines.append(para)
        
        # Parse last entry
        if current_entry_lines:
            exp = parse_experience_entry(current_entry_lines)
            if exp:
                experiences.append(exp)
        
        return experiences[:10]  # Limit to 10 experiences
    
    def _parse_education_section(self, paragraphs: list[str]) -> list[Education]:
        """Parse education section into Education objects."""
        education = []
        current_entry_lines: list[str] = []
        
        for para in paragraphs:
            # Check if this looks like a new entry
            is_new_entry = bool(
                re.search(r'(?:University|College|Institute|School|Bachelor|Master|Ph\.?D|B\.?S\.?|M\.?S\.?)', para, re.IGNORECASE) and
                not para.startswith(('•', '-', '*', '▪', '◦', '›'))
            )
            
            if is_new_entry and current_entry_lines:
                edu = parse_education_entry(current_entry_lines)
                if edu:
                    education.append(edu)
                current_entry_lines = [para]
            else:
                current_entry_lines.append(para)
        
        if current_entry_lines:
            edu = parse_education_entry(current_entry_lines)
            if edu:
                education.append(edu)
        
        return education[:5]  # Limit to 5 education entries
    
    def _parse_projects_section(self, paragraphs: list[str]) -> list[Project]:
        """Parse projects section into Project objects."""
        projects = []
        current_entry_lines: list[str] = []
        
        for para in paragraphs:
            # Check if this looks like a new project (usually starts with project name)
            is_new_entry = bool(
                not para.startswith(('•', '-', '*', '▪', '◦', '›', ' ')) and
                len(para) < 100 and
                current_entry_lines
            )
            
            if is_new_entry:
                proj = parse_project_entry(current_entry_lines)
                if proj:
                    projects.append(proj)
                current_entry_lines = [para]
            else:
                current_entry_lines.append(para)
        
        if current_entry_lines:
            proj = parse_project_entry(current_entry_lines)
            if proj:
                projects.append(proj)
        
        return projects[:10]  # Limit to 10 projects


# Singleton instance
_parser_service: Optional[ResumeParserService] = None


def get_resume_parser() -> ResumeParserService:
    """Get or create resume parser service instance."""
    global _parser_service
    if _parser_service is None:
        _parser_service = ResumeParserService()
    return _parser_service

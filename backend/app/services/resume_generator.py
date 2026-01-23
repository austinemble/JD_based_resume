"""Resume generation service for DOCX export."""

from io import BytesIO
from typing import Optional

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE

from app.models.resume import Resume


class ResumeGeneratorError(Exception):
    """Custom exception for resume generation errors."""
    pass


def add_heading_style(doc: Document, name: str, font_size: int, bold: bool = True, color: RGBColor = None):
    """Add a custom heading style to the document."""
    styles = doc.styles
    try:
        style = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    except ValueError:
        # Style already exists
        style = styles[name]
    
    font = style.font
    font.size = Pt(font_size)
    font.bold = bold
    if color:
        font.color.rgb = color
    
    return style


class ResumeGeneratorService:
    """Service for generating DOCX resumes."""
    
    def generate(self, resume: Resume, template: Optional[str] = None) -> bytes:
        """
        Generate a DOCX file from resume data.
        
        Args:
            resume: The resume data to export
            template: Optional template name (for future use)
            
        Returns:
            DOCX file content as bytes
            
        Raises:
            ResumeGeneratorError: If generation fails
        """
        try:
            doc = Document()
            
            # Set document margins
            sections = doc.sections
            for section in sections:
                section.top_margin = Inches(0.75)
                section.bottom_margin = Inches(0.75)
                section.left_margin = Inches(0.75)
                section.right_margin = Inches(0.75)
            
            # Generate content
            self._add_contact_section(doc, resume)
            self._add_summary_section(doc, resume)
            self._add_experience_section(doc, resume)
            self._add_skills_section(doc, resume)
            self._add_projects_section(doc, resume)
            self._add_education_section(doc, resume)
            self._add_certifications_section(doc, resume)
            
            # Save to bytes
            buffer = BytesIO()
            doc.save(buffer)
            buffer.seek(0)
            return buffer.read()
            
        except Exception as e:
            raise ResumeGeneratorError(f"Failed to generate resume: {str(e)}")
    
    def _add_contact_section(self, doc: Document, resume: Resume):
        """Add contact information header."""
        contact = resume.sections.contact
        
        # Name
        name_para = doc.add_paragraph()
        name_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        name_run = name_para.add_run(contact.name)
        name_run.bold = True
        name_run.font.size = Pt(18)
        
        # Contact details
        contact_parts = []
        if contact.email:
            contact_parts.append(contact.email)
        if contact.phone:
            contact_parts.append(contact.phone)
        if contact.location:
            contact_parts.append(contact.location)
        
        if contact_parts:
            contact_para = doc.add_paragraph()
            contact_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            contact_run = contact_para.add_run(" | ".join(contact_parts))
            contact_run.font.size = Pt(10)
            contact_run.font.color.rgb = RGBColor(100, 100, 100)
        
        if contact.linkedin:
            linkedin_para = doc.add_paragraph()
            linkedin_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            linkedin_run = linkedin_para.add_run(contact.linkedin)
            linkedin_run.font.size = Pt(10)
            linkedin_run.font.color.rgb = RGBColor(0, 119, 181)  # LinkedIn blue
        
        # Add spacing
        doc.add_paragraph()
    
    def _add_section_heading(self, doc: Document, title: str):
        """Add a section heading with underline."""
        heading_para = doc.add_paragraph()
        heading_run = heading_para.add_run(title.upper())
        heading_run.bold = True
        heading_run.font.size = Pt(11)
        heading_run.font.color.rgb = RGBColor(0, 51, 102)  # Dark blue
        
        # Add a border/line under the heading
        heading_para.paragraph_format.space_after = Pt(6)
    
    def _add_summary_section(self, doc: Document, resume: Resume):
        """Add summary/objective section."""
        if not resume.sections.summary:
            return
        
        self._add_section_heading(doc, "Professional Summary")
        
        summary_para = doc.add_paragraph()
        summary_run = summary_para.add_run(resume.sections.summary)
        summary_run.font.size = Pt(10)
        summary_para.paragraph_format.space_after = Pt(12)
    
    def _add_experience_section(self, doc: Document, resume: Resume):
        """Add work experience section."""
        if not resume.sections.experience:
            return
        
        self._add_section_heading(doc, "Professional Experience")
        
        for exp in resume.sections.experience:
            # Title and dates
            title_para = doc.add_paragraph()
            title_run = title_para.add_run(exp.title)
            title_run.bold = True
            title_run.font.size = Pt(11)
            
            # Add date on the same line (right-aligned would require table, so we use dash)
            date_str = f" — {exp.start_date} to {exp.end_date or 'Present'}"
            date_run = title_para.add_run(date_str)
            date_run.font.size = Pt(10)
            date_run.font.color.rgb = RGBColor(100, 100, 100)
            
            # Company
            company_para = doc.add_paragraph()
            company_run = company_para.add_run(exp.company)
            company_run.font.size = Pt(10)
            company_run.italic = True
            company_para.paragraph_format.space_after = Pt(4)
            
            # Bullets
            for bullet in exp.bullets:
                bullet_para = doc.add_paragraph(style='List Bullet')
                bullet_run = bullet_para.add_run(bullet)
                bullet_run.font.size = Pt(10)
            
            # Spacing after each experience
            doc.add_paragraph().paragraph_format.space_after = Pt(8)
    
    def _add_skills_section(self, doc: Document, resume: Resume):
        """Add skills section."""
        if not resume.sections.skills:
            return
        
        self._add_section_heading(doc, "Technical Skills")
        
        skills_para = doc.add_paragraph()
        skills_text = " • ".join(resume.sections.skills)
        skills_run = skills_para.add_run(skills_text)
        skills_run.font.size = Pt(10)
        skills_para.paragraph_format.space_after = Pt(12)
    
    def _add_projects_section(self, doc: Document, resume: Resume):
        """Add projects section."""
        if not resume.sections.projects:
            return
        
        self._add_section_heading(doc, "Projects")
        
        for project in resume.sections.projects:
            # Project name
            name_para = doc.add_paragraph()
            name_run = name_para.add_run(project.name)
            name_run.bold = True
            name_run.font.size = Pt(11)
            
            # Description
            if project.description:
                desc_para = doc.add_paragraph()
                desc_run = desc_para.add_run(project.description)
                desc_run.font.size = Pt(10)
            
            # Technologies
            if project.technologies:
                tech_para = doc.add_paragraph()
                tech_run = tech_para.add_run(f"Technologies: {', '.join(project.technologies)}")
                tech_run.font.size = Pt(9)
                tech_run.italic = True
                tech_run.font.color.rgb = RGBColor(100, 100, 100)
            
            # Bullets
            for bullet in project.bullets:
                bullet_para = doc.add_paragraph(style='List Bullet')
                bullet_run = bullet_para.add_run(bullet)
                bullet_run.font.size = Pt(10)
            
            doc.add_paragraph().paragraph_format.space_after = Pt(6)
    
    def _add_education_section(self, doc: Document, resume: Resume):
        """Add education section."""
        if not resume.sections.education:
            return
        
        self._add_section_heading(doc, "Education")
        
        for edu in resume.sections.education:
            # Degree
            degree_para = doc.add_paragraph()
            degree_run = degree_para.add_run(edu.degree)
            degree_run.bold = True
            degree_run.font.size = Pt(11)
            
            # Date if available
            if edu.graduation_date:
                date_run = degree_para.add_run(f" — {edu.graduation_date}")
                date_run.font.size = Pt(10)
                date_run.font.color.rgb = RGBColor(100, 100, 100)
            
            # Institution
            inst_para = doc.add_paragraph()
            inst_run = inst_para.add_run(edu.institution)
            inst_run.font.size = Pt(10)
            inst_run.italic = True
            
            # GPA if available
            if edu.gpa:
                gpa_run = inst_para.add_run(f" • GPA: {edu.gpa}")
                gpa_run.font.size = Pt(10)
            
            inst_para.paragraph_format.space_after = Pt(8)
    
    def _add_certifications_section(self, doc: Document, resume: Resume):
        """Add certifications section."""
        if not resume.sections.certifications:
            return
        
        self._add_section_heading(doc, "Certifications")
        
        for cert in resume.sections.certifications:
            cert_para = doc.add_paragraph(style='List Bullet')
            cert_run = cert_para.add_run(cert)
            cert_run.font.size = Pt(10)


# Singleton instance
_generator_service: Optional[ResumeGeneratorService] = None


def get_resume_generator() -> ResumeGeneratorService:
    """Get or create resume generator service instance."""
    global _generator_service
    if _generator_service is None:
        _generator_service = ResumeGeneratorService()
    return _generator_service

"""AI Service for generating resume change suggestions."""

import json
from typing import Optional
from uuid import uuid4

from openai import AsyncOpenAI

from app.config import settings
from app.models.jd import JobDescription
from app.models.resume import Resume
from app.models.change import ChangeObject, ChangeType


class AIServiceError(Exception):
    """Custom exception for AI service errors."""
    pass


# System prompt for change generation
CHANGE_GENERATION_PROMPT = """You are an expert resume consultant. Your task is to analyze a job description and a resume, then suggest specific, actionable changes to improve the resume's alignment with the job requirements.

RULES:
1. Only suggest changes that improve alignment with the job description
2. NEVER fabricate experience, skills, or achievements
3. Only reorganize, rephrase, or highlight EXISTING content from the resume
4. Each change must have a clear reason tied to the job description
5. Include the specific JD requirement that supports each change
6. Prioritize changes by impact (high confidence first)

CHANGE TYPES:
- "add": Add a skill or keyword that exists in the resume but is not prominently featured
- "modify": Rephrase existing content to better match JD terminology
- "remove": Remove irrelevant content that may distract from key qualifications

OUTPUT FORMAT:
Return a JSON array of change objects with this structure:
{
  "changes": [
    {
      "type": "add|modify|remove",
      "section": "summary|experience|skills|projects|education",
      "target_index": 0,  // Index within the section (for experience/education/projects)
      "field": "summary|bullets|skills|title",  // Specific field to change
      "field_index": 0,  // Index within field array (for bullets)
      "original_value": "original text or null for add",
      "suggested_value": "new text or null for remove",
      "reason": "Clear explanation of why this change improves alignment",
      "jd_reference": "Quote from JD that supports this change",
      "confidence": 0.85  // 0.0 to 1.0
    }
  ]
}

IMPORTANT: Only return valid JSON. No markdown, no explanations outside the JSON."""


def build_analysis_prompt(jd: JobDescription, resume: Resume) -> str:
    """Build the prompt for AI analysis."""
    jd_text = f"""
JOB DESCRIPTION:
Title: {jd.title}
Company: {jd.company or 'Not specified'}

Responsibilities:
{chr(10).join(f'- {r}' for r in jd.responsibilities) if jd.responsibilities else 'Not specified'}

Required Skills:
{chr(10).join(f'- {s}' for s in jd.required_skills) if jd.required_skills else 'Not specified'}

Preferred Skills:
{chr(10).join(f'- {s}' for s in jd.preferred_skills) if jd.preferred_skills else 'Not specified'}

Keywords:
{', '.join(jd.keywords) if jd.keywords else 'Not specified'}
"""

    resume_text = f"""
RESUME:
Name: {resume.sections.contact.name}

Summary:
{resume.sections.summary or 'Not provided'}

Experience:
"""
    for i, exp in enumerate(resume.sections.experience):
        resume_text += f"""
[{i}] {exp.title} at {exp.company} ({exp.start_date} - {exp.end_date or 'Present'})
Bullets:
{chr(10).join(f'  [{j}] {b}' for j, b in enumerate(exp.bullets))}
"""

    resume_text += f"""
Skills:
{', '.join(resume.sections.skills) if resume.sections.skills else 'Not provided'}

Projects:
"""
    for i, proj in enumerate(resume.sections.projects):
        resume_text += f"""
[{i}] {proj.name}: {proj.description}
Technologies: {', '.join(proj.technologies)}
"""

    resume_text += f"""
Education:
"""
    for i, edu in enumerate(resume.sections.education):
        resume_text += f"""
[{i}] {edu.degree} - {edu.institution} ({edu.graduation_date or 'N/A'})
"""

    resume_text += f"""
Certifications:
{chr(10).join(f'- {c}' for c in resume.sections.certifications) if resume.sections.certifications else 'None'}
"""

    return f"{jd_text}\n\n{resume_text}\n\nAnalyze the resume against the job description and suggest improvements."


def parse_ai_response(response_text: str, resume: Resume, jd: JobDescription) -> list[ChangeObject]:
    """Parse AI response into ChangeObject list."""
    try:
        # Try to extract JSON from response
        response_text = response_text.strip()
        
        # Handle markdown code blocks
        if response_text.startswith('```'):
            lines = response_text.split('\n')
            json_lines = []
            in_json = False
            for line in lines:
                if line.startswith('```') and not in_json:
                    in_json = True
                    continue
                elif line.startswith('```') and in_json:
                    break
                elif in_json:
                    json_lines.append(line)
            response_text = '\n'.join(json_lines)
        
        data = json.loads(response_text)
        changes_data = data.get('changes', [])
        
        changes = []
        for change_data in changes_data:
            try:
                change_type = ChangeType(change_data.get('type', 'modify'))
                section = change_data.get('section', 'summary')
                
                # Build path based on section and indices
                path = f"sections.{section}"
                target_index = change_data.get('target_index')
                field = change_data.get('field')
                field_index = change_data.get('field_index')
                
                if target_index is not None:
                    path += f"[{target_index}]"
                if field:
                    path += f".{field}"
                if field_index is not None:
                    path += f"[{field_index}]"
                
                # Get target_id if applicable
                target_id = None
                if section == 'experience' and target_index is not None:
                    if target_index < len(resume.sections.experience):
                        target_id = resume.sections.experience[target_index].id
                elif section == 'projects' and target_index is not None:
                    if target_index < len(resume.sections.projects):
                        target_id = resume.sections.projects[target_index].id
                elif section == 'education' and target_index is not None:
                    if target_index < len(resume.sections.education):
                        target_id = resume.sections.education[target_index].id
                
                change = ChangeObject(
                    id=uuid4(),
                    type=change_type,
                    section=section,
                    target_id=target_id,
                    path=path,
                    original_value=change_data.get('original_value'),
                    suggested_value=change_data.get('suggested_value'),
                    reason=change_data.get('reason', 'Improves alignment with job description'),
                    jd_reference=change_data.get('jd_reference', ''),
                    confidence=float(change_data.get('confidence', 0.7))
                )
                changes.append(change)
            except Exception:
                # Skip malformed change entries
                continue
        
        return changes
    except json.JSONDecodeError as e:
        raise AIServiceError(f"Failed to parse AI response as JSON: {str(e)}")


class AIService:
    """Service for AI-powered resume analysis and suggestions."""
    
    def __init__(self):
        self._client: Optional[AsyncOpenAI] = None
    
    def _get_client(self) -> AsyncOpenAI:
        """Get or create OpenAI client."""
        if self._client is None:
            if not settings.openai_api_key:
                raise AIServiceError(
                    "OpenAI API key not configured. "
                    "Set OPENAI_API_KEY environment variable."
                )
            self._client = AsyncOpenAI(api_key=settings.openai_api_key)
        return self._client
    
    async def generate_changes(
        self,
        jd: JobDescription,
        resume: Resume,
        max_changes: int = 10
    ) -> list[ChangeObject]:
        """
        Generate suggested changes based on JD and resume comparison.
        
        Args:
            jd: The job description
            resume: The resume to analyze
            max_changes: Maximum number of changes to suggest
            
        Returns:
            List of ChangeObject suggestions
            
        Raises:
            AIServiceError: If AI generation fails
        """
        try:
            client = self._get_client()
            
            prompt = build_analysis_prompt(jd, resume)
            
            response = await client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": CHANGE_GENERATION_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,  # Lower temperature for more consistent output
                max_tokens=2000,
            )
            
            response_text = response.choices[0].message.content
            if not response_text:
                raise AIServiceError("Empty response from AI")
            
            changes = parse_ai_response(response_text, resume, jd)
            
            # Sort by confidence and limit
            changes.sort(key=lambda c: c.confidence, reverse=True)
            return changes[:max_changes]
            
        except AIServiceError:
            raise
        except Exception as e:
            raise AIServiceError(f"AI service error: {str(e)}")


# Singleton instance
_ai_service: Optional[AIService] = None


def get_ai_service() -> AIService:
    """Get or create AI service instance."""
    global _ai_service
    if _ai_service is None:
        _ai_service = AIService()
    return _ai_service


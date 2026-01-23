/**
 * Resume Viewer Component - Displays resume with diff highlighting
 */

import React, { useState } from 'react';
import { FileText, User, Briefcase, GraduationCap, Code2, Award, FolderKanban, Download, Loader2 } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { exportResume } from '../services/api';
import type { ChangeObject } from '../types';

interface SectionProps {
  title: string;
  icon: React.ReactNode;
  children: React.ReactNode;
}

function Section({ title, icon, children }: SectionProps) {
  return (
    <div className="mb-6">
      <div className="flex items-center gap-2 mb-3 pb-2 border-b border-slate-700/50">
        <span className="text-primary-400">{icon}</span>
        <h3 className="text-sm font-semibold text-slate-300 uppercase tracking-wider">{title}</h3>
      </div>
      {children}
    </div>
  );
}

interface HighlightedTextProps {
  text: string;
  change?: ChangeObject;
  path: string;
}

function HighlightedText({ text, change, path }: HighlightedTextProps) {
  if (!change || change.path !== path || change.status !== 'accepted') {
    return <span>{text}</span>;
  }
  
  const diffClass = {
    add: 'diff-add',
    modify: 'diff-modify',
    remove: 'diff-remove',
  }[change.type];
  
  return (
    <span className={`${diffClass} inline-block px-1 rounded`} title={change.reason}>
      {text}
    </span>
  );
}

export function ResumeViewer() {
  const { state } = useApp();
  const [exporting, setExporting] = useState(false);
  const [exportError, setExportError] = useState<string | null>(null);
  
  const handleExport = async () => {
    if (!state.resume) return;
    
    setExporting(true);
    setExportError(null);
    
    try {
      const blob = await exportResume(state.resume.id);
      
      // Create download link
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `${state.resume.sections.contact.name.replace(/\s+/g, '_')}_Resume.docx`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
    } catch (error) {
      setExportError(error instanceof Error ? error.message : 'Failed to export resume');
    } finally {
      setExporting(false);
    }
  };
  
  if (!state.resume) {
    return (
      <div className="card p-6 flex items-center justify-center min-h-[400px]">
        <div className="text-center">
          <FileText className="w-12 h-12 text-slate-600 mx-auto mb-3" />
          <p className="text-slate-500">Upload a resume to preview</p>
        </div>
      </div>
    );
  }
  
  const { sections } = state.resume;
  const acceptedChanges = state.changes.filter((c) => c.status === 'accepted');
  
  const getChangeForPath = (path: string): ChangeObject | undefined => {
    return acceptedChanges.find((c) => c.path === path);
  };
  
  return (
    <div className="card p-6 animate-fade-in">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-slate-700 flex items-center justify-center">
            <FileText className="w-5 h-5 text-slate-300" />
          </div>
          <div>
            <h2 className="text-lg font-semibold text-slate-100">Resume Preview</h2>
            <p className="text-sm text-slate-400">{state.resume.filename}</p>
          </div>
        </div>
        
        <button
          onClick={handleExport}
          disabled={exporting}
          className="btn-primary flex items-center gap-2"
        >
          {exporting ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              Exporting...
            </>
          ) : (
            <>
              <Download className="w-4 h-4" />
              Export DOCX
            </>
          )}
        </button>
      </div>
      
      {exportError && (
        <div className="mb-4 p-3 bg-danger-900/30 border border-danger-700/50 rounded-lg">
          <p className="text-sm text-danger-300">{exportError}</p>
        </div>
      )}
      
      <div className="bg-white rounded-lg p-6 text-slate-900 font-serif text-sm leading-relaxed max-h-[600px] overflow-y-auto">
        {/* Contact Info */}
        <div className="text-center mb-6">
          <h1 className="text-2xl font-bold text-slate-900">{sections.contact.name}</h1>
          <div className="flex items-center justify-center gap-3 text-slate-600 text-sm mt-1 flex-wrap">
            {sections.contact.email && <span>{sections.contact.email}</span>}
            {sections.contact.phone && <span>• {sections.contact.phone}</span>}
            {sections.contact.location && <span>• {sections.contact.location}</span>}
          </div>
          {sections.contact.linkedin && (
            <p className="text-primary-600 text-sm mt-1">{sections.contact.linkedin}</p>
          )}
        </div>
        
        {/* Summary */}
        {sections.summary && (
          <Section title="Summary" icon={<User className="w-4 h-4" />}>
            <p className="text-slate-700">
              <HighlightedText
                text={sections.summary}
                change={getChangeForPath('sections.summary')}
                path="sections.summary"
              />
            </p>
          </Section>
        )}
        
        {/* Experience */}
        {sections.experience.length > 0 && (
          <Section title="Experience" icon={<Briefcase className="w-4 h-4" />}>
            {sections.experience.map((exp, i) => (
              <div key={exp.id} className="mb-4 last:mb-0">
                <div className="flex justify-between items-baseline">
                  <h4 className="font-semibold text-slate-900">{exp.title}</h4>
                  <span className="text-slate-500 text-xs">
                    {exp.start_date} - {exp.end_date || 'Present'}
                  </span>
                </div>
                <p className="text-slate-600 text-sm">{exp.company}</p>
                {exp.bullets.length > 0 && (
                  <ul className="mt-2 space-y-1">
                    {exp.bullets.map((bullet, j) => (
                      <li key={j} className="flex gap-2">
                        <span className="text-slate-400">•</span>
                        <span className="text-slate-700">
                          <HighlightedText
                            text={bullet}
                            change={getChangeForPath(`sections.experience[${i}].bullets[${j}]`)}
                            path={`sections.experience[${i}].bullets[${j}]`}
                          />
                        </span>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            ))}
          </Section>
        )}
        
        {/* Skills */}
        {sections.skills.length > 0 && (
          <Section title="Skills" icon={<Code2 className="w-4 h-4" />}>
            <div className="flex flex-wrap gap-2">
              {sections.skills.map((skill, i) => {
                const addedChange = acceptedChanges.find(
                  (c) => c.type === 'add' && c.section === 'skills' && c.suggested_value === skill
                );
                return (
                  <span
                    key={i}
                    className={`px-2 py-1 rounded text-xs ${
                      addedChange
                        ? 'bg-success-100 text-success-700 border border-success-300'
                        : 'bg-slate-100 text-slate-700'
                    }`}
                    title={addedChange?.reason}
                  >
                    {skill}
                  </span>
                );
              })}
            </div>
          </Section>
        )}
        
        {/* Projects */}
        {sections.projects.length > 0 && (
          <Section title="Projects" icon={<FolderKanban className="w-4 h-4" />}>
            {sections.projects.map((project) => (
              <div key={project.id} className="mb-3 last:mb-0">
                <h4 className="font-semibold text-slate-900">{project.name}</h4>
                {project.description && (
                  <p className="text-slate-600 text-sm">{project.description}</p>
                )}
                {project.technologies.length > 0 && (
                  <p className="text-xs text-slate-500 mt-1">
                    Technologies: {project.technologies.join(', ')}
                  </p>
                )}
              </div>
            ))}
          </Section>
        )}
        
        {/* Education */}
        {sections.education.length > 0 && (
          <Section title="Education" icon={<GraduationCap className="w-4 h-4" />}>
            {sections.education.map((edu) => (
              <div key={edu.id} className="mb-3 last:mb-0">
                <div className="flex justify-between items-baseline">
                  <h4 className="font-semibold text-slate-900">{edu.degree}</h4>
                  {edu.graduation_date && (
                    <span className="text-slate-500 text-xs">{edu.graduation_date}</span>
                  )}
                </div>
                <p className="text-slate-600 text-sm">{edu.institution}</p>
                {edu.gpa && <p className="text-xs text-slate-500">GPA: {edu.gpa}</p>}
              </div>
            ))}
          </Section>
        )}
        
        {/* Certifications */}
        {sections.certifications.length > 0 && (
          <Section title="Certifications" icon={<Award className="w-4 h-4" />}>
            <ul className="space-y-1">
              {sections.certifications.map((cert, i) => (
                <li key={i} className="flex gap-2">
                  <span className="text-slate-400">•</span>
                  <span className="text-slate-700">{cert}</span>
                </li>
              ))}
            </ul>
          </Section>
        )}
      </div>
      
      {acceptedChanges.length > 0 && (
        <div className="mt-4 p-3 bg-slate-900/50 rounded-lg">
          <p className="text-sm text-slate-400">
            <span className="text-success-400 font-medium">{acceptedChanges.length}</span> changes applied
          </p>
        </div>
      )}
    </div>
  );
}


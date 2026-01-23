/**
 * Resume Upload Component
 */

import React, { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { FileText, Upload, Loader2, AlertCircle, CheckCircle2 } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { parseResume } from '../services/api';

export function ResumeUpload() {
  const { state, setResume, setOriginalResume, setResumeLoading, setResumeError } = useApp();
  
  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (!file) return;
    
    // Validate file type
    if (!file.name.endsWith('.docx')) {
      setResumeError('Please upload a DOCX file');
      return;
    }
    
    setResumeLoading(true);
    
    try {
      const response = await parseResume(file);
      setResume(response.resume);
      setOriginalResume(response.resume);
    } catch (error) {
      setResumeError(error instanceof Error ? error.message : 'Failed to parse resume');
    }
  }, [setResume, setOriginalResume, setResumeLoading, setResumeError]);
  
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
    },
    maxFiles: 1,
    disabled: state.resumeLoading,
  });
  
  return (
    <div className="card p-6 animate-fade-in">
      <div className="flex items-center gap-3 mb-4">
        <div className="w-10 h-10 rounded-lg bg-accent-500/20 flex items-center justify-center">
          <FileText className="w-5 h-5 text-accent-400" />
        </div>
        <div>
          <h2 className="text-lg font-semibold text-slate-100">Your Resume</h2>
          <p className="text-sm text-slate-400">Upload your resume to analyze</p>
        </div>
      </div>
      
      <div
        {...getRootProps()}
        className={`
          relative border-2 border-dashed rounded-lg p-8 text-center cursor-pointer
          transition-all duration-200
          ${isDragActive
            ? 'border-primary-500 bg-primary-500/10'
            : 'border-slate-600 hover:border-slate-500 hover:bg-slate-800/50'
          }
          ${state.resumeLoading ? 'pointer-events-none opacity-50' : ''}
        `}
      >
        <input {...getInputProps()} />
        
        {state.resumeLoading ? (
          <div className="flex flex-col items-center gap-3">
            <Loader2 className="w-10 h-10 text-primary-400 animate-spin" />
            <p className="text-slate-300">Parsing resume...</p>
          </div>
        ) : (
          <div className="flex flex-col items-center gap-3">
            <div className="w-14 h-14 rounded-full bg-slate-700/50 flex items-center justify-center">
              <Upload className="w-6 h-6 text-slate-400" />
            </div>
            <div>
              <p className="text-slate-200 font-medium">
                {isDragActive ? 'Drop your resume here' : 'Drag & drop your resume'}
              </p>
              <p className="text-sm text-slate-500 mt-1">
                or click to browse • DOCX files only
              </p>
            </div>
          </div>
        )}
      </div>
      
      {state.resumeError && (
        <div className="mt-4 p-3 bg-danger-900/30 border border-danger-700/50 rounded-lg flex items-start gap-2">
          <AlertCircle className="w-5 h-5 text-danger-400 flex-shrink-0 mt-0.5" />
          <p className="text-sm text-danger-300">{state.resumeError}</p>
        </div>
      )}
      
      {state.resume && (
        <div className="mt-6 space-y-4 animate-slide-up">
          <div className="flex items-center gap-2 text-success-400">
            <CheckCircle2 className="w-5 h-5" />
            <span className="text-sm font-medium">Resume uploaded successfully</span>
          </div>
          
          <div className="p-4 bg-slate-900/50 rounded-lg space-y-3">
            <div>
              <span className="text-xs text-slate-500 uppercase tracking-wider">Name</span>
              <p className="text-slate-100 font-medium">{state.resume.sections.contact.name}</p>
            </div>
            
            <div>
              <span className="text-xs text-slate-500 uppercase tracking-wider">File</span>
              <p className="text-slate-300 text-sm">{state.resume.filename}</p>
            </div>
            
            <div className="flex gap-4 text-sm">
              <div>
                <span className="text-slate-500">Experience:</span>
                <span className="text-slate-300 ml-1">{state.resume.sections.experience.length}</span>
              </div>
              <div>
                <span className="text-slate-500">Skills:</span>
                <span className="text-slate-300 ml-1">{state.resume.sections.skills.length}</span>
              </div>
              <div>
                <span className="text-slate-500">Education:</span>
                <span className="text-slate-300 ml-1">{state.resume.sections.education.length}</span>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}


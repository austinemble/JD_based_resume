/**
 * Job Description URL Input Component
 */

import React, { useState } from 'react';
import { Link2, Loader2, AlertCircle, CheckCircle2, Briefcase } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { scrapeJD } from '../services/api';

export function JDInput() {
  const { state, setJdUrl, setJd, setJdLoading, setJdError } = useApp();
  const [inputUrl, setInputUrl] = useState(state.jdUrl);
  
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!inputUrl.trim()) {
      setJdError('Please enter a job posting URL');
      return;
    }
    
    setJdUrl(inputUrl);
    setJdLoading(true);
    
    try {
      const response = await scrapeJD(inputUrl);
      setJd(response.job_description);
    } catch (error) {
      setJdError(error instanceof Error ? error.message : 'Failed to scrape job description');
    }
  };
  
  return (
    <div className="card p-6 animate-fade-in">
      <div className="flex items-center gap-3 mb-4">
        <div className="w-10 h-10 rounded-lg bg-primary-500/20 flex items-center justify-center">
          <Briefcase className="w-5 h-5 text-primary-400" />
        </div>
        <div>
          <h2 className="text-lg font-semibold text-slate-100">Job Description</h2>
          <p className="text-sm text-slate-400">Paste a job posting URL to analyze</p>
        </div>
      </div>
      
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label htmlFor="jd-url" className="label">Job Posting URL</label>
          <div className="relative">
            <Link2 className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-500" />
            <input
              id="jd-url"
              type="url"
              value={inputUrl}
              onChange={(e) => setInputUrl(e.target.value)}
              placeholder="https://www.linkedin.com/jobs/view/..."
              className="input pl-10"
              disabled={state.jdLoading}
            />
          </div>
          <p className="mt-1 text-xs text-slate-500">
            Supported: LinkedIn, Indeed, Glassdoor, Lever, Greenhouse
          </p>
        </div>
        
        <button
          type="submit"
          disabled={state.jdLoading || !inputUrl.trim()}
          className="btn-primary w-full flex items-center justify-center gap-2"
        >
          {state.jdLoading ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              Analyzing...
            </>
          ) : (
            'Analyze Job Description'
          )}
        </button>
      </form>
      
      {state.jdError && (
        <div className="mt-4 p-3 bg-danger-900/30 border border-danger-700/50 rounded-lg flex items-start gap-2">
          <AlertCircle className="w-5 h-5 text-danger-400 flex-shrink-0 mt-0.5" />
          <p className="text-sm text-danger-300">{state.jdError}</p>
        </div>
      )}
      
      {state.jd && (
        <div className="mt-6 space-y-4 animate-slide-up">
          <div className="flex items-center gap-2 text-success-400">
            <CheckCircle2 className="w-5 h-5" />
            <span className="text-sm font-medium">Job description analyzed</span>
          </div>
          
          <div className="p-4 bg-slate-900/50 rounded-lg space-y-3">
            <div>
              <span className="text-xs text-slate-500 uppercase tracking-wider">Position</span>
              <p className="text-slate-100 font-medium">{state.jd.title}</p>
            </div>
            
            {state.jd.company && (
              <div>
                <span className="text-xs text-slate-500 uppercase tracking-wider">Company</span>
                <p className="text-slate-100">{state.jd.company}</p>
              </div>
            )}
            
            {state.jd.required_skills.length > 0 && (
              <div>
                <span className="text-xs text-slate-500 uppercase tracking-wider">Required Skills</span>
                <div className="flex flex-wrap gap-1.5 mt-1">
                  {state.jd.required_skills.slice(0, 8).map((skill, i) => (
                    <span
                      key={i}
                      className="px-2 py-0.5 bg-primary-900/50 text-primary-300 text-xs rounded-full"
                    >
                      {skill}
                    </span>
                  ))}
                  {state.jd.required_skills.length > 8 && (
                    <span className="px-2 py-0.5 text-slate-500 text-xs">
                      +{state.jd.required_skills.length - 8} more
                    </span>
                  )}
                </div>
              </div>
            )}
            
            {state.jd.keywords.length > 0 && (
              <div>
                <span className="text-xs text-slate-500 uppercase tracking-wider">Keywords</span>
                <div className="flex flex-wrap gap-1.5 mt-1">
                  {state.jd.keywords.slice(0, 6).map((keyword, i) => (
                    <span
                      key={i}
                      className="px-2 py-0.5 bg-accent-900/30 text-accent-300 text-xs rounded-full"
                    >
                      {keyword}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}


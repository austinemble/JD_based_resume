/**
 * Main Application Component
 */

import React, { useEffect, useState } from 'react';
import { FileEdit, Github, Heart, Zap } from 'lucide-react';
import { AppProvider, useApp } from './context/AppContext';
import { JDInput, ResumeUpload, ResumeViewer, ChangeList } from './components';
import { checkHealth } from './services/api';

function Header() {
  return (
    <header className="border-b border-slate-700/50 bg-slate-900/80 backdrop-blur-sm sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-accent-500 flex items-center justify-center shadow-lg shadow-primary-500/25">
            <FileEdit className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-slate-100">JD Resume Editor</h1>
            <p className="text-xs text-slate-400">AI-Powered Resume Optimization</p>
          </div>
        </div>
        
        <div className="flex items-center gap-4">
          <a
            href="https://github.com"
            target="_blank"
            rel="noopener noreferrer"
            className="text-slate-400 hover:text-slate-200 transition-colors"
          >
            <Github className="w-5 h-5" />
          </a>
        </div>
      </div>
    </header>
  );
}

function Footer() {
  return (
    <footer className="border-t border-slate-700/50 py-6 mt-auto">
      <div className="max-w-7xl mx-auto px-4 text-center">
        <p className="text-sm text-slate-500 flex items-center justify-center gap-1">
          Built with <Heart className="w-4 h-4 text-danger-400" /> for job seekers
        </p>
      </div>
    </footer>
  );
}

function StatusBanner() {
  const [status, setStatus] = useState<'loading' | 'online' | 'offline'>('loading');
  const [version, setVersion] = useState<string>('');
  
  useEffect(() => {
    checkHealth()
      .then((response) => {
        setStatus('online');
        setVersion(response.version);
      })
      .catch(() => {
        setStatus('offline');
      });
  }, []);
  
  if (status === 'loading') {
    return null;
  }
  
  if (status === 'offline') {
    return (
      <div className="bg-danger-900/50 border-b border-danger-700/50 py-2 px-4 text-center">
        <p className="text-sm text-danger-300">
          Backend server is offline. Please start the server to use the application.
        </p>
      </div>
    );
  }
  
  return null;
}

function MainContent() {
  const { state } = useApp();
  
  return (
    <main className="flex-1 py-8">
      <div className="max-w-7xl mx-auto px-4">
        {/* Hero Section */}
        <div className="text-center mb-12 animate-fade-in">
          <div className="inline-flex items-center gap-2 px-4 py-2 bg-primary-900/30 border border-primary-700/30 rounded-full text-primary-300 text-sm mb-4">
            <Zap className="w-4 h-4" />
            AI-Powered Resume Optimization
          </div>
          <h2 className="text-3xl md:text-4xl font-bold text-slate-100 mb-3">
            Tailor Your Resume to
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-primary-400 to-accent-400"> Any Job</span>
          </h2>
          <p className="text-lg text-slate-400 max-w-2xl mx-auto">
            Upload your resume, paste a job posting URL, and get AI-powered suggestions
            to optimize your resume for the perfect match.
          </p>
        </div>
        
        {/* Main Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Column - Inputs */}
          <div className="space-y-6">
            <JDInput />
            <ResumeUpload />
          </div>
          
          {/* Middle Column - Resume Preview */}
          <div className="lg:col-span-1">
            <ResumeViewer />
          </div>
          
          {/* Right Column - Changes */}
          <div>
            <ChangeList />
          </div>
        </div>
        
        {/* Instructions */}
        {!state.jd && !state.resume && (
          <div className="mt-12 grid grid-cols-1 md:grid-cols-3 gap-6 animate-slide-up">
            <div className="card p-6 text-center">
              <div className="w-12 h-12 rounded-xl bg-primary-500/20 flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl font-bold text-primary-400">1</span>
              </div>
              <h3 className="font-semibold text-slate-100 mb-2">Paste Job URL</h3>
              <p className="text-sm text-slate-400">
                Enter a job posting URL from LinkedIn, Indeed, or other supported sites.
              </p>
            </div>
            
            <div className="card p-6 text-center">
              <div className="w-12 h-12 rounded-xl bg-accent-500/20 flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl font-bold text-accent-400">2</span>
              </div>
              <h3 className="font-semibold text-slate-100 mb-2">Upload Resume</h3>
              <p className="text-sm text-slate-400">
                Upload your current resume in DOCX format for analysis.
              </p>
            </div>
            
            <div className="card p-6 text-center">
              <div className="w-12 h-12 rounded-xl bg-purple-500/20 flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl font-bold text-purple-400">3</span>
              </div>
              <h3 className="font-semibold text-slate-100 mb-2">Get Suggestions</h3>
              <p className="text-sm text-slate-400">
                Receive AI-powered suggestions to optimize your resume for the job.
              </p>
            </div>
          </div>
        )}
      </div>
    </main>
  );
}

function App() {
  return (
    <AppProvider>
      <div className="min-h-screen flex flex-col">
        <StatusBanner />
        <Header />
        <MainContent />
        <Footer />
      </div>
    </AppProvider>
  );
}

export default App;


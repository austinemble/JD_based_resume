/**
 * TypeScript types matching backend Pydantic models
 */

// Job Description Types
export interface JobDescription {
  id: string;
  url: string;
  title: string;
  company?: string;
  responsibilities: string[];
  required_skills: string[];
  preferred_skills: string[];
  keywords: string[];
  raw_text: string;
  extracted_at: string;
}

// Resume Types
export interface ContactInfo {
  name: string;
  email?: string;
  phone?: string;
  location?: string;
  linkedin?: string;
}

export interface Experience {
  id: string;
  title: string;
  company: string;
  start_date: string;
  end_date?: string;
  bullets: string[];
}

export interface Project {
  id: string;
  name: string;
  description: string;
  technologies: string[];
  bullets: string[];
}

export interface Education {
  id: string;
  degree: string;
  institution: string;
  graduation_date?: string;
  gpa?: string;
}

export interface ResumeSection {
  contact: ContactInfo;
  summary: string;
  experience: Experience[];
  skills: string[];
  projects: Project[];
  education: Education[];
  certifications: string[];
}

export interface Resume {
  id: string;
  filename: string;
  sections: ResumeSection;
  parsed_at: string;
}

// Change Types
export type ChangeType = 'add' | 'modify' | 'remove';
export type ChangeStatus = 'pending' | 'accepted' | 'rejected' | 'reverted';

export interface ChangeObject {
  id: string;
  type: ChangeType;
  section: string;
  target_id?: string;
  path: string;
  original_value: unknown;
  suggested_value: unknown;
  reason: string;
  jd_reference: string;
  confidence: number;
  status: ChangeStatus;
  created_at: string;
  applied_at?: string;
}

export interface ChangeLog {
  session_id: string;
  resume_id: string;
  jd_id: string;
  changes: ChangeObject[];
  created_at: string;
  last_modified: string;
}

// API Response Types
export interface ScrapeResponse {
  success: boolean;
  job_description: JobDescription;
}

export interface ParseResponse {
  success: boolean;
  resume: Resume;
}

export interface GenerateChangesResponse {
  success: boolean;
  session_id: string;
  changes: ChangeObject[];
}

export interface ChangeActionResponse {
  success: boolean;
  change: ChangeObject;
  resume?: Resume;
}

export interface HealthResponse {
  status: string;
  version: string;
}

// Error Response
export interface ErrorResponse {
  detail: string;
}

// App State Types
export interface AppState {
  // Job Description
  jdUrl: string;
  jd: JobDescription | null;
  jdLoading: boolean;
  jdError: string | null;
  
  // Resume
  resume: Resume | null;
  originalResume: Resume | null;
  resumeLoading: boolean;
  resumeError: string | null;
  
  // Changes
  sessionId: string | null;
  changes: ChangeObject[];
  changesLoading: boolean;
  changesError: string | null;
  
  // UI State
  selectedChangeId: string | null;
}

export type AppAction =
  | { type: 'SET_JD_URL'; payload: string }
  | { type: 'SET_JD_LOADING'; payload: boolean }
  | { type: 'SET_JD'; payload: JobDescription }
  | { type: 'SET_JD_ERROR'; payload: string | null }
  | { type: 'SET_RESUME_LOADING'; payload: boolean }
  | { type: 'SET_RESUME'; payload: Resume }
  | { type: 'SET_ORIGINAL_RESUME'; payload: Resume }
  | { type: 'SET_RESUME_ERROR'; payload: string | null }
  | { type: 'SET_CHANGES_LOADING'; payload: boolean }
  | { type: 'SET_CHANGES'; payload: { sessionId: string; changes: ChangeObject[] } }
  | { type: 'SET_CHANGES_ERROR'; payload: string | null }
  | { type: 'UPDATE_CHANGE'; payload: ChangeObject }
  | { type: 'UPDATE_RESUME'; payload: Resume }
  | { type: 'SELECT_CHANGE'; payload: string | null }
  | { type: 'RESET' };


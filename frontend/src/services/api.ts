/**
 * API Service for communicating with the backend
 */

import axios, { AxiosError } from 'axios';
import type {
  ScrapeResponse,
  ParseResponse,
  GenerateChangesResponse,
  ChangeActionResponse,
  HealthResponse,
  JobDescription,
  Resume,
  ChangeLog,
  ErrorResponse,
} from '../types';

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Error handler
function handleError(error: unknown): never {
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<ErrorResponse>;
    const message = axiosError.response?.data?.detail || axiosError.message;
    throw new Error(message);
  }
  throw error;
}

// Health Check
export async function checkHealth(): Promise<HealthResponse> {
  try {
    const response = await api.get<HealthResponse>('/health');
    return response.data;
  } catch (error) {
    return handleError(error);
  }
}

// Job Description APIs
export async function scrapeJD(url: string): Promise<ScrapeResponse> {
  try {
    const response = await api.post<ScrapeResponse>('/jd/scrape', { url });
    return response.data;
  } catch (error) {
    return handleError(error);
  }
}

export async function getJD(jdId: string): Promise<JobDescription> {
  try {
    const response = await api.get<JobDescription>(`/jd/${jdId}`);
    return response.data;
  } catch (error) {
    return handleError(error);
  }
}

// Resume APIs
export async function parseResume(file: File): Promise<ParseResponse> {
  try {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await api.post<ParseResponse>('/resume/parse', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  } catch (error) {
    return handleError(error);
  }
}

export async function getResume(resumeId: string): Promise<Resume> {
  try {
    const response = await api.get<Resume>(`/resume/${resumeId}`);
    return response.data;
  } catch (error) {
    return handleError(error);
  }
}

// Change APIs
export async function generateChanges(
  resumeId: string,
  jdId: string
): Promise<GenerateChangesResponse> {
  try {
    const response = await api.post<GenerateChangesResponse>('/changes/generate', {
      resume_id: resumeId,
      jd_id: jdId,
    });
    return response.data;
  } catch (error) {
    return handleError(error);
  }
}

export async function acceptChange(
  changeId: string,
  sessionId: string
): Promise<ChangeActionResponse> {
  try {
    const response = await api.post<ChangeActionResponse>(
      `/changes/${changeId}/accept`,
      { session_id: sessionId }
    );
    return response.data;
  } catch (error) {
    return handleError(error);
  }
}

export async function rejectChange(
  changeId: string,
  sessionId: string
): Promise<ChangeActionResponse> {
  try {
    const response = await api.post<ChangeActionResponse>(
      `/changes/${changeId}/reject`,
      { session_id: sessionId }
    );
    return response.data;
  } catch (error) {
    return handleError(error);
  }
}

export async function revertChange(
  changeId: string,
  sessionId: string
): Promise<ChangeActionResponse> {
  try {
    const response = await api.post<ChangeActionResponse>(
      `/changes/${changeId}/revert`,
      { session_id: sessionId }
    );
    return response.data;
  } catch (error) {
    return handleError(error);
  }
}

export async function getChangeSession(sessionId: string): Promise<ChangeLog> {
  try {
    const response = await api.get<ChangeLog>(`/changes/session/${sessionId}`);
    return response.data;
  } catch (error) {
    return handleError(error);
  }
}

// Export APIs
export async function exportResume(
  resumeId: string,
  template?: string
): Promise<Blob> {
  try {
    const response = await api.post(
      `/resume/${resumeId}/export`,
      { format: 'docx', template },
      { responseType: 'blob' }
    );
    return response.data;
  } catch (error) {
    return handleError(error);
  }
}


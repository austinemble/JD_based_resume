/**
 * Application State Context
 */

import React, { createContext, useContext, useReducer, ReactNode } from 'react';
import type { AppState, AppAction, ChangeObject, Resume, JobDescription } from '../types';

const initialState: AppState = {
  jdUrl: '',
  jd: null,
  jdLoading: false,
  jdError: null,
  
  resume: null,
  originalResume: null,
  resumeLoading: false,
  resumeError: null,
  
  sessionId: null,
  changes: [],
  changesLoading: false,
  changesError: null,
  
  selectedChangeId: null,
};

function appReducer(state: AppState, action: AppAction): AppState {
  switch (action.type) {
    case 'SET_JD_URL':
      return { ...state, jdUrl: action.payload };
    
    case 'SET_JD_LOADING':
      return { ...state, jdLoading: action.payload, jdError: null };
    
    case 'SET_JD':
      return { ...state, jd: action.payload, jdLoading: false, jdError: null };
    
    case 'SET_JD_ERROR':
      return { ...state, jdError: action.payload, jdLoading: false };
    
    case 'SET_RESUME_LOADING':
      return { ...state, resumeLoading: action.payload, resumeError: null };
    
    case 'SET_RESUME':
      return { ...state, resume: action.payload, resumeLoading: false, resumeError: null };
    
    case 'SET_ORIGINAL_RESUME':
      return { ...state, originalResume: action.payload };
    
    case 'SET_RESUME_ERROR':
      return { ...state, resumeError: action.payload, resumeLoading: false };
    
    case 'SET_CHANGES_LOADING':
      return { ...state, changesLoading: action.payload, changesError: null };
    
    case 'SET_CHANGES':
      return {
        ...state,
        sessionId: action.payload.sessionId,
        changes: action.payload.changes,
        changesLoading: false,
        changesError: null,
      };
    
    case 'SET_CHANGES_ERROR':
      return { ...state, changesError: action.payload, changesLoading: false };
    
    case 'UPDATE_CHANGE':
      return {
        ...state,
        changes: state.changes.map((c) =>
          c.id === action.payload.id ? action.payload : c
        ),
      };
    
    case 'UPDATE_RESUME':
      return { ...state, resume: action.payload };
    
    case 'SELECT_CHANGE':
      return { ...state, selectedChangeId: action.payload };
    
    case 'RESET':
      return initialState;
    
    default:
      return state;
  }
}

interface AppContextType {
  state: AppState;
  dispatch: React.Dispatch<AppAction>;
  
  // Convenience methods
  setJdUrl: (url: string) => void;
  setJd: (jd: JobDescription) => void;
  setJdLoading: (loading: boolean) => void;
  setJdError: (error: string | null) => void;
  setResume: (resume: Resume) => void;
  setOriginalResume: (resume: Resume) => void;
  setResumeLoading: (loading: boolean) => void;
  setResumeError: (error: string | null) => void;
  setChanges: (sessionId: string, changes: ChangeObject[]) => void;
  setChangesLoading: (loading: boolean) => void;
  setChangesError: (error: string | null) => void;
  updateChange: (change: ChangeObject) => void;
  updateResume: (resume: Resume) => void;
  selectChange: (changeId: string | null) => void;
  reset: () => void;
}

const AppContext = createContext<AppContextType | null>(null);

export function AppProvider({ children }: { children: ReactNode }) {
  const [state, dispatch] = useReducer(appReducer, initialState);
  
  const contextValue: AppContextType = {
    state,
    dispatch,
    
    setJdUrl: (url) => dispatch({ type: 'SET_JD_URL', payload: url }),
    setJd: (jd) => dispatch({ type: 'SET_JD', payload: jd }),
    setJdLoading: (loading) => dispatch({ type: 'SET_JD_LOADING', payload: loading }),
    setJdError: (error) => dispatch({ type: 'SET_JD_ERROR', payload: error }),
    setResume: (resume) => dispatch({ type: 'SET_RESUME', payload: resume }),
    setOriginalResume: (resume) => dispatch({ type: 'SET_ORIGINAL_RESUME', payload: resume }),
    setResumeLoading: (loading) => dispatch({ type: 'SET_RESUME_LOADING', payload: loading }),
    setResumeError: (error) => dispatch({ type: 'SET_RESUME_ERROR', payload: error }),
    setChanges: (sessionId, changes) => dispatch({ type: 'SET_CHANGES', payload: { sessionId, changes } }),
    setChangesLoading: (loading) => dispatch({ type: 'SET_CHANGES_LOADING', payload: loading }),
    setChangesError: (error) => dispatch({ type: 'SET_CHANGES_ERROR', payload: error }),
    updateChange: (change) => dispatch({ type: 'UPDATE_CHANGE', payload: change }),
    updateResume: (resume) => dispatch({ type: 'UPDATE_RESUME', payload: resume }),
    selectChange: (changeId) => dispatch({ type: 'SELECT_CHANGE', payload: changeId }),
    reset: () => dispatch({ type: 'RESET' }),
  };
  
  return (
    <AppContext.Provider value={contextValue}>
      {children}
    </AppContext.Provider>
  );
}

export function useApp(): AppContextType {
  const context = useContext(AppContext);
  if (!context) {
    throw new Error('useApp must be used within an AppProvider');
  }
  return context;
}


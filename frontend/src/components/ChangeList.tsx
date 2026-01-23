/**
 * Change List Component - Shows suggested changes with accept/reject/revert controls
 */

import React from 'react';
import {
  Sparkles,
  Loader2,
  AlertCircle,
  Check,
  X,
  RotateCcw,
  Plus,
  Minus,
  Edit3,
  ChevronRight,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { generateChanges, acceptChange, rejectChange, revertChange } from '../services/api';
import type { ChangeObject, ChangeStatus } from '../types';

const STATUS_STYLES: Record<ChangeStatus, { bg: string; text: string; label: string }> = {
  pending: { bg: 'bg-warning-900/30', text: 'text-warning-400', label: 'Pending' },
  accepted: { bg: 'bg-success-900/30', text: 'text-success-400', label: 'Accepted' },
  rejected: { bg: 'bg-slate-700/30', text: 'text-slate-500', label: 'Rejected' },
  reverted: { bg: 'bg-slate-700/30', text: 'text-slate-500', label: 'Reverted' },
};

const TYPE_ICONS = {
  add: Plus,
  modify: Edit3,
  remove: Minus,
};

const TYPE_COLORS = {
  add: 'text-success-400 bg-success-900/30',
  modify: 'text-warning-400 bg-warning-900/30',
  remove: 'text-danger-400 bg-danger-900/30',
};

interface ChangeCardProps {
  change: ChangeObject;
  isSelected: boolean;
  onSelect: () => void;
  onAccept: () => void;
  onReject: () => void;
  onRevert: () => void;
  isProcessing: boolean;
}

function ChangeCard({
  change,
  isSelected,
  onSelect,
  onAccept,
  onReject,
  onRevert,
  isProcessing,
}: ChangeCardProps) {
  const Icon = TYPE_ICONS[change.type];
  const typeStyle = TYPE_COLORS[change.type];
  const statusStyle = STATUS_STYLES[change.status];
  
  return (
    <div
      onClick={onSelect}
      className={`
        p-4 rounded-lg border transition-all duration-200 cursor-pointer
        ${isSelected
          ? 'border-primary-500 bg-primary-900/20'
          : 'border-slate-700/50 bg-slate-800/30 hover:border-slate-600'
        }
      `}
    >
      <div className="flex items-start gap-3">
        <div className={`w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0 ${typeStyle}`}>
          <Icon className="w-4 h-4" />
        </div>
        
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1">
            <span className="text-sm font-medium text-slate-100 capitalize">
              {change.type} in {change.section}
            </span>
            <span className={`text-xs px-1.5 py-0.5 rounded ${statusStyle.bg} ${statusStyle.text}`}>
              {statusStyle.label}
            </span>
          </div>
          
          <p className="text-sm text-slate-400 line-clamp-2 mb-2">
            {change.reason}
          </p>
          
          {change.jd_reference && (
            <p className="text-xs text-slate-500 italic line-clamp-1">
              JD: "{change.jd_reference}"
            </p>
          )}
          
          <div className="flex items-center justify-between mt-3">
            <div className="flex items-center gap-1">
              <div className="w-16 h-1.5 rounded-full bg-slate-700 overflow-hidden">
                <div
                  className="h-full bg-primary-500 rounded-full"
                  style={{ width: `${change.confidence * 100}%` }}
                />
              </div>
              <span className="text-xs text-slate-500">
                {Math.round(change.confidence * 100)}%
              </span>
            </div>
            
            {change.status === 'pending' && (
              <div className="flex items-center gap-1">
                <button
                  onClick={(e) => { e.stopPropagation(); onAccept(); }}
                  disabled={isProcessing}
                  className="p-1.5 rounded-md bg-success-600/20 hover:bg-success-600/30 text-success-400 transition-colors disabled:opacity-50"
                  title="Accept change"
                >
                  <Check className="w-4 h-4" />
                </button>
                <button
                  onClick={(e) => { e.stopPropagation(); onReject(); }}
                  disabled={isProcessing}
                  className="p-1.5 rounded-md bg-danger-600/20 hover:bg-danger-600/30 text-danger-400 transition-colors disabled:opacity-50"
                  title="Reject change"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            )}
            
            {change.status === 'accepted' && (
              <button
                onClick={(e) => { e.stopPropagation(); onRevert(); }}
                disabled={isProcessing}
                className="p-1.5 rounded-md bg-slate-600/20 hover:bg-slate-600/30 text-slate-400 transition-colors disabled:opacity-50"
                title="Revert change"
              >
                <RotateCcw className="w-4 h-4" />
              </button>
            )}
          </div>
        </div>
        
        <ChevronRight className={`w-5 h-5 text-slate-500 flex-shrink-0 transition-transform ${isSelected ? 'rotate-90' : ''}`} />
      </div>
      
      {isSelected && (
        <div className="mt-4 pt-4 border-t border-slate-700/50 space-y-3 animate-fade-in">
          {change.original_value && (
            <div>
              <span className="text-xs text-slate-500 uppercase tracking-wider">Original</span>
              <p className="text-sm text-slate-400 bg-slate-900/50 p-2 rounded mt-1">
                {String(change.original_value)}
              </p>
            </div>
          )}
          
          {change.suggested_value && (
            <div>
              <span className="text-xs text-slate-500 uppercase tracking-wider">Suggested</span>
              <p className="text-sm text-slate-200 bg-slate-900/50 p-2 rounded mt-1">
                {String(change.suggested_value)}
              </p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export function ChangeList() {
  const {
    state,
    setChanges,
    setChangesLoading,
    setChangesError,
    updateChange,
    updateResume,
    selectChange,
  } = useApp();
  
  const [processingId, setProcessingId] = React.useState<string | null>(null);
  
  const canGenerate = state.jd && state.resume && !state.changesLoading;
  
  const handleGenerate = async () => {
    if (!state.jd || !state.resume) return;
    
    setChangesLoading(true);
    
    try {
      const response = await generateChanges(state.resume.id, state.jd.id);
      setChanges(response.session_id, response.changes);
    } catch (error) {
      setChangesError(error instanceof Error ? error.message : 'Failed to generate changes');
    }
  };
  
  const handleAccept = async (change: ChangeObject) => {
    if (!state.sessionId) return;
    
    setProcessingId(change.id);
    try {
      const response = await acceptChange(change.id, state.sessionId);
      updateChange(response.change);
      if (response.resume) {
        updateResume(response.resume);
      }
    } catch (error) {
      setChangesError(error instanceof Error ? error.message : 'Failed to accept change');
    } finally {
      setProcessingId(null);
    }
  };
  
  const handleReject = async (change: ChangeObject) => {
    if (!state.sessionId) return;
    
    setProcessingId(change.id);
    try {
      const response = await rejectChange(change.id, state.sessionId);
      updateChange(response.change);
    } catch (error) {
      setChangesError(error instanceof Error ? error.message : 'Failed to reject change');
    } finally {
      setProcessingId(null);
    }
  };
  
  const handleRevert = async (change: ChangeObject) => {
    if (!state.sessionId) return;
    
    setProcessingId(change.id);
    try {
      const response = await revertChange(change.id, state.sessionId);
      updateChange(response.change);
      if (response.resume) {
        updateResume(response.resume);
      }
    } catch (error) {
      setChangesError(error instanceof Error ? error.message : 'Failed to revert change');
    } finally {
      setProcessingId(null);
    }
  };
  
  const pendingCount = state.changes.filter((c) => c.status === 'pending').length;
  const acceptedCount = state.changes.filter((c) => c.status === 'accepted').length;
  
  return (
    <div className="card p-6 animate-fade-in">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-purple-500/20 flex items-center justify-center">
            <Sparkles className="w-5 h-5 text-purple-400" />
          </div>
          <div>
            <h2 className="text-lg font-semibold text-slate-100">Suggested Changes</h2>
            <p className="text-sm text-slate-400">
              {state.changes.length > 0
                ? `${pendingCount} pending, ${acceptedCount} accepted`
                : 'AI-powered resume optimization'
              }
            </p>
          </div>
        </div>
      </div>
      
      {!state.jd || !state.resume ? (
        <div className="text-center py-8">
          <p className="text-slate-500">
            Upload a resume and analyze a job description to get started
          </p>
        </div>
      ) : state.changes.length === 0 ? (
        <div className="space-y-4">
          <p className="text-sm text-slate-400">
            Click the button below to analyze your resume against the job description
            and receive AI-powered suggestions for improvement.
          </p>
          
          <button
            onClick={handleGenerate}
            disabled={!canGenerate}
            className="btn-primary w-full flex items-center justify-center gap-2"
          >
            {state.changesLoading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                Analyzing...
              </>
            ) : (
              <>
                <Sparkles className="w-4 h-4" />
                Generate Suggestions
              </>
            )}
          </button>
        </div>
      ) : (
        <div className="space-y-3 max-h-[500px] overflow-y-auto pr-2">
          {state.changes.map((change) => (
            <ChangeCard
              key={change.id}
              change={change}
              isSelected={state.selectedChangeId === change.id}
              onSelect={() => selectChange(state.selectedChangeId === change.id ? null : change.id)}
              onAccept={() => handleAccept(change)}
              onReject={() => handleReject(change)}
              onRevert={() => handleRevert(change)}
              isProcessing={processingId === change.id}
            />
          ))}
        </div>
      )}
      
      {state.changesError && (
        <div className="mt-4 p-3 bg-danger-900/30 border border-danger-700/50 rounded-lg flex items-start gap-2">
          <AlertCircle className="w-5 h-5 text-danger-400 flex-shrink-0 mt-0.5" />
          <p className="text-sm text-danger-300">{state.changesError}</p>
        </div>
      )}
    </div>
  );
}


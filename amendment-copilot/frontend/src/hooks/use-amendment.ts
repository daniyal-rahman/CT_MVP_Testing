// Purpose: Custom hook for amendment operations
// CRITICAL: Encapsulate API calls and state management

import { useEffect } from 'react';
import { useAmendmentStore } from '@/store/amendment-store';
import { api } from '@/lib/api-client';
import type { Amendment } from '@/types/amendment';

export function useAmendment(amendmentId: string | null) {
  const {
    currentAmendment,
    setCurrentAmendment,
    changes,
    setChanges,
    impacts,
    setImpacts,
    loading,
    setLoading,
    progress,
    updateProgress,
  } = useAmendmentStore();

  useEffect(() => {
    if (amendmentId) {
      loadAmendment();
    }
  }, [amendmentId]);

  const loadAmendment = async () => {
    if (!amendmentId) return;
    
    try {
      const data = await api.getAmendment(amendmentId);
      setCurrentAmendment(data);
      
      // Update progress based on status
      updateProgress({
        parsed: data.status === 'parsed' || data.status === 'analysis_complete',
        impactsAnalyzed: data.status === 'analysis_complete',
      });
      
      // Load changes if parsed
      if (data.status === 'parsed' || data.status === 'analysis_complete') {
        await loadChanges();
      }
      
      // Load impacts if analyzed
      if (data.status === 'analysis_complete') {
        await loadImpacts();
      }
    } catch (error) {
      console.error('Failed to load amendment:', error);
    }
  };

  const loadChanges = async () => {
    if (!amendmentId) return;
    
    try {
      const data = await api.getChanges(amendmentId);
      setChanges(data.changes || []);
      updateProgress({ parsed: true });
    } catch (error) {
      console.error('Failed to load changes:', error);
    }
  };

  const loadImpacts = async () => {
    if (!amendmentId) return;
    
    try {
      const data = await api.getImpacts(amendmentId);
      setImpacts(data.impacts || []);
      updateProgress({ impactsAnalyzed: true });
    } catch (error) {
      console.error('Failed to load impacts:', error);
    }
  };

  const parseAmendment = async () => {
    if (!amendmentId) return;
    
    try {
      setLoading('parsing', true);
      await api.parseAmendment(amendmentId);
      await loadAmendment();
    } catch (error) {
      console.error('Failed to parse amendment:', error);
      throw error;
    } finally {
      setLoading('parsing', false);
    }
  };

  const analyzeImpacts = async () => {
    if (!amendmentId) return;
    
    try {
      setLoading('analyzing', true);
      await api.analyzeImpacts(amendmentId);
      await loadAmendment();
    } catch (error) {
      console.error('Failed to analyze impacts:', error);
      throw error;
    } finally {
      setLoading('analyzing', false);
    }
  };

  const generateInstructions = async () => {
    if (!amendmentId) return;
    
    try {
      setLoading('generating', true);
      await api.generateAllInstructions(amendmentId);
      updateProgress({ instructionsGenerated: true });
    } catch (error) {
      console.error('Failed to generate instructions:', error);
      throw error;
    } finally {
      setLoading('generating', false);
    }
  };

  return {
    amendment: currentAmendment,
    changes,
    impacts,
    loading,
    progress,
    parseAmendment,
    analyzeImpacts,
    generateInstructions,
    refresh: loadAmendment,
  };
}


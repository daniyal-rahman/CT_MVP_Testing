// Purpose: Zustand store for amendment state management
// CRITICAL: Track progress, status updates, and user interactions

import { create } from 'zustand';
import type { Amendment } from '@/types/amendment';
import type { SystemImpact } from '@/types/impact';
import type { Instruction } from '@/types/instruction';

interface AmendmentState {
  // Current amendment being viewed
  currentAmendment: Amendment | null;
  setCurrentAmendment: (amendment: Amendment | null) => void;
  
  // Amendment list
  amendments: Amendment[];
  setAmendments: (amendments: Amendment[]) => void;
  addAmendment: (amendment: Amendment) => void;
  updateAmendment: (id: string, updates: Partial<Amendment>) => void;
  
  // Changes
  changes: any[];
  setChanges: (changes: any[]) => void;
  
  // Impacts
  impacts: SystemImpact[];
  setImpacts: (impacts: SystemImpact[]) => void;
  
  // Instructions
  instructions: Instruction[];
  setInstructions: (instructions: Instruction[]) => void;
  updateInstructionStatus: (instructionId: string, status: string) => void;
  
  // Progress tracking
  progress: {
    parsed: boolean;
    impactsAnalyzed: boolean;
    instructionsGenerated: boolean;
  };
  updateProgress: (updates: Partial<AmendmentState['progress']>) => void;
  
  // Loading states
  loading: {
    parsing: boolean;
    analyzing: boolean;
    generating: boolean;
  };
  setLoading: (key: keyof AmendmentState['loading'], value: boolean) => void;
  
  // Reset
  reset: () => void;
}

export const useAmendmentStore = create<AmendmentState>((set) => ({
  // Current amendment
  currentAmendment: null,
  setCurrentAmendment: (amendment) => set({ currentAmendment: amendment }),
  
  // Amendments list
  amendments: [],
  setAmendments: (amendments) => set({ amendments }),
  addAmendment: (amendment) => set((state) => ({
    amendments: [amendment, ...state.amendments]
  })),
  updateAmendment: (id, updates) => set((state) => ({
    amendments: state.amendments.map(a => 
      a.id === id ? { ...a, ...updates } : a
    ),
    currentAmendment: state.currentAmendment?.id === id
      ? { ...state.currentAmendment, ...updates }
      : state.currentAmendment
  })),
  
  // Changes
  changes: [],
  setChanges: (changes) => set({ changes }),
  
  // Impacts
  impacts: [],
  setImpacts: (impacts) => set({ impacts }),
  
  // Instructions
  instructions: [],
  setInstructions: (instructions) => set({ instructions }),
  updateInstructionStatus: (instructionId, status) => set((state) => ({
    instructions: state.instructions.map(i =>
      i.id === instructionId ? { ...i, status: status as any } : i
    )
  })),
  
  // Progress
  progress: {
    parsed: false,
    impactsAnalyzed: false,
    instructionsGenerated: false,
  },
  updateProgress: (updates) => set((state) => ({
    progress: { ...state.progress, ...updates }
  })),
  
  // Loading
  loading: {
    parsing: false,
    analyzing: false,
    generating: false,
  },
  setLoading: (key, value) => set((state) => ({
    loading: { ...state.loading, [key]: value }
  })),
  
  // Reset
  reset: () => set({
    currentAmendment: null,
    changes: [],
    impacts: [],
    instructions: [],
    progress: {
      parsed: false,
      impactsAnalyzed: false,
      instructionsGenerated: false,
    },
    loading: {
      parsing: false,
      analyzing: false,
      generating: false,
    },
  }),
}));


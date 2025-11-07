// Purpose: Centralized API client for backend calls
// Critical: Consistent error handling, type safety

import type { Amendment, AmendmentList } from '@/types/amendment';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

class APIError extends Error {
  constructor(public status: number, message: string) {
    super(message);
    this.name = 'APIError';
  }
}

async function fetchAPI<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`;
  
  const response = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new APIError(
      response.status,
      errorText || `API Error: ${response.statusText}`
    );
  }

  return response.json();
}

export const api = {
  // Health check
  healthCheck: () => fetchAPI<{ status: string }>('/health'),
  
  // Amendments
  uploadAmendment: async (
    file: File,
    metadata?: {
      protocol_number?: string;
      protocol_version_old?: string;
      protocol_version_new?: string;
    }
  ): Promise<Amendment> => {
    const formData = new FormData();
    formData.append('file', file);
    
    if (metadata?.protocol_number) {
      formData.append('protocol_number', metadata.protocol_number);
    }
    if (metadata?.protocol_version_old) {
      formData.append('protocol_version_old', metadata.protocol_version_old);
    }
    if (metadata?.protocol_version_new) {
      formData.append('protocol_version_new', metadata.protocol_version_new);
    }
    
    const response = await fetch(`${API_BASE_URL}/api/v1/amendments/upload`, {
      method: 'POST',
      body: formData,
      // Don't set Content-Type - browser will set it with boundary
    });
    
    if (!response.ok) {
      const errorText = await response.text();
      throw new APIError(response.status, errorText);
    }
    
    return response.json();
  },
  
  listAmendments: (): Promise<AmendmentList> => 
    fetchAPI('/api/v1/amendments'),
  
  getAmendment: (id: string): Promise<Amendment> => 
    fetchAPI(`/api/v1/amendments/${id}`),
  
  deleteAmendment: (id: string): Promise<{ status: string }> => 
    fetchAPI(`/api/v1/amendments/${id}`, { method: 'DELETE' }),
  
  // Parsing
  parseAmendment: (id: string): Promise<{ status: string; change_count: number }> =>
    fetchAPI(`/api/v1/amendments/${id}/parse`, { method: 'POST' }),
  
  getChanges: (id: string): Promise<any> =>
    fetchAPI(`/api/v1/amendments/${id}/changes`),
  
  // Impacts
  analyzeImpacts: (id: string): Promise<any> =>
    fetchAPI(`/api/v1/amendments/${id}/analyze-impacts`, { method: 'POST' }),
  
  getImpacts: (id: string): Promise<any> =>
    fetchAPI(`/api/v1/amendments/${id}/impacts`),
  
  // Instructions
  generateInstruction: (impactId: string): Promise<any> =>
    fetchAPI(`/api/v1/impacts/${impactId}/generate-instruction`, { method: 'POST' }),
  
  generateAllInstructions: (amendmentId: string): Promise<any> =>
    fetchAPI(`/api/v1/impacts/${amendmentId}/generate-all-instructions`, { method: 'POST' }),
  
  getInstructions: (impactId: string): Promise<any> =>
    fetchAPI(`/api/v1/impacts/${impactId}/instructions`),
  
  getAmendmentInstructions: (amendmentId: string): Promise<any> =>
    fetchAPI(`/api/v1/impacts/amendments/${amendmentId}/instructions`),
  
  updateInstructionStatus: (instructionId: string, status: string): Promise<any> =>
    fetchAPI(`/api/v1/impacts/instructions/${instructionId}/status?status=${status}`, { method: 'PATCH' }),
};


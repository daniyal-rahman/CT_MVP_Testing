// Purpose: TypeScript types matching backend schemas
// CRITICAL: Keep in sync with backend schemas

export enum AmendmentStatus {
  UPLOADED = 'uploaded',
  PARSING = 'parsing',
  PARSED = 'parsed',
  ANALYSIS_COMPLETE = 'analysis_complete',
  ERROR = 'error',
}

export interface Amendment {
  id: string;
  filename: string;
  file_size_bytes: number;
  file_type: string;
  protocol_number?: string;
  protocol_version_old?: string;
  protocol_version_new?: string;
  status: AmendmentStatus;
  created_at: string;
}

export interface AmendmentList {
  amendments: Amendment[];
  total: number;
}



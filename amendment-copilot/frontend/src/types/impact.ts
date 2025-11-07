// Purpose: TypeScript types for impact data

export enum SystemType {
  EDC = 'edc',
  IRT = 'irt',
  ETMF = 'etmf',
  TRAINING = 'training',
  ECONSENT = 'econsent',
  ECOA = 'ecoa',
  LMS = 'lms',
  CTMS = 'ctms',
}

export enum ImpactSeverity {
  CRITICAL = 'critical',
  HIGH = 'high',
  MEDIUM = 'medium',
  LOW = 'low',
}

export interface SystemImpact {
  id: string;
  system_type: SystemType;
  system_name: string;
  severity: ImpactSeverity;
  description: string;
  estimated_hours: number;
  instruction_count: number;
  change_id: string;
}

export interface ImpactList {
  amendment_id: string;
  total_impacts: number;
  by_system: Record<string, SystemImpact[]>;
  impacts: SystemImpact[];
}


// Purpose: TypeScript types for instruction data

export enum InstructionStatus {
  PENDING = 'pending',
  IN_PROGRESS = 'in_progress',
  COMPLETED = 'completed',
  BLOCKED = 'blocked',
}

export interface Instruction {
  id: string;
  title: string;
  instruction_text: string;
  copy_paste_content?: string;
  order: number;
  estimated_minutes?: number;
  status: InstructionStatus;
  config_data?: Record<string, any>;
  validation_checklist?: string[];
}

export interface InstructionList {
  impact_id: string;
  instruction_count: number;
  instructions: Instruction[];
}


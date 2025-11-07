'use client';

import { CheckCircle2, Circle, Clock, AlertCircle } from 'lucide-react';
import { cn } from '@/lib/utils';

type WorkflowStage = 'uploaded' | 'parsing' | 'parsed' | 'analyzing' | 'analysis_complete' | 'error';

interface WorkflowTimelineProps {
  currentStage: WorkflowStage;
  className?: string;
}

const stages: Array<{
  key: WorkflowStage;
  label: string;
  description: string;
}> = [
  { key: 'uploaded', label: 'Uploaded', description: 'Document uploaded' },
  { key: 'parsing', label: 'Parsing', description: 'Extracting changes' },
  { key: 'parsed', label: 'Parsed', description: 'Changes identified' },
  { key: 'analyzing', label: 'Analyzing', description: 'Mapping impacts' },
  { key: 'analysis_complete', label: 'Complete', description: 'Ready for implementation' },
];

export function WorkflowTimeline({ currentStage, className }: WorkflowTimelineProps) {
  const getStageIndex = (stage: WorkflowStage): number => {
    return stages.findIndex(s => s.key === stage);
  };

  const currentIndex = getStageIndex(currentStage);
  const isError = currentStage === 'error';

  const getStageStatus = (index: number) => {
    if (isError && index === currentIndex) {
      return 'error';
    }
    if (index < currentIndex) {
      return 'completed';
    }
    if (index === currentIndex && currentStage !== 'error') {
      return 'current';
    }
    return 'pending';
  };

  return (
    <div className={cn('w-full', className)}>
      <div className="flex items-center justify-between relative">
        {/* Progress line */}
        <div className="absolute top-5 left-0 right-0 h-0.5 bg-gray-200 -z-10">
          <div
            className="h-full bg-blue-500 transition-all duration-500"
            style={{
              width: `${(currentIndex / (stages.length - 1)) * 100}%`,
            }}
          />
        </div>

        {/* Stages */}
        {stages.map((stage, index) => {
          const status = getStageStatus(index);
          const isCompleted = status === 'completed';
          const isCurrent = status === 'current';
          const isErrorState = status === 'error';

          return (
            <div key={stage.key} className="flex flex-col items-center flex-1">
              <div className="relative z-10">
                {isCompleted && (
                  <div className="rounded-full bg-blue-500 p-1.5">
                    <CheckCircle2 className="h-5 w-5 text-white" />
                  </div>
                )}
                {isCurrent && !isErrorState && (
                  <div className="rounded-full bg-blue-500 p-1.5 animate-pulse">
                    <Clock className="h-5 w-5 text-white" />
                  </div>
                )}
                {isErrorState && (
                  <div className="rounded-full bg-red-500 p-1.5">
                    <AlertCircle className="h-5 w-5 text-white" />
                  </div>
                )}
                {status === 'pending' && (
                  <div className="rounded-full bg-gray-200 p-1.5">
                    <Circle className="h-5 w-5 text-gray-400" />
                  </div>
                )}
              </div>
              <div className="mt-3 text-center">
                <p
                  className={cn(
                    'text-sm font-semibold',
                    isCompleted || isCurrent ? 'text-blue-600' : 'text-gray-500'
                  )}
                >
                  {stage.label}
                </p>
                <p className="text-xs text-gray-500 mt-0.5">{stage.description}</p>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}


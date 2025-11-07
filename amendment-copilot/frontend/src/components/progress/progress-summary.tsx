'use client';

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { CheckCircle, Clock, AlertCircle } from 'lucide-react';
import type { Instruction } from '@/types/instruction';
import { InstructionStatus } from '@/types/instruction';

interface ProgressSummaryProps {
  instructions: Instruction[];
}

export function ProgressSummary({ instructions }: ProgressSummaryProps) {
  // Calculate counts by status
  const completed = instructions.filter(i => i.status === InstructionStatus.COMPLETED).length;
  const inProgress = instructions.filter(i => i.status === InstructionStatus.IN_PROGRESS).length;
  const pending = instructions.filter(i => i.status === InstructionStatus.PENDING).length;
  const blocked = instructions.filter(i => i.status === InstructionStatus.BLOCKED).length;

  // Calculate time
  const totalMinutes = instructions.reduce((sum, i) => sum + (i.estimated_minutes || 0), 0);
  const completedMinutes = instructions
    .filter(i => i.status === InstructionStatus.COMPLETED)
    .reduce((sum, i) => sum + (i.estimated_minutes || 0), 0);
  
  const remainingMinutes = totalMinutes - completedMinutes;
  const remainingHours = Math.round((remainingMinutes / 60) * 10) / 10;
  
  const completionPercentage = instructions.length > 0
    ? Math.round((completed / instructions.length) * 100)
    : 0;
  
  const timePercentage = totalMinutes > 0
    ? Math.round((completedMinutes / totalMinutes) * 100)
    : 0;

  return (
    <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
      {/* Completed Card */}
      <Card>
        <CardHeader className="pb-2">
          <div className="flex items-center gap-2">
            <CheckCircle className="h-5 w-5 text-green-500" />
            <CardDescription>Completed</CardDescription>
          </div>
          <CardTitle className="text-3xl">{completed}</CardTitle>
          <CardDescription className="pt-1">{completionPercentage}% complete</CardDescription>
        </CardHeader>
      </Card>

      {/* In Progress Card */}
      <Card>
        <CardHeader className="pb-2">
          <div className="flex items-center gap-2">
            <Clock className="h-5 w-5 text-blue-500" />
            <CardDescription>In Progress</CardDescription>
          </div>
          <CardTitle className="text-3xl">{inProgress}</CardTitle>
          <CardDescription className="pt-1">tasks active</CardDescription>
        </CardHeader>
      </Card>

      {/* Pending Card */}
      <Card>
        <CardHeader className="pb-2">
          <div className="flex items-center gap-2">
            <Clock className="h-5 w-5 text-gray-500" />
            <CardDescription>Pending</CardDescription>
          </div>
          <CardTitle className="text-3xl">{pending}</CardTitle>
          <CardDescription className="pt-1">not started</CardDescription>
        </CardHeader>
      </Card>

      {/* Time Remaining Card */}
      <Card>
        <CardHeader className="pb-2">
          <div className="flex items-center gap-2">
            <AlertCircle className="h-5 w-5 text-orange-500" />
            <CardDescription>Time Remaining</CardDescription>
          </div>
          <CardTitle className="text-3xl">{remainingHours}h</CardTitle>
          <CardDescription className="pt-1">{timePercentage}% time complete</CardDescription>
        </CardHeader>
      </Card>
    </div>
  );
}


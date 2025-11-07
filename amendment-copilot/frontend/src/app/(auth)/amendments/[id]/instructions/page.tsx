'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { api } from '@/lib/api-client';
import { InstructionCard } from '@/components/instructions/instruction-card';
import { ProgressSummary } from '@/components/progress/progress-summary';
import type { Instruction } from '@/types/instruction';
import { InstructionStatus } from '@/types/instruction';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Progress } from '@/components/ui/progress';

export default function InstructionsPage() {
  const params = useParams();
  const router = useRouter();
  const amendmentId = params.id as string;

  const [instructions, setInstructions] = useState<Instruction[]>([]);
  const [groupedData, setGroupedData] = useState<{ by_system?: Array<{ system_name: string; system_type: string; instructions: Instruction[] }> }>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadInstructions();
  }, [amendmentId]);

  const loadInstructions = async () => {
    try {
      setLoading(true);
      // Use the new endpoint that gets instructions by amendment_id
      const data = await api.getAmendmentInstructions(amendmentId);
      setInstructions(data.instructions || []);
      setGroupedData(data);
      setError(null);
    } catch (err: any) {
      setError(err.message || 'Failed to load instructions');
    } finally {
      setLoading(false);
    }
  };

  const handleStatusChange = async (instructionId: string, status: InstructionStatus) => {
    try {
      await api.updateInstructionStatus(instructionId, status);
      // Reload instructions to get updated status
      await loadInstructions();
    } catch (err: any) {
      setError(err.message || 'Failed to update status');
    }
  };

  // Calculate progress
  const completedCount = instructions.filter(i => i.status === InstructionStatus.COMPLETED).length;
  const completionPercentage = instructions.length > 0 
    ? Math.round((completedCount / instructions.length) * 100) 
    : 0;

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8 max-w-7xl">
        <p>Loading instructions...</p>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8 max-w-7xl">
      <div className="mb-8">
        <Button variant="outline" onClick={() => router.push(`/amendments/${amendmentId}`)} className="mb-4">
          ← Back to Amendment
        </Button>
        
        <div className="flex justify-between items-start">
          <div>
            <h1 className="text-3xl font-bold">Implementation Instructions</h1>
            <p className="text-gray-600 mt-2">
              Copy-pasteable instructions for each system update
            </p>
          </div>
        </div>
      </div>

      {error && (
        <Alert variant="destructive" className="mb-4">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {instructions.length === 0 ? (
        <Card>
          <CardContent className="py-8 text-center">
            <p className="text-gray-600">
              No instructions found. Generate instructions first from the amendment detail page.
            </p>
          </CardContent>
        </Card>
      ) : (
        <>
          {/* Progress Summary */}
          <div className="mb-6">
            <ProgressSummary instructions={instructions} />
          </div>

          {/* Progress Bar */}
          <div className="mb-6">
            <div className="flex justify-between items-center mb-2">
              <span className="text-sm font-medium">Overall Progress</span>
              <span className="text-sm text-gray-600">
                {completedCount} of {instructions.length} completed ({completionPercentage}%)
              </span>
            </div>
            <Progress value={completionPercentage} className="h-2" />
          </div>

          {/* Instructions by System */}
          <div className="space-y-6">
            {groupedData.by_system && groupedData.by_system.length > 0 ? (
              groupedData.by_system.map((systemGroup) => (
                <div key={systemGroup.system_type}>
                  <h2 className="text-2xl font-semibold mb-4">{systemGroup.system_name}</h2>
                  <div className="space-y-4">
                    {systemGroup.instructions.map((instruction) => (
                      <InstructionCard
                        key={instruction.id}
                        instruction={instruction}
                        onStatusChange={handleStatusChange}
                      />
                    ))}
                  </div>
                </div>
              ))
            ) : (
              <div className="space-y-4">
                {instructions.map((instruction) => (
                  <InstructionCard
                    key={instruction.id}
                    instruction={instruction}
                    onStatusChange={handleStatusChange}
                  />
                ))}
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}


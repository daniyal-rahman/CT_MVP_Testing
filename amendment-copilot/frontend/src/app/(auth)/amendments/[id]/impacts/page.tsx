'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { api } from '@/lib/api-client';
import { ImpactDashboard } from '@/components/impact/impact-dashboard';
import type { SystemImpact } from '@/types/impact';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Alert, AlertDescription } from '@/components/ui/alert';

export default function ImpactsPage() {
  const params = useParams();
  const router = useRouter();
  const amendmentId = params.id as string;

  const [impacts, setImpacts] = useState<SystemImpact[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadImpacts();
  }, [amendmentId]);

  const loadImpacts = async () => {
    try {
      setLoading(true);
      const data = await api.getImpacts(amendmentId);
      setImpacts(data.impacts || []);
      setError(null);
    } catch (err: any) {
      setError(err.message || 'Failed to load impacts');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8 max-w-7xl">
        <p>Loading impacts...</p>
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
            <h1 className="text-3xl font-bold">Impact Analysis</h1>
            <p className="text-gray-600 mt-2">
              Systems and processes affected by this amendment
            </p>
          </div>
          {impacts.length > 0 && (
            <Button onClick={() => router.push(`/amendments/${amendmentId}/instructions`)}>
              View Instructions
            </Button>
          )}
        </div>
      </div>

      {error && (
        <Alert variant="destructive" className="mb-4">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {impacts.length === 0 ? (
        <Card>
          <CardContent className="py-8 text-center">
            <p className="text-gray-600">
              No impacts found. Analyze impacts first from the amendment detail page.
            </p>
          </CardContent>
        </Card>
      ) : (
        <ImpactDashboard impacts={impacts} />
      )}
    </div>
  );
}


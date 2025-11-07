'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { api } from '@/lib/api-client';
import type { Amendment } from '@/types/amendment';
import type { SystemImpact, ImpactList } from '@/types/impact';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { StatsCard } from '@/components/dashboard/stats-card';
import { DiffView } from '@/components/changes/diff-view';
import { WorkflowTimeline } from '@/components/amendment/workflow-timeline';
import { QuickActions } from '@/components/amendment/quick-actions';
import { ImpactDashboard } from '@/components/impact/impact-dashboard';
import { 
  FileText, 
  AlertCircle, 
  Zap, 
  Clock,
  ArrowLeft,
  FileSearch,
  Database,
  Loader2,
  CheckCircle2
} from 'lucide-react';

export default function AmendmentDetailPage() {
  const params = useParams();
  const router = useRouter();
  const amendmentId = params.id as string;

  const [amendment, setAmendment] = useState<Amendment | null>(null);
  const [changes, setChanges] = useState<any[]>([]);
  const [impacts, setImpacts] = useState<SystemImpact[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [processing, setProcessing] = useState(false);

  useEffect(() => {
    loadAmendment();
  }, [amendmentId]);

  const loadAmendment = async () => {
    try {
      setLoading(true);
      const data = await api.getAmendment(amendmentId);
      setAmendment(data);
      
      // Load changes if parsed
      if (data.status === 'parsed' || data.status === 'analysis_complete') {
        const changesData = await api.getChanges(amendmentId);
        setChanges(changesData.changes || []);
      }
      
      // Load impacts if analyzed
      if (data.status === 'analysis_complete') {
        const impactsData = await api.getImpacts(amendmentId);
        setImpacts(impactsData.impacts || []);
      }
      
      setError(null);
    } catch (err: any) {
      setError(err.message || 'Failed to load amendment');
    } finally {
      setLoading(false);
    }
  };

  const handleParse = async () => {
    try {
      setProcessing(true);
      await api.parseAmendment(amendmentId);
      await loadAmendment();
    } catch (err: any) {
      setError(err.message || 'Parsing failed');
    } finally {
      setProcessing(false);
    }
  };

  const handleAnalyzeImpacts = async () => {
    try {
      setProcessing(true);
      await api.analyzeImpacts(amendmentId);
      await loadAmendment();
    } catch (err: any) {
      setError(err.message || 'Impact analysis failed');
    } finally {
      setProcessing(false);
    }
  };

  const handleGenerateInstructions = async () => {
    try {
      setProcessing(true);
      await api.generateAllInstructions(amendmentId);
      await loadAmendment();
    } catch (err: any) {
      setError(err.message || 'Instruction generation failed');
    } finally {
      setProcessing(false);
    }
  };

  // Calculate statistics
  const totalHours = impacts.reduce((sum, impact) => sum + (impact.estimated_hours || 0), 0);
  const systemsAffected = new Set(impacts.map(i => i.system_type)).size;
  const totalInstructions = impacts.reduce((sum, impact) => sum + (impact.instruction_count || 0), 0);

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8 max-w-7xl">
        <div className="flex items-center justify-center min-h-[400px]">
          <div className="text-center">
            <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4 text-blue-500" />
            <p className="text-gray-600">Loading amendment...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error || !amendment) {
    return (
      <div className="container mx-auto px-4 py-8 max-w-7xl">
        <Card className="border-red-200 bg-red-50">
          <CardContent className="py-8 text-center">
            <AlertCircle className="h-12 w-12 text-red-500 mx-auto mb-4" />
            <p className="text-red-600 font-semibold mb-2">Error loading amendment</p>
            <p className="text-sm text-red-600 mb-4">{error || 'Amendment not found'}</p>
            <Button onClick={() => router.push('/amendments')}>Back to List</Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  const getStatusLabel = (status: string) => {
    return status.split('_').map(word => 
      word.charAt(0).toUpperCase() + word.slice(1)
    ).join(' ');
  };

  return (
    <div className="container mx-auto px-4 py-8 max-w-7xl">
      {/* Header */}
      <div className="mb-8">
        <Button 
          variant="outline" 
          onClick={() => router.push('/amendments')} 
          className="mb-4 gap-2"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Amendments
        </Button>
        
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
          <div className="flex-1">
            <div className="flex items-center gap-3 mb-2">
              <div className="p-2 bg-blue-50 rounded-lg">
                <FileText className="h-6 w-6 text-blue-600" />
              </div>
              <div>
                <h1 className="text-3xl font-bold">{amendment.filename}</h1>
                <p className="text-gray-600 mt-1">
                  {amendment.protocol_number || 'No protocol number'}
                  {amendment.protocol_version_old && amendment.protocol_version_new && (
                    <span className="ml-2 px-2 py-0.5 bg-gray-100 rounded text-sm">
                      {amendment.protocol_version_old} → {amendment.protocol_version_new}
                    </span>
                  )}
                </p>
              </div>
            </div>
          </div>
          <Badge className={`${
            amendment.status === 'analysis_complete' 
              ? 'bg-green-500' 
              : amendment.status === 'error'
              ? 'bg-red-500'
              : 'bg-blue-500'
          } text-white px-3 py-1 text-sm`}>
            {getStatusLabel(amendment.status)}
          </Badge>
        </div>
      </div>

      {error && (
        <Alert variant="destructive" className="mb-6">
          <AlertCircle className="h-4 w-4" />
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {/* Dashboard Overview */}
      <div className="mb-8 space-y-6">
        {/* Workflow Timeline */}
        <Card>
          <CardHeader>
            <CardTitle>Processing Workflow</CardTitle>
            <CardDescription>Current status in the amendment processing pipeline</CardDescription>
          </CardHeader>
          <CardContent>
            <WorkflowTimeline currentStage={amendment.status as any} />
          </CardContent>
        </Card>

        {/* Statistics */}
        {(changes.length > 0 || impacts.length > 0) && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <StatsCard
              title="Changes"
              value={changes.length}
              description="Protocol changes"
              icon={FileText}
              iconColor="text-blue-500"
            />
            <StatsCard
              title="Impacts"
              value={impacts.length}
              description="System impacts"
              icon={AlertCircle}
              iconColor="text-orange-500"
            />
            <StatsCard
              title="Systems"
              value={systemsAffected}
              description="Affected systems"
              icon={Database}
              iconColor="text-green-500"
            />
            <StatsCard
              title="Est. Hours"
              value={totalHours}
              description={`${totalInstructions} instructions`}
              icon={Clock}
              iconColor="text-purple-500"
            />
          </div>
        )}

        {/* Quick Actions */}
        <Card>
          <CardHeader>
            <CardTitle>Quick Actions</CardTitle>
            <CardDescription>Process this amendment through the workflow</CardDescription>
          </CardHeader>
          <CardContent>
            <QuickActions
              actions={[
                ...(amendment.status === 'uploaded' ? [{
                  label: 'Parse Amendment',
                  icon: FileSearch,
                  onClick: handleParse,
                  disabled: processing,
                  loading: processing,
                }] : []),
                ...(amendment.status === 'parsed' ? [{
                  label: 'Analyze Impacts',
                  icon: Zap,
                  onClick: handleAnalyzeImpacts,
                  disabled: processing,
                  loading: processing,
                }] : []),
                ...(amendment.status === 'analysis_complete' && impacts.length > 0 ? [{
                  label: 'Generate Instructions',
                  icon: FileText,
                  onClick: handleGenerateInstructions,
                  disabled: processing,
                  loading: processing,
                }] : []),
                ...(amendment.status === 'analysis_complete' && impacts.length > 0 ? [{
                  label: 'View Instructions',
                  icon: CheckCircle2,
                  onClick: () => router.push(`/amendments/${amendmentId}/instructions`),
                  variant: 'outline' as const,
                }] : []),
              ]}
            />
          </CardContent>
        </Card>
      </div>

      {/* Main Content Tabs */}
      <Tabs defaultValue="overview" className="space-y-4">
        <TabsList className="grid w-full grid-cols-3">
          <TabsTrigger value="overview">Overview</TabsTrigger>
          <TabsTrigger value="changes">
            Changes {changes.length > 0 && `(${changes.length})`}
          </TabsTrigger>
          <TabsTrigger value="impacts">
            Impacts {impacts.length > 0 && `(${impacts.length})`}
          </TabsTrigger>
        </TabsList>

        <TabsContent value="overview" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Amendment Details</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid md:grid-cols-2 gap-4">
                <div>
                  <p className="text-sm font-semibold text-gray-600 mb-1">Status</p>
                  <p className="text-lg">{getStatusLabel(amendment.status)}</p>
                </div>
                <div>
                  <p className="text-sm font-semibold text-gray-600 mb-1">Uploaded</p>
                  <p className="text-lg">
                    {new Date(amendment.created_at).toLocaleString('en-US', {
                      year: 'numeric',
                      month: 'long',
                      day: 'numeric',
                      hour: '2-digit',
                      minute: '2-digit'
                    })}
                  </p>
                </div>
                {amendment.protocol_number && (
                  <div>
                    <p className="text-sm font-semibold text-gray-600 mb-1">Protocol Number</p>
                    <p className="text-lg">{amendment.protocol_number}</p>
                  </div>
                )}
                <div>
                  <p className="text-sm font-semibold text-gray-600 mb-1">File Type</p>
                  <p className="text-lg uppercase">{amendment.file_type}</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="changes" className="space-y-4">
          {changes.length === 0 ? (
            <Card>
              <CardContent className="py-12 text-center">
                <FileText className="h-12 w-12 text-gray-300 mx-auto mb-4" />
                <p className="text-gray-600 mb-2">
                  {amendment.status === 'uploaded' 
                    ? 'Parse the amendment to see changes' 
                    : 'No changes found'}
                </p>
                {amendment.status === 'uploaded' && (
                  <Button onClick={handleParse} className="mt-4">
                    Parse Amendment
                  </Button>
                )}
              </CardContent>
            </Card>
          ) : (
            <div className="space-y-4">
              {changes.map((change) => (
                <DiffView
                  key={change.id}
                  sectionTitle={change.section_title}
                  sectionNumber={change.section_number}
                  severity={change.severity}
                  description={change.description}
                  oldText={change.old_text}
                  newText={change.new_text}
                />
              ))}
            </div>
          )}
        </TabsContent>

        <TabsContent value="impacts" className="space-y-4">
          {impacts.length === 0 ? (
            <Card>
              <CardContent className="py-12 text-center">
                <Database className="h-12 w-12 text-gray-300 mx-auto mb-4" />
                <p className="text-gray-600 mb-2">
                  {amendment.status === 'parsed' 
                    ? 'Analyze impacts to see system impacts' 
                    : 'No impacts found'}
                </p>
                {amendment.status === 'parsed' && (
                  <Button onClick={handleAnalyzeImpacts} className="mt-4">
                    Analyze Impacts
                  </Button>
                )}
              </CardContent>
            </Card>
          ) : (
            <ImpactDashboard impacts={impacts} />
          )}
        </TabsContent>
      </Tabs>
    </div>
  );
}

'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { api } from '@/lib/api-client';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { StatsCard } from '@/components/dashboard/stats-card';
import { 
  CheckCircle2, 
  AlertCircle, 
  FileText, 
  Zap, 
  Target, 
  TrendingUp,
  Sparkles,
  ArrowRight,
  Database,
  Server,
  Users
} from 'lucide-react';
import type { AmendmentList } from '@/types/amendment';

export default function Home() {
  const router = useRouter();
  const [health, setHealth] = useState<string>('checking...');
  const [healthStatus, setHealthStatus] = useState<'checking' | 'healthy' | 'error'>('checking');
  const [amendments, setAmendments] = useState<AmendmentList | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.healthCheck()
      .then(data => {
        setHealth(data.status);
        setHealthStatus('healthy');
      })
      .catch(err => {
        setHealth('error: ' + err.message);
        setHealthStatus('error');
      });

    // Load amendments for stats
    api.listAmendments()
      .then(data => {
        setAmendments(data);
      })
      .catch(() => {
        // Ignore errors for stats
      })
      .finally(() => {
        setLoading(false);
      });
  }, []);

  const totalAmendments = amendments?.total || 0;
  const completedAmendments = amendments?.amendments.filter(a => a.status === 'analysis_complete').length || 0;

  return (
    <div className="min-h-screen bg-gradient-to-b from-blue-50 via-white to-gray-50">
      {/* Hero Section */}
      <div className="relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-r from-blue-600/10 to-purple-600/10"></div>
        <div className="container mx-auto px-4 py-20 relative z-10">
          <div className="max-w-5xl mx-auto text-center">
            <div className="inline-flex items-center gap-2 px-4 py-2 bg-blue-100 text-blue-700 rounded-full text-sm font-medium mb-6">
              <Sparkles className="h-4 w-4" />
              Demo Mode: Veeva CTMS Workflow
            </div>
            <h1 className="text-5xl md:text-6xl font-bold mb-6 bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
              Amendment Copilot
            </h1>
            <p className="text-xl md:text-2xl text-gray-700 mb-8 max-w-3xl mx-auto">
              Transform clinical trial amendments into actionable implementation plans. 
              Automate change extraction, impact analysis, and instruction generation.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Button 
                size="lg" 
                className="gap-2 text-lg px-8"
                onClick={() => router.push('/amendments')}
              >
                View Amendments
                <ArrowRight className="h-5 w-5" />
              </Button>
              <Button 
                size="lg" 
                variant="outline"
                className="gap-2 text-lg px-8"
                onClick={() => router.push('/amendments/upload')}
              >
                Upload Amendment
              </Button>
            </div>
          </div>
        </div>
      </div>

      {/* Stats Section */}
      {!loading && totalAmendments > 0 && (
        <div className="container mx-auto px-4 py-8">
          <div className="max-w-6xl mx-auto">
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              <StatsCard
                title="Total Amendments"
                value={totalAmendments}
                description="Protocols tracked"
                icon={FileText}
                iconColor="text-blue-500"
              />
              <StatsCard
                title="Completed"
                value={completedAmendments}
                description="Ready for implementation"
                icon={CheckCircle2}
                iconColor="text-green-500"
              />
              <StatsCard
                title="System Status"
                value={healthStatus === 'healthy' ? 'Online' : 'Offline'}
                description="Backend API"
                icon={healthStatus === 'healthy' ? CheckCircle2 : AlertCircle}
                iconColor={healthStatus === 'healthy' ? 'text-green-500' : 'text-red-500'}
              />
              <StatsCard
                title="Demo Ready"
                value="100%"
                description="Veeva CTMS workflow"
                icon={Target}
                iconColor="text-purple-500"
              />
            </div>
          </div>
        </div>
      )}

      {/* Demo Showcase */}
      <div className="container mx-auto px-4 py-16">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold mb-4">See It In Action</h2>
            <p className="text-lg text-gray-600">
              Watch how Amendment Copilot transforms a Veeva CTMS workflow
            </p>
          </div>

          <Card className="border-2 border-blue-200 bg-gradient-to-br from-blue-50 to-purple-50">
            <CardHeader>
              <div className="flex items-center gap-3 mb-2">
                <div className="p-2 bg-blue-100 rounded-lg">
                  <Server className="h-6 w-6 text-blue-600" />
                </div>
                <div className="flex-1">
                  <CardTitle className="text-2xl">Veeva CTMS Demo Scenario</CardTitle>
                  <CardDescription className="text-base">
                    Protocol ABC-123: v1.0 → v2.0 Amendment
                  </CardDescription>
                </div>
                <Badge className="bg-green-500 text-white px-3 py-1">Live Demo</Badge>
              </div>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="grid md:grid-cols-3 gap-4">
                <div className="p-4 bg-white rounded-lg border">
                  <div className="flex items-center gap-2 mb-2">
                    <FileText className="h-5 w-5 text-blue-500" />
                    <span className="font-semibold">4 Changes</span>
                  </div>
                  <p className="text-sm text-gray-600">Extracted from amendment document</p>
                </div>
                <div className="p-4 bg-white rounded-lg border">
                  <div className="flex items-center gap-2 mb-2">
                    <Database className="h-5 w-5 text-green-500" />
                    <span className="font-semibold">11 Impacts</span>
                  </div>
                  <p className="text-sm text-gray-600">Mapped to affected systems</p>
                </div>
                <div className="p-4 bg-white rounded-lg border">
                  <div className="flex items-center gap-2 mb-2">
                    <Target className="h-5 w-5 text-purple-500" />
                    <span className="font-semibold">4 Instructions</span>
                  </div>
                  <p className="text-sm text-gray-600">Ready-to-use Veeva CTMS steps</p>
                </div>
              </div>

              <div className="flex flex-col sm:flex-row gap-3">
                <Button 
                  className="flex-1 gap-2"
                  onClick={() => {
                    if (amendments?.amendments && amendments.amendments.length > 0) {
                      router.push(`/amendments/${amendments.amendments[0].id}`);
                    } else {
                      router.push('/amendments');
                    }
                  }}
                >
                  View Demo Amendment
                  <ArrowRight className="h-4 w-4" />
                </Button>
                <Button 
                  variant="outline"
                  className="flex-1 gap-2"
                  onClick={() => router.push('/amendments')}
                >
                  Browse All Amendments
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Features Section */}
      <div className="container mx-auto px-4 py-16">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold mb-4">Powerful Features</h2>
            <p className="text-lg text-gray-600">
              Everything you need to manage protocol amendments efficiently
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            <Card className="hover:shadow-lg transition-all hover:-translate-y-1">
              <CardHeader>
                <div className="p-3 bg-blue-100 rounded-lg w-fit mb-3">
                  <FileText className="h-6 w-6 text-blue-600" />
                </div>
                <CardTitle>AI-Powered Parsing</CardTitle>
                <CardDescription>
                  Extract changes from PDF and Word documents using advanced AI
                </CardDescription>
              </CardHeader>
            </Card>

            <Card className="hover:shadow-lg transition-all hover:-translate-y-1">
              <CardHeader>
                <div className="p-3 bg-green-100 rounded-lg w-fit mb-3">
                  <Zap className="h-6 w-6 text-green-600" />
                </div>
                <CardTitle>Impact Analysis</CardTitle>
                <CardDescription>
                  Automatically map changes to affected systems (EDC, IRT, eTMF, CTMS)
                </CardDescription>
              </CardHeader>
            </Card>

            <Card className="hover:shadow-lg transition-all hover:-translate-y-1">
              <CardHeader>
                <div className="p-3 bg-purple-100 rounded-lg w-fit mb-3">
                  <Target className="h-6 w-6 text-purple-600" />
                </div>
                <CardTitle>Instruction Generation</CardTitle>
                <CardDescription>
                  Generate copy-pasteable instructions for each system
                </CardDescription>
              </CardHeader>
            </Card>

            <Card className="hover:shadow-lg transition-all hover:-translate-y-1">
              <CardHeader>
                <div className="p-3 bg-orange-100 rounded-lg w-fit mb-3">
                  <TrendingUp className="h-6 w-6 text-orange-600" />
                </div>
                <CardTitle>Progress Tracking</CardTitle>
                <CardDescription>
                  Track implementation status across all systems in real-time
                </CardDescription>
              </CardHeader>
            </Card>
          </div>
        </div>
      </div>

      {/* System Status */}
      <div className="container mx-auto px-4 py-8">
        <div className="max-w-4xl mx-auto">
          <Card className="border-l-4 border-l-blue-500">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                {healthStatus === 'healthy' && <CheckCircle2 className="h-5 w-5 text-green-500" />}
                {healthStatus === 'error' && <AlertCircle className="h-5 w-5 text-red-500" />}
                System Status
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Backend API</p>
                  <p className="text-lg font-semibold capitalize">{health}</p>
                </div>
                {healthStatus === 'healthy' && (
                  <Badge className="bg-green-500">Connected</Badge>
                )}
                {healthStatus === 'error' && (
                  <Badge className="bg-red-500">Disconnected</Badge>
                )}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}

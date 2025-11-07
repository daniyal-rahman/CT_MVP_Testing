'use client';

import { useEffect, useState, useMemo } from 'react';
import { useRouter } from 'next/navigation';
import { api } from '@/lib/api-client';
import type { Amendment, AmendmentList } from '@/types/amendment';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import { StatsCard } from '@/components/dashboard/stats-card';
import { 
  FileText, 
  Upload, 
  CheckCircle2, 
  Clock, 
  AlertCircle,
  Search,
  Filter,
  ArrowRight,
  FileCheck,
  Loader2
} from 'lucide-react';
import Link from 'next/link';

export default function AmendmentsPage() {
  const router = useRouter();
  const [amendments, setAmendments] = useState<Amendment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('all');

  useEffect(() => {
    loadAmendments();
  }, []);

  const loadAmendments = async () => {
    try {
      setLoading(true);
      const data: AmendmentList = await api.listAmendments();
      setAmendments(data.amendments);
      setError(null);
    } catch (err: any) {
      setError(err.message || 'Failed to load amendments');
    } finally {
      setLoading(false);
    }
  };

  const filteredAmendments = useMemo(() => {
    return amendments.filter(amendment => {
      const matchesSearch = 
        amendment.filename.toLowerCase().includes(searchQuery.toLowerCase()) ||
        amendment.protocol_number?.toLowerCase().includes(searchQuery.toLowerCase()) ||
        '';
      
      const matchesStatus = statusFilter === 'all' || amendment.status === statusFilter;
      
      return matchesSearch && matchesStatus;
    });
  }, [amendments, searchQuery, statusFilter]);

  // Calculate statistics
  const stats = useMemo(() => {
    const total = amendments.length;
    const completed = amendments.filter(a => a.status === 'analysis_complete').length;
    const inProgress = amendments.filter(a => 
      a.status === 'parsing' || a.status === 'parsed'
    ).length;
    const uploaded = amendments.filter(a => a.status === 'uploaded').length;

    return { total, completed, inProgress, uploaded };
  }, [amendments]);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'uploaded':
        return 'bg-gray-500';
      case 'parsing':
        return 'bg-yellow-500';
      case 'parsed':
        return 'bg-blue-500';
      case 'analysis_complete':
        return 'bg-green-500';
      case 'error':
        return 'bg-red-500';
      default:
        return 'bg-gray-500';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'analysis_complete':
        return <CheckCircle2 className="h-4 w-4" />;
      case 'parsing':
      case 'parsed':
        return <Loader2 className="h-4 w-4 animate-spin" />;
      case 'error':
        return <AlertCircle className="h-4 w-4" />;
      default:
        return <Clock className="h-4 w-4" />;
    }
  };

  const getStatusLabel = (status: string) => {
    return status.split('_').map(word => 
      word.charAt(0).toUpperCase() + word.slice(1)
    ).join(' ');
  };

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8 max-w-7xl">
        <div className="flex items-center justify-center min-h-[400px]">
          <div className="text-center">
            <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4 text-blue-500" />
            <p className="text-gray-600">Loading amendments...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="container mx-auto px-4 py-8 max-w-7xl">
        <Card className="border-red-200 bg-red-50">
          <CardContent className="py-8 text-center">
            <AlertCircle className="h-12 w-12 text-red-500 mx-auto mb-4" />
            <p className="text-red-600 font-semibold mb-2">Error loading amendments</p>
            <p className="text-sm text-red-600 mb-4">{error}</p>
            <Button onClick={loadAmendments}>Retry</Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8 max-w-7xl">
      {/* Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-8">
        <div>
          <h1 className="text-4xl font-bold mb-2">Amendments</h1>
          <p className="text-gray-600">Manage protocol amendments and track implementation</p>
        </div>
        <Link href="/amendments/upload">
          <Button size="lg" className="gap-2">
            <Upload className="h-4 w-4" />
            Upload Amendment
          </Button>
        </Link>
      </div>

      {/* Statistics */}
      {amendments.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          <StatsCard
            title="Total Amendments"
            value={stats.total}
            description="All protocols"
            icon={FileText}
            iconColor="text-blue-500"
          />
          <StatsCard
            title="Completed"
            value={stats.completed}
            description="Ready for implementation"
            icon={CheckCircle2}
            iconColor="text-green-500"
          />
          <StatsCard
            title="In Progress"
            value={stats.inProgress}
            description="Being processed"
            icon={Loader2}
            iconColor="text-yellow-500"
          />
          <StatsCard
            title="Uploaded"
            value={stats.uploaded}
            description="Awaiting processing"
            icon={Clock}
            iconColor="text-gray-500"
          />
        </div>
      )}

      {/* Filters and Search */}
      {amendments.length > 0 && (
        <Card className="mb-6">
          <CardContent className="py-4">
            <div className="flex flex-col md:flex-row gap-4">
              <div className="flex-1 relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                <Input
                  placeholder="Search by filename or protocol number..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="pl-10"
                />
              </div>
              <div className="flex gap-2">
                <Button
                  variant={statusFilter === 'all' ? 'default' : 'outline'}
                  size="sm"
                  onClick={() => setStatusFilter('all')}
                >
                  All
                </Button>
                <Button
                  variant={statusFilter === 'analysis_complete' ? 'default' : 'outline'}
                  size="sm"
                  onClick={() => setStatusFilter('analysis_complete')}
                >
                  Completed
                </Button>
                <Button
                  variant={statusFilter === 'parsed' ? 'default' : 'outline'}
                  size="sm"
                  onClick={() => setStatusFilter('parsed')}
                >
                  In Progress
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Amendments List */}
      {amendments.length === 0 ? (
        <Card className="border-2 border-dashed">
          <CardContent className="py-16 text-center">
            <FileText className="h-16 w-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-xl font-semibold mb-2">No amendments yet</h3>
            <p className="text-gray-600 mb-6">Get started by uploading your first protocol amendment</p>
            <Link href="/amendments/upload">
              <Button size="lg" className="gap-2">
                <Upload className="h-4 w-4" />
                Upload Your First Amendment
              </Button>
            </Link>
          </CardContent>
        </Card>
      ) : filteredAmendments.length === 0 ? (
        <Card>
          <CardContent className="py-12 text-center">
            <Filter className="h-12 w-12 text-gray-300 mx-auto mb-4" />
            <p className="text-gray-600 mb-2">No amendments match your filters</p>
            <Button variant="outline" onClick={() => {
              setSearchQuery('');
              setStatusFilter('all');
            }}>
              Clear Filters
            </Button>
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-4">
          {filteredAmendments.map((amendment) => (
            <Card 
              key={amendment.id} 
              className="cursor-pointer hover:shadow-lg transition-all hover:-translate-y-0.5 border-l-4 border-l-blue-500"
              onClick={() => router.push(`/amendments/${amendment.id}`)}
            >
              <CardHeader>
                <div className="flex justify-between items-start">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <div className="p-2 bg-blue-50 rounded-lg">
                        <FileText className="h-5 w-5 text-blue-600" />
                      </div>
                      <div className="flex-1">
                        <CardTitle className="text-lg">{amendment.filename}</CardTitle>
                        <CardDescription className="mt-1">
                          {amendment.protocol_number || 'No protocol number'}
                          {amendment.protocol_version_old && amendment.protocol_version_new && (
                            <span className="ml-2 px-2 py-0.5 bg-gray-100 rounded text-xs">
                              {amendment.protocol_version_old} → {amendment.protocol_version_new}
                            </span>
                          )}
                        </CardDescription>
                      </div>
                    </div>
                  </div>
                  <Badge className={`${getStatusColor(amendment.status)} flex items-center gap-1`}>
                    {getStatusIcon(amendment.status)}
                    {getStatusLabel(amendment.status)}
                  </Badge>
                </div>
              </CardHeader>
              <CardContent>
                <div className="flex justify-between items-center">
                  <p className="text-sm text-gray-600">
                    Uploaded {new Date(amendment.created_at).toLocaleDateString('en-US', {
                      year: 'numeric',
                      month: 'long',
                      day: 'numeric'
                    })}
                  </p>
                  <Button
                    variant="outline"
                    size="sm"
                    className="gap-2"
                    onClick={(e) => {
                      e.stopPropagation();
                      router.push(`/amendments/${amendment.id}`);
                    }}
                  >
                    View Details
                    <ArrowRight className="h-3 w-3" />
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}

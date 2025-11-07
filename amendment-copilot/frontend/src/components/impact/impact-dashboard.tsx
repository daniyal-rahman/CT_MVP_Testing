'use client';

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { AlertCircle, CheckCircle, Database, Server, FileText, Users, Clock } from 'lucide-react';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';
import type { SystemImpact } from '@/types/impact';

interface ImpactDashboardProps {
  impacts: SystemImpact[];
}

export function ImpactDashboard({ impacts }: ImpactDashboardProps) {
  // Calculate summary
  const totalImpacts = impacts.length;
  const systemsAffected = new Set(impacts.map(i => i.system_type)).size;
  const totalHours = impacts.reduce((sum, impact) => sum + (impact.estimated_hours || 0), 0);
  const businessDays = Math.round(totalHours / 8 * 10) / 10; // Round to 1 decimal

  // Group impacts by system
  const bySystem: Record<string, SystemImpact[]> = {};
  impacts.forEach(impact => {
    const key = impact.system_type;
    if (!bySystem[key]) {
      bySystem[key] = [];
    }
    bySystem[key].push(impact);
  });

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical':
        return 'bg-red-500 text-white';
      case 'high':
        return 'bg-orange-500 text-white';
      case 'medium':
        return 'bg-blue-500 text-white';
      case 'low':
        return 'bg-gray-500 text-white';
      default:
        return 'bg-gray-500 text-white';
    }
  };

  const getSeverityIcon = (severity: string) => {
    if (severity === 'critical' || severity === 'high') {
      return <AlertCircle className="h-4 w-4" />;
    }
    return <CheckCircle className="h-4 w-4" />;
  };

  const getSystemIcon = (systemType: string) => {
    switch (systemType.toLowerCase()) {
      case 'edc':
        return <Database className="h-4 w-4" />;
      case 'ctms':
        return <Server className="h-4 w-4" />;
      case 'irt':
        return <FileText className="h-4 w-4" />;
      case 'training':
        return <Users className="h-4 w-4" />;
      default:
        return <Server className="h-4 w-4" />;
    }
  };

  // Prepare chart data
  const systemChartData = Object.entries(bySystem).map(([systemType, systemImpacts]) => ({
    name: systemImpacts[0]?.system_name || systemType,
    value: systemImpacts.length,
    hours: systemImpacts.reduce((sum, impact) => sum + (impact.estimated_hours || 0), 0),
  }));

  const severityChartData = impacts.reduce((acc, impact) => {
    const severity = impact.severity || 'unknown';
    acc[severity] = (acc[severity] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  const severityData = Object.entries(severityChartData).map(([severity, count]) => ({
    name: severity.charAt(0).toUpperCase() + severity.slice(1),
    value: count,
  }));

  const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899'];

  return (
    <div className="space-y-6">
      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card className="hover:shadow-lg transition-shadow">
          <CardHeader className="pb-2">
            <div className="flex items-center justify-between">
              <CardDescription>Total Impacts</CardDescription>
              <AlertCircle className="h-5 w-5 text-blue-500" />
            </div>
            <CardTitle className="text-3xl">{totalImpacts}</CardTitle>
          </CardHeader>
        </Card>
        <Card className="hover:shadow-lg transition-shadow">
          <CardHeader className="pb-2">
            <div className="flex items-center justify-between">
              <CardDescription>Systems Affected</CardDescription>
              <Server className="h-5 w-5 text-green-500" />
            </div>
            <CardTitle className="text-3xl">{systemsAffected}</CardTitle>
          </CardHeader>
        </Card>
        <Card className="hover:shadow-lg transition-shadow">
          <CardHeader className="pb-2">
            <div className="flex items-center justify-between">
              <CardDescription>Estimated Hours</CardDescription>
              <Clock className="h-5 w-5 text-orange-500" />
            </div>
            <CardTitle className="text-3xl">{totalHours}</CardTitle>
            <CardDescription className="pt-1">~{businessDays} business days</CardDescription>
          </CardHeader>
        </Card>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Impacts by System</CardTitle>
            <CardDescription>Distribution of impacts across systems</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={systemChartData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, value }) => `${name}: ${value}`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {systemChartData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Impacts by Severity</CardTitle>
            <CardDescription>Distribution of impact severity levels</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={severityData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, value }) => `${name}: ${value}`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {severityData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* System Impact Cards */}
      <div className="space-y-4">
        {Object.entries(bySystem).map(([systemType, systemImpacts]) => {
          const systemHours = systemImpacts.reduce((sum, impact) => sum + (impact.estimated_hours || 0), 0);
          const systemName = systemImpacts[0]?.system_name || systemType;

          return (
            <Card key={systemType} className="hover:shadow-md transition-shadow">
              <CardHeader>
                <div className="flex justify-between items-start">
                  <div className="flex items-center gap-3">
                    <div className="p-2 bg-blue-50 rounded-lg">
                      {getSystemIcon(systemType)}
                    </div>
                    <div>
                      <CardTitle>{systemName}</CardTitle>
                      <CardDescription>{systemImpacts.length} impact(s) • {systemHours} hours</CardDescription>
                    </div>
                  </div>
                </div>
              </CardHeader>
              <CardContent className="space-y-3">
                {systemImpacts.map((impact) => (
                  <div
                    key={impact.id}
                    className="flex items-start justify-between p-3 border rounded-lg"
                  >
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-1">
                        {getSeverityIcon(impact.severity)}
                        <Badge className={getSeverityColor(impact.severity)}>
                          {impact.severity}
                        </Badge>
                        <span className="text-sm text-gray-600">
                          {impact.estimated_hours}h
                        </span>
                        {impact.instruction_count > 0 && (
                          <span className="text-sm text-gray-600">
                            • {impact.instruction_count} instruction(s)
                          </span>
                        )}
                      </div>
                      <p className="text-sm">{impact.description}</p>
                    </div>
                  </div>
                ))}
              </CardContent>
            </Card>
          );
        })}
      </div>
    </div>
  );
}


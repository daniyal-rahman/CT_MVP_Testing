'use client';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { FileText, AlertCircle, CheckCircle, Info } from 'lucide-react';

interface DiffViewProps {
  oldText?: string;
  newText?: string;
  sectionTitle?: string;
  sectionNumber?: string;
  severity?: string;
  description?: string;
}

export function DiffView({
  oldText,
  newText,
  sectionTitle,
  sectionNumber,
  severity,
  description,
}: DiffViewProps) {
  const getSeverityIcon = (severity?: string) => {
    switch (severity?.toLowerCase()) {
      case 'critical':
        return <AlertCircle className="h-4 w-4 text-red-500" />;
      case 'moderate':
        return <Info className="h-4 w-4 text-yellow-500" />;
      case 'minor':
        return <CheckCircle className="h-4 w-4 text-green-500" />;
      default:
        return <FileText className="h-4 w-4 text-gray-500" />;
    }
  };

  const getSeverityColor = (severity?: string) => {
    switch (severity?.toLowerCase()) {
      case 'critical':
        return 'bg-red-100 text-red-800 border-red-200';
      case 'moderate':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      case 'minor':
        return 'bg-green-100 text-green-800 border-green-200';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  return (
    <Card className="overflow-hidden">
      <CardHeader className="pb-3">
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <div className="flex items-center gap-2 mb-1">
              {getSeverityIcon(severity)}
              <CardTitle className="text-lg">{sectionTitle || 'Change'}</CardTitle>
            </div>
            {sectionNumber && (
              <p className="text-sm text-gray-600">Section {sectionNumber}</p>
            )}
            {description && (
              <p className="text-sm text-gray-700 mt-2">{description}</p>
            )}
          </div>
          {severity && (
            <Badge className={getSeverityColor(severity)}>
              {severity}
            </Badge>
          )}
        </div>
      </CardHeader>
      <CardContent>
        <div className="grid md:grid-cols-2 gap-4">
          {oldText && (
            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <div className="h-2 w-2 rounded-full bg-red-500"></div>
                <span className="text-xs font-semibold text-red-700 uppercase">Old Version</span>
              </div>
              <div className="p-4 bg-red-50 border border-red-200 rounded-lg">
                <p className="text-sm text-gray-800 whitespace-pre-wrap">{oldText}</p>
              </div>
            </div>
          )}
          {newText && (
            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <div className="h-2 w-2 rounded-full bg-green-500"></div>
                <span className="text-xs font-semibold text-green-700 uppercase">New Version</span>
              </div>
              <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
                <p className="text-sm text-gray-800 whitespace-pre-wrap">{newText}</p>
              </div>
            </div>
          )}
          {!oldText && !newText && (
            <div className="col-span-2 text-center py-8 text-gray-500">
              No text changes available
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
}


'use client';

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { LucideIcon } from 'lucide-react';
import { cn } from '@/lib/utils';

interface StatsCardProps {
  title: string;
  value: string | number;
  description?: string;
  icon: LucideIcon;
  iconColor?: string;
  trend?: {
    value: number;
    label: string;
    isPositive?: boolean;
  };
  className?: string;
}

export function StatsCard({
  title,
  value,
  description,
  icon: Icon,
  iconColor = 'text-blue-500',
  trend,
  className,
}: StatsCardProps) {
  return (
    <Card className={cn('hover:shadow-lg transition-shadow', className)}>
      <CardHeader className="pb-2">
        <div className="flex items-center justify-between">
          <CardDescription className="text-sm font-medium">{title}</CardDescription>
          <Icon className={cn('h-5 w-5', iconColor)} />
        </div>
      </CardHeader>
      <CardContent>
        <div className="space-y-1">
          <CardTitle className="text-3xl font-bold">{value}</CardTitle>
          {description && (
            <CardDescription className="text-xs">{description}</CardDescription>
          )}
          {trend && (
            <div className={cn(
              'text-xs flex items-center gap-1',
              trend.isPositive ? 'text-green-600' : 'text-gray-600'
            )}>
              <span>{trend.isPositive ? '↑' : '↓'}</span>
              <span>{trend.value} {trend.label}</span>
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
}


'use client';

import { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { CopyButton } from './copy-button';
import type { Instruction } from '@/types/instruction';
import { InstructionStatus } from '@/types/instruction';
import { Copy, Check } from 'lucide-react';

interface InstructionCardProps {
  instruction: Instruction;
  onStatusChange?: (instructionId: string, status: InstructionStatus) => void;
}

export function InstructionCard({ instruction, onStatusChange }: InstructionCardProps) {
  const [copiedCodeBlock, setCopiedCodeBlock] = useState<string | null>(null);

  const getStatusColor = (status: InstructionStatus) => {
    switch (status) {
      case InstructionStatus.COMPLETED:
        return 'bg-green-500';
      case InstructionStatus.IN_PROGRESS:
        return 'bg-blue-500';
      case InstructionStatus.BLOCKED:
        return 'bg-red-500';
      default:
        return 'bg-gray-500';
    }
  };

  const handleCopyCodeBlock = async (code: string) => {
    await navigator.clipboard.writeText(code);
    setCopiedCodeBlock(code);
    setTimeout(() => setCopiedCodeBlock(null), 2000);
  };

  const handleStatusChange = (newStatus: InstructionStatus) => {
    if (onStatusChange && instruction.status !== newStatus) {
      onStatusChange(instruction.id, newStatus);
    }
  };

  return (
    <Card>
      <CardHeader>
        <div className="flex justify-between items-start">
          <div className="flex-1">
            <CardTitle>{instruction.title}</CardTitle>
            <CardDescription>
              {instruction.estimated_minutes && `Est. ${instruction.estimated_minutes} min`}
            </CardDescription>
          </div>
          <div className="flex items-center gap-2">
            <Badge className={getStatusColor(instruction.status)}>
              {instruction.status}
            </Badge>
            {instruction.copy_paste_content && (
              <CopyButton text={instruction.copy_paste_content} label="Copy All" />
            )}
          </div>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="prose max-w-none prose-headings:font-semibold prose-p:text-gray-700 prose-ul:list-disc prose-ol:list-decimal">
          <ReactMarkdown
            components={{
              code: ({ node, inline, className, children, ...props }: any) => {
                const match = /language-(\w+)/.exec(className || '');
                const codeString = String(children).replace(/\n$/, '');
                
                if (!inline && match) {
                  return (
                    <div className="relative group">
                      <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity">
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => handleCopyCodeBlock(codeString)}
                          className="h-7 px-2"
                        >
                          {copiedCodeBlock === codeString ? (
                            <>
                              <Check className="h-3 w-3 mr-1" />
                              Copied
                            </>
                          ) : (
                            <>
                              <Copy className="h-3 w-3 mr-1" />
                              Copy
                            </>
                          )}
                        </Button>
                      </div>
                      <pre className="bg-gray-100 rounded p-4 overflow-x-auto">
                        <code className={className} {...props}>
                          {children}
                        </code>
                      </pre>
                    </div>
                  );
                }
                return (
                  <code className={className} {...props}>
                    {children}
                  </code>
                );
              },
            }}
          >
            {instruction.instruction_text}
          </ReactMarkdown>
        </div>

        {instruction.validation_checklist && instruction.validation_checklist.length > 0 && (
          <div className="border-t pt-4">
            <p className="text-sm font-semibold mb-2">Validation Checklist:</p>
            <ul className="list-disc list-inside space-y-1 text-sm">
              {instruction.validation_checklist.map((item, index) => (
                <li key={index}>{item}</li>
              ))}
            </ul>
          </div>
        )}

        {/* Status Actions */}
        <div className="border-t pt-4">
          <p className="text-sm font-semibold mb-2">Mark this task as:</p>
          <div className="flex gap-2">
            {instruction.status !== InstructionStatus.IN_PROGRESS && (
              <Button
                variant="outline"
                size="sm"
                onClick={() => handleStatusChange(InstructionStatus.IN_PROGRESS)}
              >
                In Progress
              </Button>
            )}
            {instruction.status !== InstructionStatus.COMPLETED && (
              <Button
                variant="outline"
                size="sm"
                onClick={() => handleStatusChange(InstructionStatus.COMPLETED)}
              >
                Complete
              </Button>
            )}
            {instruction.status !== InstructionStatus.BLOCKED && (
              <Button
                variant="outline"
                size="sm"
                onClick={() => handleStatusChange(InstructionStatus.BLOCKED)}
              >
                Blocked
              </Button>
            )}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}


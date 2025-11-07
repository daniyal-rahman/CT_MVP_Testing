// Purpose: Drag-and-drop file upload component
// CRITICAL: Proper error handling, loading states

'use client';

import { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { api } from '@/lib/api-client';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Alert, AlertDescription } from '@/components/ui/alert';

interface UploadState {
  uploading: boolean;
  error: string | null;
  success: boolean;
}

export function AmendmentUpload({ onUploadComplete }: {
  onUploadComplete?: (amendmentId: string) => void;
}) {
  const [state, setState] = useState<UploadState>({
    uploading: false,
    error: null,
    success: false,
  });
  
  const [metadata, setMetadata] = useState({
    protocol_number: '',
    protocol_version_old: '',
    protocol_version_new: '',
  });

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    if (acceptedFiles.length === 0) return;
    
    const file = acceptedFiles[0];
    
    setState({ uploading: true, error: null, success: false });
    
    try {
      const metadataToSend = {
        protocol_number: metadata.protocol_number || undefined,
        protocol_version_old: metadata.protocol_version_old || undefined,
        protocol_version_new: metadata.protocol_version_new || undefined,
      };
      
      const result = await api.uploadAmendment(file, metadataToSend);
      
      setState({ uploading: false, error: null, success: true });
      
      // Reset form
      setMetadata({
        protocol_number: '',
        protocol_version_old: '',
        protocol_version_new: '',
      });
      
      // Notify parent
      if (onUploadComplete) {
        onUploadComplete(result.id);
      }
      
    } catch (error: any) {
      setState({
        uploading: false,
        error: error.message || 'Upload failed',
        success: false,
      });
    }
  }, [metadata, onUploadComplete]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'application/msword': ['.doc'],
    },
    maxFiles: 1,
    disabled: state.uploading,
  });

  return (
    <div className="space-y-6">
      {/* Metadata Form */}
      <div className="space-y-4">
        <div>
          <Label htmlFor="protocol_number">Protocol Number (Optional)</Label>
          <Input
            id="protocol_number"
            value={metadata.protocol_number}
            onChange={(e) => setMetadata(m => ({ ...m, protocol_number: e.target.value }))}
            placeholder="e.g., PROTO-123"
          />
        </div>
        
        <div className="grid grid-cols-2 gap-4">
          <div>
            <Label htmlFor="version_old">Old Version</Label>
            <Input
              id="version_old"
              value={metadata.protocol_version_old}
              onChange={(e) => setMetadata(m => ({ ...m, protocol_version_old: e.target.value }))}
              placeholder="e.g., v1.0"
            />
          </div>
          
          <div>
            <Label htmlFor="version_new">New Version</Label>
            <Input
              id="version_new"
              value={metadata.protocol_version_new}
              onChange={(e) => setMetadata(m => ({ ...m, protocol_version_new: e.target.value }))}
              placeholder="e.g., v2.0"
            />
          </div>
        </div>
      </div>

      {/* Dropzone */}
      <div
        {...getRootProps()}
        className={`
          border-2 border-dashed rounded-lg p-12 text-center cursor-pointer
          transition-colors
          ${isDragActive ? 'border-blue-500 bg-blue-50' : 'border-gray-300'}
          ${state.uploading ? 'opacity-50 cursor-not-allowed' : 'hover:border-blue-400'}
        `}
      >
        <input {...getInputProps()} />
        
        {state.uploading ? (
          <p className="text-gray-600">Uploading...</p>
        ) : isDragActive ? (
          <p className="text-blue-600">Drop the file here...</p>
        ) : (
          <div className="space-y-2">
            <p className="text-gray-600">
              Drag & drop an amendment file here, or click to select
            </p>
            <p className="text-sm text-gray-500">
              Supported: PDF, DOCX (max 50MB)
            </p>
          </div>
        )}
      </div>

      {/* Status Messages */}
      {state.error && (
        <Alert variant="destructive">
          <AlertDescription>{state.error}</AlertDescription>
        </Alert>
      )}
      
      {state.success && (
        <Alert>
          <AlertDescription>
            Amendment uploaded successfully! Processing will begin shortly.
          </AlertDescription>
        </Alert>
      )}
    </div>
  );
}



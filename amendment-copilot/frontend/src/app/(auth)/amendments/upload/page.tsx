'use client';

import { useRouter } from 'next/navigation';
import { AmendmentUpload } from '@/components/amendment/amendment-upload';

export default function UploadAmendmentPage() {
  const router = useRouter();

  const handleUploadComplete = (amendmentId: string) => {
    // Redirect to amendment detail page
    router.push(`/amendments/${amendmentId}`);
  };

  return (
    <div className="container mx-auto px-4 py-8 max-w-3xl">
      <div className="mb-8">
        <h1 className="text-3xl font-bold">Upload Amendment</h1>
        <p className="text-gray-600 mt-2">
          Upload a protocol amendment document to begin analysis
        </p>
      </div>

      <AmendmentUpload onUploadComplete={handleUploadComplete} />
    </div>
  );
}



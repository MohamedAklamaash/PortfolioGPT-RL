import { BadgeCheck, Sparkles } from 'lucide-react';
import type { AllocationResult } from '../types';
import { Badge } from './ui/badge';

export function ExplanationCard({ result }: { result: AllocationResult }) {
  return (
    <div className="rounded-xl border border-indigo-100 bg-gradient-to-br from-indigo-50/70 to-white p-5">
      <div className="mb-2 flex items-center justify-between">
        <div className="flex items-center gap-2 text-sm font-semibold text-indigo-900">
          <Sparkles className="h-4 w-4" />
          Decision Rationale
        </div>
        {result.explanation_grounded && (
          <Badge variant="success">
            <BadgeCheck className="h-3.5 w-3.5" />
            Verified vs numbers
          </Badge>
        )}
      </div>
      <p className="text-sm leading-relaxed text-slate-700">{result.explanation}</p>
    </div>
  );
}

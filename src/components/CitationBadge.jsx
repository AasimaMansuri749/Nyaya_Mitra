import React from 'react';
import { BookOpen } from 'lucide-react';

/**
 * CitationBadge — visually shows a legal source citation
 * Props: section (string), act (string), description (string)
 */
export default function CitationBadge({ section, act, description }) {
  return (
    <div
      className="flex items-start gap-2.5 p-3 rounded-xl bg-slate-50 hover:bg-primary-50/50 border border-slate-200/80 hover:border-primary-200 transition-all duration-200 group"
      title={description}
    >
      <div className="w-7 h-7 rounded-lg bg-primary-100 group-hover:bg-primary text-primary group-hover:text-white flex items-center justify-center shrink-0 transition-colors duration-200">
        <BookOpen size={14} />
      </div>
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 flex-wrap mb-0.5">
          <span className="inline-flex items-center px-2 py-0.5 rounded-md text-xs font-bold bg-primary-100 text-primary-800 border border-primary-200/50">
            {section}
          </span>
          <span className="inline-flex items-center px-2 py-0.5 rounded-md text-xs font-medium bg-slate-200/70 text-slate-700">
            {act}
          </span>
        </div>
        {description && (
          <p className="text-xs text-slate-600 leading-relaxed mt-1">
            {description}
          </p>
        )}
      </div>
    </div>
  );
}


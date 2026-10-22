/**
 * CitationBadge.jsx — Legal Citation Display Card
 *
 * Shows a single legal citation (law section reference) as a compact row.
 * Used inside the AI chat bubble to show which laws apply to the user's case.
 *
 * Props:
 *   section    — the law section code, e.g. "Section 66C"
 *   act        — the name of the act, e.g. "IT Act 2000"
 *   description— a plain-English explanation of what the section covers
 *
 * Example:
 *   <CitationBadge
 *     section="Section 318"
 *     act="BNS 2023"
 *     description="Cheating — punishment up to 3 years"
 *   />
 */

import React from 'react';
import { BookOpen } from 'lucide-react'; // Open-book icon used to represent a legal reference

export default function CitationBadge({ section, act, description }) {
  return (
    // The entire card is hoverable — on hover it gets a light accent tint
    // title={description} shows a native browser tooltip on hover
    <div
      className="flex items-start gap-nm-4 p-nm-4 rounded-nm-md bg-nm-bg hover:bg-nm-accent-soft border border-nm-border hover:border-nm-accent transition-colors duration-nm group"
      title={description}
    >
      {/* Icon box — changes from soft accent to solid accent on hover (group-hover) */}
      <div className="w-nm-icon-box h-nm-icon-box rounded-nm-sm bg-nm-accent-soft group-hover:bg-nm-accent text-nm-accent group-hover:text-nm-on-accent flex items-center justify-center shrink-0 transition-colors duration-nm">
        <BookOpen className="nm-icon-sm" />
      </div>

      <div className="flex-1 min-w-0">
        {/* Top row: section code pill + act name pill */}
        <div className="flex items-center gap-nm-3 flex-wrap">
          {/* Section code (e.g. "Section 66C") in an accent pill */}
          <span className="inline-flex items-center px-nm-3 py-nm-0 rounded-nm-sm text-nm-xs font-semibold bg-nm-accent-soft text-nm-accent">
            {section}
          </span>
          {/* Act name (e.g. "IT Act 2000") in a grey pill */}
          <span className="inline-flex items-center px-nm-3 py-nm-0 rounded-nm-sm text-nm-xs font-medium bg-nm-subtle text-nm-text-2">
            {act}
          </span>
        </div>

        {/* Description text (only rendered if description is provided) */}
        {description && (
          <p className="text-nm-xs text-nm-text-2 mt-nm-2">
            {description}
          </p>
        )}
      </div>
    </div>
  );
}

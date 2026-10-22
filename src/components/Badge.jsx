/**
 * Badge.jsx — Reusable Inline Badge/Tag Component
 *
 * Displays a small coloured pill/tag, typically used to label something
 * (e.g. "High Severity", "BNS 2023").
 *
 * Props:
 *   children — the text or content inside the badge
 *   variant  — controls the colour scheme (maps to CSS classes in index.css):
 *               'primary' (default), 'accent', 'info', or 'muted'
 *   className— extra CSS classes (optional)
 *
 * Example:
 *   <Badge variant="accent">Urgent</Badge>
 */

import React from 'react';

export default function Badge({ children, variant = 'primary', className = '' }) {
  // badge and badge-{variant} are custom utility classes defined in index.css
  return (
    <span className={`badge badge-${variant} ${className}`}>
      {children}
    </span>
  );
}

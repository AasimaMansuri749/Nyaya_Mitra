/**
 * Button.jsx — Reusable Button Component
 *
 * Wraps a native HTML <button> with consistent styling based on variant and size.
 * All extra HTML button attributes (onClick, disabled, type, etc.) are forwarded
 * via the ...props spread, so you don't lose native button functionality.
 *
 * Props:
 *   children — label text or icon(s) inside the button
 *   variant  — visual style:
 *               'primary'   (default) — filled blue
 *               'secondary'           — outlined
 *               'accent'              — orange/red alert style
 *               'ghost'               — transparent background
 *   size     — 'sm' | 'md' (default) | 'lg'
 *   className— extra CSS classes appended to the button
 *   ...props — any native <button> props (onClick, disabled, type, etc.)
 *
 * Example:
 *   <Button variant="accent" size="lg" onClick={handleSubmit}>
 *     Submit
 *   </Button>
 */

import React from 'react';

export default function Button({
  children,
  variant  = 'primary', // Default variant
  size     = 'md',      // Default size
  className= '',
  ...props              // Capture everything else (onClick, disabled, type, etc.)
}) {
  // Build the base class string from the variant (e.g. 'btn-primary')
  // These classes are defined in index.css
  const base = 'btn-' + variant;

  // Extra padding/font-size classes for non-default sizes
  // 'md' has no extra classes — its styles come entirely from the btn-{variant} class
  const sizes = {
    sm: 'text-sm px-4 py-2',
    md: '',
    lg: 'text-lg px-8 py-4',
  };

  return (
    // Merge: base class + size class + any extra classes passed by the caller
    <button className={`${base} ${sizes[size]} ${className}`} {...props}>
      {children}
    </button>
  );
}

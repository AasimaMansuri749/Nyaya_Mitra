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
 *   size     — 'sm' (36px) | 'md' (40px, default) | 'lg' (44px)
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
  // 'md' (40px) has no extra classes — its styles come entirely from the btn-{variant} class
  // These utilities override the base button's min-height / padding / font size
  const sizes = {
    sm: 'min-h-[36px] px-4 py-1.5 text-[13px]',
    md: '',
    lg: 'min-h-[44px] px-6 py-2.5 text-[15px]',
  };

  return (
    // Merge: base class + size class + any extra classes passed by the caller
    <button className={`${base} ${sizes[size]} ${className}`} {...props}>
      {children}
    </button>
  );
}

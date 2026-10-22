/**
 * MarkdownText.jsx — Tiny, safe markdown renderer for AI replies
 *
 * Supports just what chat answers need:
 *   - paragraphs (blank-line separated, single line breaks kept)
 *   - bullet lists ("- item", "* item") and numbered lists ("1. item")
 *   - **bold** and `inline code`
 *   - fenced code blocks (``` ... ```)
 *
 * It only builds React elements (never raw HTML), so message text can't
 * inject markup. Styling uses the Ask Nyaya "nm-*" tokens.
 *
 * Props:
 *   text — the markdown string to render
 */

import React from 'react';

// Matches a bullet ("- x", "* x", "• x") or numbered ("1. x", "1) x") list line
const BULLET = /^\s*[-*•]\s+(.*)$/;
const NUMBER = /^\s*\d+[.)]\s+(.*)$/;

/**
 * renderInline — turns **bold** and `code` inside one line of text into elements.
 */
function renderInline(text, keyPrefix) {
  return text.split(/(\*\*[^*]+\*\*|`[^`]+`)/g).map((part, i) => {
    const key = `${keyPrefix}-${i}`;
    if (part.startsWith('**') && part.endsWith('**') && part.length > 4) {
      return <strong key={key} className="font-semibold text-nm-text">{part.slice(2, -2)}</strong>;
    }
    if (part.startsWith('`') && part.endsWith('`') && part.length > 2) {
      return (
        <code key={key} className="px-nm-1 py-nm-0 rounded-nm-sm bg-nm-subtle border border-nm-border font-mono text-nm-sm">
          {part.slice(1, -1)}
        </code>
      );
    }
    return part;
  });
}

/**
 * parseBlocks — splits the text into paragraph / list / code blocks.
 */
function parseBlocks(text) {
  const blocks = [];
  const lines = text.split('\n');
  let i = 0;

  while (i < lines.length) {
    const line = lines[i];

    if (line.trim() === '') { i++; continue; } // skip blank lines

    // Fenced code block
    if (line.trim().startsWith('```')) {
      const code = [];
      i++;
      while (i < lines.length && !lines[i].trim().startsWith('```')) code.push(lines[i++]);
      i++; // closing fence
      blocks.push({ type: 'code', content: code.join('\n') });
      continue;
    }

    // List (bullet or numbered) — consecutive matching lines
    const listRe = BULLET.test(line) ? BULLET : NUMBER.test(line) ? NUMBER : null;
    if (listRe) {
      const items = [];
      while (i < lines.length && listRe.test(lines[i])) items.push(lines[i++].match(listRe)[1]);
      blocks.push({ type: listRe === BULLET ? 'ul' : 'ol', items });
      continue;
    }

    // Paragraph — until a blank line, list or fence starts
    const para = [];
    while (
      i < lines.length &&
      lines[i].trim() !== '' &&
      !lines[i].trim().startsWith('```') &&
      !BULLET.test(lines[i]) &&
      !NUMBER.test(lines[i])
    ) para.push(lines[i++]);
    blocks.push({ type: 'p', lines: para });
  }

  return blocks;
}

export default function MarkdownText({ text }) {
  const blocks = parseBlocks(text || '');

  return (
    <div className="space-y-nm-5 break-words">
      {blocks.map((block, b) => {
        if (block.type === 'code') {
          return (
            <pre key={b} className="bg-nm-subtle border border-nm-border rounded-nm-md p-nm-5 overflow-x-auto text-nm-sm font-mono text-nm-text">
              <code>{block.content}</code>
            </pre>
          );
        }
        if (block.type === 'ul' || block.type === 'ol') {
          const List = block.type;
          return (
            <List key={b} className={`${block.type === 'ul' ? 'list-disc' : 'list-decimal'} pl-nm-8 space-y-nm-2 marker:text-nm-muted`}>
              {block.items.map((item, k) => <li key={k}>{renderInline(item, `${b}-${k}`)}</li>)}
            </List>
          );
        }
        return (
          <p key={b}>
            {block.lines.map((ln, k) => (
              <React.Fragment key={k}>
                {k > 0 && <br />}
                {renderInline(ln, `${b}-${k}`)}
              </React.Fragment>
            ))}
          </p>
        );
      })}
    </div>
  );
}

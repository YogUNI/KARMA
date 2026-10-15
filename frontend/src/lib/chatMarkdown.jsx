/**
 * Renderer Markdown minimal untuk balasan asisten chat KARMA.
 *
 * Sengaja tidak memakai dependensi (aturan AGENTS.md #8) dan tidak memakai
 * dangerouslySetInnerHTML: keluaran LLM diperlakukan sebagai teks tak tepercaya,
 * jadi setiap potongan dirender sebagai node React (otomatis ter-escape).
 *
 * Yang didukung (sesuai format yang diminta prompts/chatbot_v1.txt):
 *   **tebal**, *miring*, `kode`, daftar "-"/"*"/"•", daftar bernomor "1." / "1)",
 *   sub-butir berindentasi di bawah butir daftar, paragraf, dan baris baru.
 */

const INLINE_PATTERN = /(\*\*[^*\n]+\*\*|`[^`\n]+`|\*[^*\n]+\*)/g;

function renderInline(text, keyPrefix) {
  const nodes = [];
  let lastIndex = 0;
  let count = 0;
  let match;
  INLINE_PATTERN.lastIndex = 0;

  while ((match = INLINE_PATTERN.exec(text)) !== null) {
    if (match.index > lastIndex) nodes.push(text.slice(lastIndex, match.index));
    const token = match[0];
    const key = `${keyPrefix}-${count++}`;

    if (token.startsWith('**')) {
      // Isi tebal boleh memuat `kode` (mis. **`KRM-8A2F`**), jadi parse ulang tanpa tebal.
      const inner = token.slice(2, -2);
      nodes.push(
        <strong key={key} className="font-semibold text-[#070e1e]">
          {inner.includes('`') ? renderCodeOnly(inner, key) : inner}
        </strong>
      );
    } else if (token.startsWith('`')) {
      nodes.push(
        <code
          key={key}
          className="rounded bg-[#f3ede2] px-1 py-0.5 text-[0.92em] text-[#3d3020] font-mono"
        >
          {token.slice(1, -1)}
        </code>
      );
    } else {
      nodes.push(<em key={key}>{token.slice(1, -1)}</em>);
    }
    lastIndex = match.index + token.length;
  }

  if (lastIndex < text.length) nodes.push(text.slice(lastIndex));
  return nodes;
}

function renderCodeOnly(text, keyPrefix) {
  return text.split(/(`[^`]+`)/g).map((part, i) =>
    part.startsWith('`') && part.endsWith('`') ? (
      <code key={`${keyPrefix}-c${i}`} className="rounded bg-[#f3ede2] px-1 py-0.5 font-mono text-[0.92em]">
        {part.slice(1, -1)}
      </code>
    ) : (
      part
    )
  );
}

const BULLET = /^(\s*)[-*•]\s+(.*)$/;
const NUMBERED = /^(\s*)\d+[.)]\s+(.*)$/;

/** Mengubah teks menjadi daftar blok: { type: 'p' | 'ul' | 'ol', ... } */
export function parseBlocks(source) {
  const lines = String(source || '').replace(/\r\n?/g, '\n').split('\n');
  const blocks = [];
  let paragraph = [];

  const flushParagraph = () => {
    if (paragraph.length) {
      blocks.push({ type: 'p', lines: paragraph });
      paragraph = [];
    }
  };

  for (const line of lines) {
    if (!line.trim()) {
      flushParagraph();
      continue;
    }

    const bullet = line.match(BULLET);
    const numbered = line.match(NUMBERED);
    const listMatch = numbered || bullet;

    if (listMatch) {
      const indent = listMatch[1].length;
      const type = numbered ? 'ol' : 'ul';
      const content = listMatch[2];
      const last = blocks[blocks.length - 1];
      flushParagraph();

      // Butir berindentasi di bawah daftar sebelumnya = sub-butir.
      if (indent >= 2 && last && (last.type === 'ul' || last.type === 'ol') && last.items.length) {
        last.items[last.items.length - 1].children.push(content);
        continue;
      }
      if (last && last.type === type && paragraph.length === 0) {
        last.items.push({ text: content, children: [] });
      } else {
        blocks.push({ type, items: [{ text: content, children: [] }] });
      }
      continue;
    }

    // Baris teks berindentasi tepat setelah butir daftar = lanjutan butir tersebut.
    const last = blocks[blocks.length - 1];
    if (/^\s{2,}/.test(line) && last && (last.type === 'ul' || last.type === 'ol') && paragraph.length === 0) {
      const item = last.items[last.items.length - 1];
      item.text = `${item.text} ${line.trim()}`;
      continue;
    }

    paragraph.push(line.trim());
  }

  flushParagraph();
  return blocks;
}

export function ChatMarkdown({ text }) {
  const blocks = parseBlocks(text);

  return (
    <div className="space-y-2.5">
      {blocks.map((block, bi) => {
        if (block.type === 'p') {
          return (
            <p key={bi}>
              {block.lines.map((line, li) => (
                <span key={li}>
                  {li > 0 && <br />}
                  {renderInline(line, `p${bi}-${li}`)}
                </span>
              ))}
            </p>
          );
        }

        const ListTag = block.type;
        return (
          <ListTag
            key={bi}
            className={`space-y-1.5 pl-5 ${block.type === 'ol' ? 'list-decimal' : 'list-disc'} marker:text-[#8a6a2b]`}
          >
            {block.items.map((item, ii) => (
              <li key={ii} className="pl-0.5">
                {renderInline(item.text, `l${bi}-${ii}`)}
                {item.children.length > 0 && (
                  <ul className="mt-1 space-y-1 pl-4 list-[circle] marker:text-[#b9a27a]">
                    {item.children.map((child, ci) => (
                      <li key={ci}>{renderInline(child, `l${bi}-${ii}-${ci}`)}</li>
                    ))}
                  </ul>
                )}
              </li>
            ))}
          </ListTag>
        );
      })}
    </div>
  );
}

<script lang="ts">
  import { onMount } from 'svelte';
  import { marked, Renderer } from 'marked';
  import guideSource from '../../docs/iris-stack.md?raw';

  const owner = 'npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm';
  const sourceUrl = `https://git.iris.to/#/${owner}/iris-stack`;
  const activeHeadingOffset = 24;
  const scrollPositionTolerance = 1;
  let tocOpen = false;
  let activeTocId = '';
  let enhanced = false;

  function plainHeading(markdown: string): string {
    return markdown
      .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
      .replace(/[`*_~]/g, '')
      .trim();
  }

  function slugify(value: string): string {
    return plainHeading(value)
      .replace(/^\d+(?:\.\d+)*[.)]?\s+/, '')
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/(^-|-$)/g, '');
  }

  const headings = [...guideSource.matchAll(/^(#{2,3}) (.+)$/gm)]
    .map((match) => ({
      level: match[1].length,
      label: plainHeading(match[2]),
      id: slugify(match[2]),
    }))
    .filter((heading) => heading.label !== 'A Freedom Tech Toolkit');

  const chapters = headings
    .filter((heading) => heading.level === 2)
    .map((heading, index, topLevel) => {
      const start = headings.indexOf(heading) + 1;
      const next = topLevel[index + 1];
      const end = next ? headings.indexOf(next) : headings.length;
      return { ...heading, children: headings.slice(start, end) };
    });

  const markdown = guideSource
    .replace(/^(#{2,3}) (.+)$/gm, (_, marks: string, heading: string) => `${marks} <span class="heading-anchor" id="${slugify(heading)}"></span>${heading}`)
    .replace(/\]\(\.\.\/stack\.json\)/g, '](./stack.json)')
    .replace(/\]\(\.\.\/site\/decentralize\/index\.html\)/g, '](./decentralize/)')
    .replace(/\]\(integration-lab\.md\)/g, '](./docs/integration-lab.md)');

  function escapeHtml(value: string): string {
    return value.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  const renderer = new Renderer();
  renderer.table = function ({ header, rows }) {
    const labels = header.map((cell) => escapeHtml(plainHeading(cell.text)));
    const headings = header.map((cell) => `<th scope="col">${this.parser.parseInline(cell.tokens)}</th>`).join('');
    const body = rows.map((row) => `<tr>${row.map((cell, index) => `<td data-label="${labels[index]}"><span class="table-cell-label" aria-hidden="true">${labels[index]}</span><span class="table-cell-value">${this.parser.parseInline(cell.tokens)}</span></td>`).join('')}</tr>`).join('\n');
    return `<table><thead><tr>${headings}</tr></thead><tbody>${body}</tbody></table>`;
  };

  const documentHtml = (marked.parse(markdown, { gfm: true, renderer }) as string)
    .replace('<h1>', '<h1><img class="title-icon" src="./favicon.svg" alt="" />');

  function selectToc(id: string): void {
    activeTocId = id;
    tocOpen = false;
  }

  function updateActiveToc(): void {
    const anchors = [...document.querySelectorAll<HTMLElement>('.heading-anchor')];
    let nextActiveId = anchors[0]?.id ?? '';

    if (window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 1) {
      activeTocId = anchors.at(-1)?.id ?? nextActiveId;
      return;
    }

    for (const anchor of anchors) {
      const anchorTop = anchor.getBoundingClientRect().top;
      if (anchorTop > activeHeadingOffset + scrollPositionTolerance) break;
      nextActiveId = anchor.id;
    }

    activeTocId = nextActiveId;
  }

  onMount(() => {
    enhanced = true;
    let scrollFrame = 0;
    const onScroll = () => {
      if (scrollFrame) return;
      scrollFrame = window.requestAnimationFrame(() => {
        scrollFrame = 0;
        updateActiveToc();
      });
    };

    window.addEventListener('scroll', onScroll, { passive: true });
    updateActiveToc();

    const targetId = decodeURIComponent(window.location.hash.slice(1));
    if (targetId) {
      void document.fonts.ready.then(() => {
        window.requestAnimationFrame(() => {
          document.getElementById(targetId)?.parentElement?.scrollIntoView({
            behavior: 'instant',
            block: 'start',
          });
          updateActiveToc();
        });
      });
    }

    return () => {
      window.removeEventListener('scroll', onScroll);
      if (scrollFrame) window.cancelAnimationFrame(scrollFrame);
    };
  });
</script>

<svelte:head>
  <meta name="robots" content="index,follow" />
</svelte:head>

<a class="skip-link" href="#document">Skip to document</a>

<main id="top" class="doc-layout mx-auto max-w-6xl px-5" class:enhanced>
  <aside>
    <nav aria-label="Table of contents">
      <button class="toc-toggle" type="button" aria-expanded={tocOpen} aria-controls="table-of-contents" onclick={() => (tocOpen = !tocOpen)}>Contents</button>
      <ol id="table-of-contents" class:toc-open={tocOpen}>
        {#each chapters as chapter}
          <li>
            <a href={`#${chapter.id}`} class:active={activeTocId === chapter.id} aria-current={activeTocId === chapter.id ? 'location' : undefined} onclick={() => selectToc(chapter.id)}>{chapter.label}</a>
            {#if chapter.children.length}
              <ol>
                {#each chapter.children as heading}
                  <li><a href={`#${heading.id}`} class:active={activeTocId === heading.id} aria-current={activeTocId === heading.id ? 'location' : undefined} onclick={() => selectToc(heading.id)}>{heading.label}</a></li>
                {/each}
              </ol>
            {/if}
          </li>
        {/each}
      </ol>
    </nav>
  </aside>

  <article id="document" class="markdown" tabindex="-1">
    {@html documentHtml}
  </article>
</main>

<footer class="mx-auto max-w-6xl px-5">
  <a href={sourceUrl} target="_blank" rel="noreferrer">Source ↗</a>
  <a href="./docs/iris-stack.md">Markdown</a>
  <a href="./stack.json">Ownership map</a>
</footer>

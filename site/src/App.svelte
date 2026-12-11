<script lang="ts">
  import { onMount, tick } from 'svelte';
  import { marked, Renderer } from 'marked';
  import guideSource from '../../docs/iris-stack.md?raw';

  const owner = 'npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm';
  const sourceUrl = `https://git.iris.to/#/${owner}/iris-stack`;
  const scrollPositionTolerance = 1;
  let tocOpen = false;
  let activeTocId = '';
  let enhanced = false;
  let contents: HTMLElement;
  let toggle: HTMLButtonElement;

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
    .map(([, marks, source]) => {
      const label = plainHeading(source);
      const number = label.match(/^\d+(?:\.\d+)*\.?\s+/)?.[0] ?? '';
      return {
        level: marks.length,
        number: number.trim(),
        title: label.slice(number.length),
        id: slugify(source),
      };
    })
    .filter((heading) => heading.title !== 'A Freedom Tech Toolkit');

  const chapters = headings
    .filter((heading) => heading.level === 2)
    .map((heading, index, topLevel) => {
      const start = headings.indexOf(heading) + 1;
      const next = topLevel[index + 1];
      const end = next ? headings.indexOf(next) : headings.length;
      return { ...heading, children: headings.slice(start, end) };
    });

  $: activeChapter = chapters.find((chapter) =>
    chapter.id === activeTocId || chapter.children.some((item) => item.id === activeTocId)
  );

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

  function dismissOutside(event: Event): void {
    if (tocOpen && event.target instanceof Node && !toggle.parentElement?.contains(event.target)) {
      tocOpen = false;
    }
  }

  // Scroll just the contents pane, leaving the reader's position untouched.
  async function revealCurrent(): Promise<void> {
    await tick();
    const active = contents.querySelector('[aria-current]');
    if (!active || !active.getClientRects().length) return;
    const pane = contents.scrollHeight > contents.clientHeight ? contents : contents.parentElement!;
    const bounds = pane.getBoundingClientRect();
    const link = active.getBoundingClientRect();
    if (link.top < bounds.top || link.bottom > bounds.bottom) {
      pane.scrollTop += link.top - bounds.top - pane.clientHeight / 2;
    }
  }

  function updateActiveToc(anchors: HTMLElement[]): void {
    if (!anchors.length) return;
    const offset = parseFloat(getComputedStyle(anchors[0]).scrollMarginTop);
    let nextActiveId = anchors[0].id;

    if (window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 1) {
      nextActiveId = anchors.at(-1)?.id ?? nextActiveId;
    } else {
      for (const anchor of anchors) {
        if (anchor.getBoundingClientRect().top > offset + scrollPositionTolerance) break;
        nextActiveId = anchor.id;
      }
    }

    if (nextActiveId !== activeTocId) {
      activeTocId = nextActiveId;
      if (!tocOpen) void revealCurrent();
    }
  }

  onMount(() => {
    enhanced = true;
    const anchors = [...document.querySelectorAll<HTMLElement>('.heading-anchor')];
    let scrollFrame = 0;
    const onScroll = () => {
      if (scrollFrame) return;
      scrollFrame = window.requestAnimationFrame(() => {
        scrollFrame = 0;
        updateActiveToc(anchors);
      });
    };

    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    updateActiveToc(anchors);

    const target = document.getElementById(window.location.hash.slice(1));
    if (target === contents) {
      tocOpen = true;
    } else if (target?.classList.contains('heading-anchor')) {
      void document.fonts.ready.then(() => {
        window.requestAnimationFrame(() => {
          target.scrollIntoView({
            behavior: 'instant',
            block: 'start',
          });
          updateActiveToc(anchors);
        });
      });
    }

    return () => {
      window.removeEventListener('scroll', onScroll);
      window.removeEventListener('resize', onScroll);
      if (scrollFrame) window.cancelAnimationFrame(scrollFrame);
    };
  });
</script>

<svelte:head>
  <meta name="robots" content="index,follow" />
</svelte:head>

<svelte:window
  onkeydown={(event) => {
    if (tocOpen && event.key === 'Escape') {
      tocOpen = false;
      toggle.focus({ preventScroll: true });
    }
  }}
  onclick={dismissOutside}
  onfocusin={dismissOutside}
/>

<a class="skip-link" href="#document">Skip to document</a>

<main id="top" class="doc-layout" class:enhanced>
  <a class="toc-shortcut" href="#table-of-contents">Contents <span aria-hidden="true">↓</span></a>
  <aside>
    <nav aria-label="Table of contents">
      <div class="toc-label">Contents</div>
      <button
        bind:this={toggle}
        class="toc-toggle"
        type="button"
        aria-expanded={tocOpen}
        aria-controls="table-of-contents"
        onclick={() => {
          tocOpen = !tocOpen;
          if (tocOpen) void revealCurrent();
        }}
      >
        Contents
        <span aria-hidden="true">{activeChapter?.title ?? ''}</span>
        <span aria-hidden="true">{tocOpen ? '−' : '+'}</span>
      </button>
      <ol bind:this={contents} id="table-of-contents" class:toc-open={tocOpen}>
        {#each chapters as chapter}
          <li>
            <a href={`#${chapter.id}`} aria-current={activeTocId === chapter.id ? 'location' : undefined} onclick={() => selectToc(chapter.id)}>
              <span>{chapter.number}</span> {chapter.title}
            </a>
            {#if chapter.children.length}
              <ol>
                {#each chapter.children as heading}
                  <li>
                    <a href={`#${heading.id}`} aria-current={activeTocId === heading.id ? 'location' : undefined} onclick={() => selectToc(heading.id)}>
                      <span>{heading.number}</span> {heading.title}
                    </a>
                  </li>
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

<footer>
  <a href={sourceUrl} target="_blank" rel="noreferrer">Source ↗</a>
  <a href="./docs/iris-stack.md">Markdown</a>
  <a href="./stack.json">Ownership map</a>
</footer>

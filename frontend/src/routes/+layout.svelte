<script lang="ts">
	import type { Snippet } from 'svelte';
	import { page } from '$app/state';

	let { children }: { children: Snippet } = $props();
</script>

<div class="shell">
	<header class="topbar">
		<div class="container nav-inner">
			<a href="/" class="brand">
				<span class="brand-mark" aria-hidden="true">
					<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
						<path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z" />
						<path d="m3.3 7 8.7 5 8.7-5" />
						<path d="M12 22V12" />
					</svg>
				</span>
				<span class="brand-text">Vereins-Inventar</span>
			</a>

			<nav class="nav-links" aria-label="Hauptnavigation">
				<a href="/" class:active={page.url.pathname === '/'}>Inventarliste</a>
				<a href="/overdue" class:active={page.url.pathname === '/overdue'}>Überfällige Ausleihen</a>
			</nav>

			<a href="/items/new" class="btn btn-primary btn-sm">+ Neuer Gegenstand</a>
		</div>
	</header>

	<main class="container main-content">
		{@render children()}
	</main>
</div>

<style>
	:global(:root) {
		--bg: #f8fafc;
		--surface: #ffffff;
		--surface-subtle: #f1f5f9;
		--border: #e2e8f0;
		--border-strong: #cbd5e1;
		--text: #0f172a;
		--text-muted: #64748b;
		--primary: #2563eb;
		--primary-hover: #1d4ed8;
		--primary-soft: #eff6ff;
		--success: #15803d;
		--success-bg: #dcfce7;
		--warning: #b45309;
		--warning-bg: #fef3c7;
		--danger: #b91c1c;
		--danger-bg: #fee2e2;
		--radius: 10px;
		--radius-sm: 7px;
		--shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.05);
	}

	:global(*, *::before, *::after) {
		box-sizing: border-box;
	}

	:global(body) {
		margin: 0;
		font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
		background: var(--bg);
		color: var(--text);
		line-height: 1.5;
		-webkit-font-smoothing: antialiased;
	}

	:global(h1) {
		font-size: 1.65rem;
		font-weight: 700;
		letter-spacing: -0.02em;
		margin: 0;
		color: var(--text);
	}

	:global(h2) {
		font-size: 1.1rem;
		font-weight: 600;
		margin: 0 0 1rem;
		color: var(--text);
	}

	:global(a) {
		color: var(--primary);
	}

	.shell {
		min-height: 100vh;
		display: flex;
		flex-direction: column;
	}

	.container {
		width: 100%;
		max-width: 1120px;
		margin: 0 auto;
		padding: 0 1.25rem;
	}

	.topbar {
		position: sticky;
		top: 0;
		z-index: 20;
		background: rgba(255, 255, 255, 0.92);
		backdrop-filter: blur(8px);
		border-bottom: 1px solid var(--border);
	}

	.nav-inner {
		min-height: 64px;
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 1rem;
		flex-wrap: wrap;
		padding-top: 0.5rem;
		padding-bottom: 0.5rem;
	}

	.brand {
		display: inline-flex;
		align-items: center;
		gap: 0.65rem;
		text-decoration: none;
		color: var(--text);
		font-weight: 700;
		font-size: 1.05rem;
		letter-spacing: -0.01em;
	}

	.brand-mark {
		width: 34px;
		height: 34px;
		border-radius: 9px;
		background: var(--primary);
		color: white;
		display: inline-flex;
		align-items: center;
		justify-content: center;
	}

	.nav-links {
		display: flex;
		align-items: center;
		gap: 0.35rem;
	}

	.nav-links a {
		color: var(--text-muted);
		text-decoration: none;
		font-size: 0.92rem;
		font-weight: 500;
		padding: 0.45rem 0.8rem;
		border-radius: var(--radius-sm);
		transition: background 0.15s ease, color 0.15s ease;
	}

	.nav-links a:hover {
		background: var(--surface-subtle);
		color: var(--text);
	}

	.nav-links a.active {
		background: var(--primary-soft);
		color: var(--primary);
		font-weight: 600;
	}

	.main-content {
		padding-top: 2rem;
		padding-bottom: 3rem;
		flex: 1;
	}

	:global(.page-header) {
		display: flex;
		justify-content: space-between;
		align-items: flex-end;
		gap: 1rem;
		flex-wrap: wrap;
		margin-bottom: 1.5rem;
	}

	:global(.page-subtitle) {
		margin: 0.25rem 0 0;
		color: var(--text-muted);
		font-size: 0.95rem;
	}

	:global(.card) {
		background: var(--surface);
		border: 1px solid var(--border);
		border-radius: var(--radius);
		padding: 1.35rem;
		box-shadow: var(--shadow-sm);
		margin-bottom: 1.25rem;
	}

	:global(.alert) {
		padding: 0.85rem 1rem;
		border-radius: var(--radius-sm);
		margin-bottom: 1.25rem;
		font-size: 0.92rem;
		font-weight: 500;
		border: 1px solid transparent;
	}

	:global(.alert-error) {
		background: var(--danger-bg);
		color: var(--danger);
		border-color: #fecaca;
	}

	:global(.alert-success) {
		background: var(--success-bg);
		color: var(--success);
		border-color: #bbf7d0;
	}

	:global(.btn) {
		display: inline-flex;
		align-items: center;
		justify-content: center;
		gap: 0.4rem;
		padding: 0.58rem 1rem;
		border-radius: var(--radius-sm);
		border: 1px solid transparent;
		font: inherit;
		font-size: 0.9rem;
		font-weight: 600;
		cursor: pointer;
		text-decoration: none;
		transition: background 0.15s ease, border-color 0.15s ease, color 0.15s ease;
	}

	:global(.btn-sm) {
		padding: 0.45rem 0.85rem;
		font-size: 0.86rem;
	}

	:global(.btn-primary) {
		background: var(--primary);
		color: #ffffff !important;
	}

	:global(.btn-primary:hover:not(:disabled)) {
		background: var(--primary-hover);
	}

	:global(.btn-success) {
		background: #16a34a;
		color: #ffffff !important;
	}

	:global(.btn-success:hover:not(:disabled)) {
		background: #15803d;
	}

	:global(.btn-secondary) {
		background: #ffffff;
		color: var(--text) !important;
		border-color: var(--border-strong);
	}

	:global(.btn-secondary:hover:not(:disabled)) {
		background: var(--surface-subtle);
	}

	:global(.btn-danger-outline) {
		background: #ffffff;
		color: var(--danger) !important;
		border-color: #fecaca;
	}

	:global(.btn-danger-outline:hover:not(:disabled)) {
		background: var(--danger-bg);
	}

	:global(.btn:disabled) {
		opacity: 0.5;
		cursor: not-allowed;
	}

	:global(.badge) {
		display: inline-flex;
		align-items: center;
		gap: 0.38rem;
		padding: 0.22rem 0.65rem;
		border-radius: 999px;
		font-size: 0.78rem;
		font-weight: 600;
		white-space: nowrap;
	}

	:global(.badge::before) {
		content: '';
		width: 6px;
		height: 6px;
		border-radius: 50%;
		background: currentColor;
	}

	:global(.badge-green) {
		background: var(--success-bg);
		color: var(--success);
	}

	:global(.badge-yellow) {
		background: var(--warning-bg);
		color: var(--warning);
	}

	:global(.badge-red) {
		background: var(--danger-bg);
		color: var(--danger);
	}

	:global(.code-chip) {
		font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
		font-size: 0.82rem;
		font-weight: 600;
		background: var(--surface-subtle);
		color: #334155;
		padding: 0.2rem 0.5rem;
		border-radius: 6px;
		border: 1px solid var(--border);
		display: inline-block;
	}

	:global(.table-card) {
		padding: 0;
		overflow: hidden;
	}

	:global(.table-scroll) {
		overflow-x: auto;
	}

	:global(table) {
		width: 100%;
		border-collapse: collapse;
		font-size: 0.92rem;
	}

	:global(th) {
		padding: 0.8rem 1rem;
		text-align: left;
		font-size: 0.76rem;
		font-weight: 600;
		text-transform: uppercase;
		letter-spacing: 0.04em;
		color: var(--text-muted);
		background: #f8fafc;
		border-bottom: 1px solid var(--border);
		white-space: nowrap;
	}

	:global(td) {
		padding: 0.9rem 1rem;
		border-bottom: 1px solid var(--border);
		vertical-align: middle;
	}

	:global(tbody tr:last-child td) {
		border-bottom: none;
	}

	:global(tbody tr:hover) {
		background: #f8fafc;
	}

	:global(.empty-state) {
		text-align: center;
		padding: 3rem 1.5rem;
		color: var(--text-muted);
	}

	:global(.empty-state h3) {
		margin: 0 0 0.4rem;
		color: var(--text);
		font-size: 1.05rem;
	}

	:global(.empty-state p) {
		margin: 0 0 1.25rem;
		font-size: 0.92rem;
	}
</style>
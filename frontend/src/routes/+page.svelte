<script lang="ts">
	import { onMount } from 'svelte';
	import { getItems, type Item } from '$lib/api';

	type FilterMode = 'alle' | 'verfügbar' | 'ausgeliehen' | 'überfällig';

	let items = $state<Item[]>([]);
	let loading = $state(true);
	let error = $state('');
	let search = $state('');
	let filter = $state<FilterMode>('alle');

	const totalCount = $derived(items.length);
	const availableCount = $derived(items.filter((i) => i.status === 'verfügbar').length);
	const borrowedCount = $derived(items.filter((i) => i.status === 'ausgeliehen').length);
	const overdueCount = $derived(items.filter((i) => i.current_loan?.is_overdue).length);

	const filteredItems = $derived.by(() => {
		const q = search.trim().toLowerCase();
		return items.filter((item) => {
			if (filter === 'verfügbar' && item.status !== 'verfügbar') return false;
			if (filter === 'ausgeliehen' && item.status !== 'ausgeliehen') return false;
			if (filter === 'überfällig' && !item.current_loan?.is_overdue) return false;

			if (!q) return true;
			const haystack = [
				item.inventory_number,
				item.name,
				item.category ?? '',
				item.location ?? '',
				item.current_loan?.borrower_name ?? ''
			]
				.join(' ')
				.toLowerCase();
			return haystack.includes(q);
		});
	});

	onMount(async () => {
		try {
			items = await getItems();
		} catch (e) {
			error = e instanceof Error ? e.message : 'Fehler beim Laden der Inventarliste.';
		} finally {
			loading = false;
		}
	});
</script>

<div class="page-header">
	<div>
		<h1>Inventarübersicht</h1>
		<p class="page-subtitle">Verwalte Vereinsgegenstände, Standorte und aktive Ausleihen.</p>
	</div>
	<a href="/items/new" class="btn btn-primary">+ Neuer Gegenstand</a>
</div>

{#if error}
	<div class="alert alert-error">{error}</div>
{/if}

<section class="stats-grid" aria-label="Kennzahlen">
	<button type="button" class="stat-card" class:selected={filter === 'alle'} onclick={() => (filter = 'alle')}>
		<span class="stat-label">Gesamtbestand</span>
		<strong class="stat-value">{totalCount}</strong>
	</button>

	<button type="button" class="stat-card" class:selected={filter === 'verfügbar'} onclick={() => (filter = 'verfügbar')}>
		<span class="stat-label">Verfügbar</span>
		<strong class="stat-value stat-green">{availableCount}</strong>
	</button>

	<button type="button" class="stat-card" class:selected={filter === 'ausgeliehen'} onclick={() => (filter = 'ausgeliehen')}>
		<span class="stat-label">Ausgeliehen</span>
		<strong class="stat-value stat-yellow">{borrowedCount}</strong>
	</button>

	<button type="button" class="stat-card" class:selected={filter === 'überfällig'} onclick={() => (filter = 'überfällig')}>
		<span class="stat-label">Überfällig</span>
		<strong class="stat-value stat-red">{overdueCount}</strong>
	</button>
</section>

<div class="toolbar">
	<div class="search-wrap">
		<input
			type="search"
			bind:value={search}
			placeholder="Suchen nach Inv.-Nr., Bezeichnung, Kategorie, Lagerort oder Ausleiher ..."
			aria-label="Inventar durchsuchen"
		/>
	</div>
	<div class="filter-pills" role="group" aria-label="Statusfilter">
		<button type="button" class:active={filter === 'alle'} onclick={() => (filter = 'alle')}>Alle</button>
		<button type="button" class:active={filter === 'verfügbar'} onclick={() => (filter = 'verfügbar')}>Verfügbar</button>
		<button type="button" class:active={filter === 'ausgeliehen'} onclick={() => (filter = 'ausgeliehen')}>Ausgeliehen</button>
		<button type="button" class:active={filter === 'überfällig'} onclick={() => (filter = 'überfällig')}>Überfällig</button>
	</div>
</div>

{#if loading}
	<div class="card empty-state">Lade Inventar ...</div>
{:else if items.length === 0}
	<div class="card empty-state">
		<h3>Noch keine Gegenstände angelegt</h3>
		<p>Starte deine Vereinsverwaltung, indem du den ersten Gegenstand erfasst.</p>
		<a href="/items/new" class="btn btn-primary">+ Ersten Gegenstand anlegen</a>
	</div>
{:else if filteredItems.length === 0}
	<div class="card empty-state">
		<h3>Keine passenden Treffer</h3>
		<p>Passe Suchbegriff oder Filter an, um wieder Gegenstände zu sehen.</p>
		<button
			type="button"
			class="btn btn-secondary"
			onclick={() => {
				search = '';
				filter = 'alle';
			}}
		>
			Filter zurücksetzen
		</button>
	</div>
{:else}
	<div class="card table-card">
		<div class="table-scroll">
			<table>
				<thead>
					<tr>
						<th>Inv.-Nr.</th>
						<th>Gegenstand</th>
						<th>Kategorie</th>
						<th>Lagerort</th>
						<th>Status</th>
						<th>Aktuell bei</th>
						<th style="text-align: right;">Aktion</th>
					</tr>
				</thead>
				<tbody>
					{#each filteredItems as item}
						<tr>
							<td><span class="code-chip">{item.inventory_number}</span></td>
							<td>
								<a href="/items/{item.id}" class="item-link">{item.name}</a>
							</td>
							<td class="muted">{item.category ?? '–'}</td>
							<td class="muted">{item.location ?? '–'}</td>
							<td>
								{#if item.status === 'verfügbar'}
									<span class="badge badge-green">verfügbar</span>
								{:else if item.current_loan?.is_overdue}
									<span class="badge badge-red">überfällig</span>
								{:else}
									<span class="badge badge-yellow">ausgeliehen</span>
								{/if}
							</td>
							<td>
								{#if item.current_loan}
									<div class="borrower-cell">
										<strong>{item.current_loan.borrower_name}</strong>
										<span class="muted">bis {item.current_loan.due_date}</span>
									</div>
								{:else}
									<span class="muted">–</span>
								{/if}
							</td>
							<td style="text-align: right;">
								<a href="/items/{item.id}" class="btn btn-secondary btn-sm">Details</a>
							</td>
						</tr>
					{/each}
				</tbody>
			</table>
		</div>
	</div>
{/if}

<style>
	.stats-grid {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
		gap: 0.9rem;
		margin-bottom: 1.25rem;
	}

	.stat-card {
		background: var(--surface);
		border: 1px solid var(--border);
		border-radius: var(--radius);
		padding: 1rem 1.15rem;
		text-align: left;
		cursor: pointer;
		display: flex;
		flex-direction: column;
		gap: 0.35rem;
		box-shadow: var(--shadow-sm);
		transition: border-color 0.15s ease, transform 0.1s ease;
	}

	.stat-card:hover {
		border-color: var(--border-strong);
	}

	.stat-card.selected {
		border-color: var(--primary);
		box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.14);
	}

	.stat-label {
		font-size: 0.8rem;
		font-weight: 600;
		color: var(--text-muted);
		text-transform: uppercase;
		letter-spacing: 0.03em;
	}

	.stat-value {
		font-size: 1.75rem;
		line-height: 1.1;
		color: var(--text);
	}

	.stat-green { color: var(--success); }
	.stat-yellow { color: var(--warning); }
	.stat-red { color: var(--danger); }

	.toolbar {
		display: flex;
		justify-content: space-between;
		align-items: center;
		gap: 0.85rem;
		flex-wrap: wrap;
		margin-bottom: 1rem;
	}

	.search-wrap {
		flex: 1;
		min-width: 240px;
	}

	.search-wrap input {
		width: 100%;
		padding: 0.6rem 0.9rem;
		border: 1px solid var(--border-strong);
		border-radius: var(--radius-sm);
		background: var(--surface);
		font: inherit;
		font-size: 0.92rem;
	}

	.search-wrap input:focus {
		outline: none;
		border-color: var(--primary);
		box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.14);
	}

	.filter-pills {
		display: inline-flex;
		background: var(--surface);
		border: 1px solid var(--border);
		border-radius: var(--radius-sm);
		padding: 0.2rem;
		gap: 0.2rem;
	}

	.filter-pills button {
		border: none;
		background: transparent;
		color: var(--text-muted);
		padding: 0.42rem 0.75rem;
		border-radius: 5px;
		font: inherit;
		font-size: 0.85rem;
		font-weight: 600;
		cursor: pointer;
	}

	.filter-pills button.active {
		background: var(--primary-soft);
		color: var(--primary);
	}

	.item-link {
		color: var(--text);
		font-weight: 600;
		text-decoration: none;
	}

	.item-link:hover {
		color: var(--primary);
		text-decoration: underline;
	}

	.muted {
		color: var(--text-muted);
	}

	.borrower-cell {
		display: flex;
		flex-direction: column;
		font-size: 0.88rem;
		line-height: 1.3;
	}
</style>
<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/state';
	import { goto } from '$app/navigation';
	import { borrowItem, deleteItem, getItem, returnItem, type ItemDetail } from '$lib/api';

	function dateInDays(days: number): string {
		return new Date(Date.now() + days * 86400000).toISOString().slice(0, 10);
	}

	let item = $state<ItemDetail | null>(null);
	let error = $state('');
	let actionError = $state('');
	let actionSuccess = $state('');
	let borrowerName = $state('');
	let dueDate = $state(dateInDays(7));
	let busy = $state(false);

	const id = $derived(Number(page.params.id));

	async function loadItem() {
		error = '';
		try {
			item = await getItem(id);
		} catch (e) {
			error = e instanceof Error ? e.message : 'Fehler beim Laden.';
		}
	}

	onMount(loadItem);

	async function handleBorrow(event: SubmitEvent) {
		event.preventDefault();
		actionError = '';
		actionSuccess = '';
		busy = true;
		try {
			await borrowItem(id, borrowerName, dueDate);
			actionSuccess = `Gegenstand wurde an ${borrowerName.trim()} ausgeliehen.`;
			borrowerName = '';
			await loadItem();
		} catch (e) {
			actionError = e instanceof Error ? e.message : 'Ausleihe fehlgeschlagen.';
		} finally {
			busy = false;
		}
	}

	async function handleReturn() {
		actionError = '';
		actionSuccess = '';
		busy = true;
		try {
			await returnItem(id);
			actionSuccess = 'Rückgabe erfolgreich erfasst. Der Gegenstand ist wieder verfügbar.';
			await loadItem();
		} catch (e) {
			actionError = e instanceof Error ? e.message : 'Rückgabe fehlgeschlagen.';
		} finally {
			busy = false;
		}
	}

	async function handleDelete() {
		if (!confirm('Gegenstand inklusive Ausleihhistorie wirklich löschen?')) return;
		actionError = '';
		actionSuccess = '';
		busy = true;
		try {
			await deleteItem(id);
			await goto('/');
		} catch (e) {
			actionError = e instanceof Error ? e.message : 'Löschen fehlgeschlagen.';
		} finally {
			busy = false;
		}
	}
</script>

<p class="back-link"><a href="/">← Zurück zur Inventarübersicht</a></p>

{#if error}
	<div class="alert alert-error">{error}</div>
{:else if !item}
	<div class="card empty-state">Lade Gegenstand ...</div>
{:else}
	{#if actionError}
		<div class="alert alert-error">{actionError}</div>
	{/if}
	{#if actionSuccess}
		<div class="alert alert-success">{actionSuccess}</div>
	{/if}

	<div class="detail-header">
		<div>
			<div class="title-row">
				<span class="code-chip">{item.inventory_number}</span>
				{#if item.status === 'verfügbar'}
					<span class="badge badge-green">verfügbar</span>
				{:else if item.current_loan?.is_overdue}
					<span class="badge badge-red">überfällig</span>
				{:else}
					<span class="badge badge-yellow">ausgeliehen</span>
				{/if}
			</div>
			<h1>{item.name}</h1>
		</div>

		<div class="header-actions">
			<a href="/items/{item.id}/edit" class="btn btn-secondary">Bearbeiten</a>
			<button
				type="button"
				class="btn btn-danger-outline"
				onclick={handleDelete}
				disabled={busy || item.status === 'ausgeliehen'}
				title={item.status === 'ausgeliehen' ? 'Gegenstände mit offener Ausleihe dürfen nicht gelöscht werden' : ''}
			>
				Löschen
			</button>
		</div>
	</div>

	<div class="detail-grid">
		<div class="main-col">
			<section class="card">
				<h2>Stammdaten</h2>
				<dl class="meta-grid">
					<div>
						<dt>Kategorie</dt>
						<dd>{item.category ?? 'Nicht angegeben'}</dd>
					</div>
					<div>
						<dt>Lagerort</dt>
						<dd>{item.location ?? 'Nicht angegeben'}</dd>
					</div>
					<div>
						<dt>Angelegt am</dt>
						<dd>{new Date(item.created_at).toLocaleDateString('de-DE')}</dd>
					</div>
					<div>
						<dt>Bisherige Ausleihen</dt>
						<dd>{item.loans.length}</dd>
					</div>
				</dl>

				{#if item.description}
					<div class="description-box">
						<span class="desc-label">Beschreibung</span>
						<p>{item.description}</p>
					</div>
				{/if}
			</section>

			<section class="card table-card">
				<div class="section-head">
					<h2 style="margin: 0;">Ausleihhistorie</h2>
				</div>
				{#if item.loans.length === 0}
					<div class="empty-state" style="padding: 2rem 1rem;">
						Dieser Gegenstand wurde bisher noch nicht ausgeliehen.
					</div>
				{:else}
					<div class="table-scroll">
						<table>
							<thead>
								<tr>
									<th>Ausleiher</th>
									<th>Ausgeliehen</th>
									<th>Fällig am</th>
									<th>Status / Rückgabe</th>
								</tr>
							</thead>
							<tbody>
								{#each item.loans as loan}
									<tr>
										<td><strong>{loan.borrower_name}</strong></td>
										<td>{new Date(loan.borrowed_at).toLocaleDateString('de-DE')}</td>
										<td>{loan.due_date}</td>
										<td>
											{#if loan.returned_at}
												<span class="returned-date">
													Zurück am {new Date(loan.returned_at).toLocaleDateString('de-DE')}
												</span>
											{:else if loan.is_overdue}
												<span class="badge badge-red">überfällig</span>
											{:else}
												<span class="badge badge-yellow">offen</span>
											{/if}
										</td>
									</tr>
								{/each}
							</tbody>
						</table>
					</div>
				{/if}
			</section>
		</div>

		<aside class="side-col">
			<section class="card action-card">
				<h2>{item.status === 'verfügbar' ? 'Gegenstand ausleihen' : 'Aktive Ausleihe'}</h2>

				{#if item.status === 'verfügbar'}
					<p class="side-hint">Der Gegenstand ist aktuell im Bestand und kann sofort verliehen werden.</p>
					<form class="borrow-form" onsubmit={handleBorrow}>
						<label class="field">
							<span>Ausleiher (Name)</span>
							<input type="text" bind:value={borrowerName} required placeholder="z. B. Max Mustermann" />
						</label>

						<label class="field">
							<span>Fällig bis</span>
							<input type="date" bind:value={dueDate} required />
						</label>

						<div class="quick-dates">
							<button type="button" onclick={() => (dueDate = dateInDays(7))}>+7 Tage</button>
							<button type="button" onclick={() => (dueDate = dateInDays(14))}>+14 Tage</button>
							<button type="button" onclick={() => (dueDate = dateInDays(30))}>+30 Tage</button>
						</div>

						<button type="submit" class="btn btn-primary full-width" disabled={busy}>
							{busy ? 'Buche Ausleihe ...' : 'Jetzt ausleihen'}
						</button>
					</form>
				{:else if item.current_loan}
					<div class="active-loan-box" class:overdue={item.current_loan.is_overdue}>
						<div class="loan-row">
							<span>Ausgeliehen an</span>
							<strong>{item.current_loan.borrower_name}</strong>
						</div>
						<div class="loan-row">
							<span>Ausgeliehen am</span>
							<strong>{new Date(item.current_loan.borrowed_at).toLocaleDateString('de-DE')}</strong>
						</div>
						<div class="loan-row">
							<span>Fällig am</span>
							<strong>{item.current_loan.due_date}</strong>
						</div>
					</div>

					<button type="button" class="btn btn-success full-width" onclick={handleReturn} disabled={busy}>
						{busy ? 'Erfasse Rückgabe ...' : 'Rückgabe erfassen'}
					</button>
					<p class="lock-note">Solange eine Ausleihe offen ist, kann der Gegenstand nicht gelöscht werden.</p>
				{/if}
			</section>
		</aside>
	</div>
{/if}

<style>
	.back-link {
		margin: 0 0 1rem;
		font-size: 0.9rem;
	}

	.back-link a {
		color: var(--text-muted);
		text-decoration: none;
		font-weight: 500;
	}

	.back-link a:hover {
		color: var(--primary);
	}

	.detail-header {
		display: flex;
		justify-content: space-between;
		align-items: flex-start;
		gap: 1rem;
		flex-wrap: wrap;
		margin-bottom: 1.5rem;
	}

	.title-row {
		display: flex;
		align-items: center;
		gap: 0.6rem;
		margin-bottom: 0.45rem;
	}

	.header-actions {
		display: flex;
		gap: 0.6rem;
	}

	.detail-grid {
		display: grid;
		grid-template-columns: minmax(0, 1.65fr) minmax(290px, 1fr);
		gap: 1.25rem;
		align-items: start;
	}

	@media (max-width: 820px) {
		.detail-grid {
			grid-template-columns: 1fr;
		}
	}

	.meta-grid {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
		gap: 1rem;
		margin: 0;
	}

	.meta-grid dt {
		font-size: 0.78rem;
		text-transform: uppercase;
		letter-spacing: 0.04em;
		color: var(--text-muted);
		font-weight: 600;
		margin-bottom: 0.2rem;
	}

	.meta-grid dd {
		margin: 0;
		font-weight: 500;
		color: var(--text);
	}

	.description-box {
		margin-top: 1.25rem;
		padding-top: 1rem;
		border-top: 1px solid var(--border);
	}

	.desc-label {
		display: block;
		font-size: 0.78rem;
		text-transform: uppercase;
		letter-spacing: 0.04em;
		color: var(--text-muted);
		font-weight: 600;
		margin-bottom: 0.3rem;
	}

	.description-box p {
		margin: 0;
		white-space: pre-line;
		color: #334155;
	}

	.section-head {
		padding: 1.15rem 1.35rem;
		border-bottom: 1px solid var(--border);
	}

	.returned-date {
		color: var(--text-muted);
		font-size: 0.88rem;
	}

	.action-card {
		position: sticky;
		top: 84px;
	}

	.side-hint {
		margin: 0 0 1rem;
		font-size: 0.9rem;
		color: var(--text-muted);
	}

	.borrow-form {
		display: flex;
		flex-direction: column;
		gap: 0.95rem;
	}

	.field {
		display: flex;
		flex-direction: column;
		gap: 0.3rem;
	}

	.field span {
		font-size: 0.86rem;
		font-weight: 600;
	}

	.field input {
		padding: 0.58rem 0.75rem;
		border: 1px solid var(--border-strong);
		border-radius: var(--radius-sm);
		font: inherit;
	}

	.field input:focus {
		outline: none;
		border-color: var(--primary);
		box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.14);
	}

	.quick-dates {
		display: flex;
		gap: 0.45rem;
	}

	.quick-dates button {
		flex: 1;
		padding: 0.35rem 0.5rem;
		font: inherit;
		font-size: 0.8rem;
		font-weight: 600;
		color: var(--text-muted);
		background: var(--surface-subtle);
		border: 1px solid var(--border);
		border-radius: 6px;
		cursor: pointer;
	}

	.quick-dates button:hover {
		color: var(--primary);
		border-color: var(--primary);
		background: var(--primary-soft);
	}

	.active-loan-box {
		background: #fffbeb;
		border: 1px solid #fde68a;
		border-radius: var(--radius-sm);
		padding: 0.95rem;
		display: flex;
		flex-direction: column;
		gap: 0.55rem;
		margin-bottom: 1rem;
	}

	.active-loan-box.overdue {
		background: #fef2f2;
		border-color: #fecaca;
	}

	.loan-row {
		display: flex;
		justify-content: space-between;
		gap: 0.75rem;
		font-size: 0.9rem;
	}

	.loan-row span {
		color: var(--text-muted);
	}

	.full-width {
		width: 100%;
	}

	.lock-note {
		margin: 0.75rem 0 0;
		font-size: 0.8rem;
		color: var(--text-muted);
		text-align: center;
	}
</style>
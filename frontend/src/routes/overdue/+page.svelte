<script lang="ts">
	import { onMount } from 'svelte';
	import { formatDate, getOverdueLoans, returnItem, type OverdueLoan } from '$lib/api';

	let loans = $state<OverdueLoan[]>([]);
	let loading = $state(true);
	let error = $state('');
	let success = $state('');
	let returningItemId = $state<number | null>(null);

	async function loadOverdue() {
		error = '';
		try {
			loans = await getOverdueLoans();
		} catch (e) {
			error = e instanceof Error ? e.message : 'Fehler beim Laden.';
		} finally {
			loading = false;
		}
	}

	onMount(loadOverdue);

	async function handleQuickReturn(loan: OverdueLoan) {
		error = '';
		success = '';
		returningItemId = loan.item_id;
		try {
			await returnItem(loan.item_id);
			success = `Rückgabe für „${loan.item_name}“ erfasst.`;
			await loadOverdue();
		} catch (e) {
			error = e instanceof Error ? e.message : 'Rückgabe fehlgeschlagen.';
		} finally {
			returningItemId = null;
		}
	}
</script>

<div class="page-header">
	<div>
		<h1>Überfällige Ausleihen</h1>
		<p class="page-subtitle">Alle offenen Ausleihen, deren Rückgabedatum bereits überschritten ist.</p>
	</div>
	<a href="/" class="btn btn-secondary">Zur Inventarliste</a>
</div>

{#if error}
	<div class="alert alert-error">{error}</div>
{/if}
{#if success}
	<div class="alert alert-success">{success}</div>
{/if}

{#if loading}
	<div class="card empty-state">Lade überfällige Ausleihen ...</div>
{:else if loans.length === 0}
	<div class="card empty-state">
		<h3>Alles im grünen Bereich</h3>
		<p>Aktuell gibt es keine überfälligen Ausleihen im Verein.</p>
		<a href="/" class="btn btn-primary">Zur Inventarübersicht</a>
	</div>
{:else}
	<div class="card table-card">
		<div class="table-scroll">
			<table>
				<thead>
					<tr>
						<th>Inv.-Nr.</th>
						<th>Gegenstand</th>
						<th>Ausleiher</th>
						<th>Fällig seit</th>
						<th>Verzug</th>
						<th style="text-align: right;">Aktionen</th>
					</tr>
				</thead>
				<tbody>
					{#each loans as loan}
						<tr>
							<td><span class="code-chip">{loan.inventory_number}</span></td>
							<td><a href="/items/{loan.item_id}" class="item-link">{loan.item_name}</a></td>
							<td><strong>{loan.borrower_name}</strong></td>
							<td>{formatDate(loan.due_date)}</td>
							<td><span class="badge badge-red">{loan.days_overdue} Tag(e) überfällig</span></td>
							<td class="actions-cell">
								<button
									type="button"
									class="btn btn-success btn-sm"
									onclick={() => handleQuickReturn(loan)}
									disabled={returningItemId === loan.item_id}
								>
									{returningItemId === loan.item_id ? 'Buche ...' : 'Rückgabe'}
								</button>
								<a href="/items/{loan.item_id}" class="btn btn-secondary btn-sm">Details</a>
							</td>
						</tr>
					{/each}
				</tbody>
			</table>
		</div>
	</div>
{/if}

<style>
	.item-link {
		color: var(--text);
		font-weight: 600;
		text-decoration: none;
	}

	.item-link:hover {
		color: var(--primary);
		text-decoration: underline;
	}

	.actions-cell {
		text-align: right;
		white-space: nowrap;
		display: flex;
		justify-content: flex-end;
		gap: 0.45rem;
	}
</style>
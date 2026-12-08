<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/state';
	import { goto } from '$app/navigation';
	import ItemForm from '$lib/ItemForm.svelte';
	import { getItem, updateItem, type ItemDetail, type ItemPayload } from '$lib/api';

	let item = $state<ItemDetail | null>(null);
	let error = $state('');
	const id = $derived(Number(page.params.id));

	onMount(async () => {
		try {
			item = await getItem(id);
		} catch (e) {
			error = e instanceof Error ? e.message : 'Fehler beim Laden.';
		}
	});

	async function handleUpdate(payload: ItemPayload) {
		await updateItem(id, payload);
		await goto(`/items/${id}`);
	}
</script>

<div class="page-header">
	<div>
		<h1>Gegenstand bearbeiten</h1>
		<p class="page-subtitle">Aktualisiere Stammdaten, Lagerort oder Beschreibung.</p>
	</div>
</div>

{#if error}
	<div class="alert alert-error">{error}</div>
{:else if !item}
	<div class="card empty-state">Lade Gegenstand ...</div>
{:else}
	<ItemForm
		initial={{
			inventory_number: item.inventory_number,
			name: item.name,
			category: item.category,
			location: item.location,
			description: item.description
		}}
		submitLabel="Änderungen speichern"
		cancelHref={`/items/${id}`}
		onSubmit={handleUpdate}
	/>
{/if}
<script lang="ts">
	import { goto } from '$app/navigation';
	import ItemForm from '$lib/ItemForm.svelte';
	import { createItem, type ItemPayload } from '$lib/api';

	async function handleCreate(payload: ItemPayload) {
		const created = await createItem(payload);
		await goto(`/items/${created.id}`);
	}
</script>

<div class="page-header">
	<div>
		<h1>Neuer Gegenstand</h1>
		<p class="page-subtitle">Erfasse einen neuen Gegenstand für das Vereinsinventar.</p>
	</div>
</div>

<ItemForm submitLabel="Gegenstand anlegen" onSubmit={handleCreate} />
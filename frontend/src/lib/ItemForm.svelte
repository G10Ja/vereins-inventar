<script lang="ts">
	import { onMount } from 'svelte';
	import type { ItemPayload } from '$lib/api';

	let {
		initial = {
			inventory_number: '',
			name: '',
			category: '',
			location: '',
			description: ''
		},
		submitLabel = 'Speichern',
		cancelHref = '/',
		onSubmit
	}: {
		initial?: ItemPayload;
		submitLabel?: string;
		cancelHref?: string;
		onSubmit: (payload: ItemPayload) => Promise<void>;
	} = $props();

	let inventory_number = $state('');
	let name = $state('');
	let category = $state('');
	let location = $state('');
	let description = $state('');
	let error = $state('');
	let saving = $state(false);

	onMount(() => {
		inventory_number = initial.inventory_number;
		name = initial.name;
		category = initial.category ?? '';
		location = initial.location ?? '';
		description = initial.description ?? '';
	});

	async function handleSubmit(event: SubmitEvent) {
		event.preventDefault();
		error = '';
		saving = true;
		try {
			await onSubmit({
				inventory_number,
				name,
				category: category.trim() || null,
				location: location.trim() || null,
				description: description.trim() || null
			});
		} catch (e) {
			error = e instanceof Error ? e.message : 'Speichern fehlgeschlagen.';
		} finally {
			saving = false;
		}
	}
</script>

{#if error}
	<div class="alert alert-error">{error}</div>
{/if}

<form class="card form-card" onsubmit={handleSubmit}>
	<div class="field-grid">
		<label class="field">
			<span>Inventarnummer <em class="req">*</em></span>
			<input type="text" bind:value={inventory_number} required placeholder="z. B. INV-001" />
			<small>Muss eindeutig im gesamten Verein sein.</small>
		</label>

		<label class="field">
			<span>Bezeichnung <em class="req">*</em></span>
			<input type="text" bind:value={name} required placeholder="z. B. Mannschaftszelt 6x4m" />
		</label>

		<label class="field">
			<span>Kategorie</span>
			<input type="text" bind:value={category} placeholder="z. B. Zelte, Technik, Werkzeug" />
		</label>

		<label class="field">
			<span>Lagerort</span>
			<input type="text" bind:value={location} placeholder="z. B. Vereinsheim Keller, Regal B" />
		</label>
	</div>

	<label class="field">
		<span>Beschreibung &amp; Hinweise</span>
		<textarea
			rows="4"
			bind:value={description}
			placeholder="Zustand, enthaltenes Zubehör, Besonderheiten ..."
		></textarea>
	</label>

	<div class="form-footer">
		<a href={cancelHref} class="btn btn-secondary">Abbrechen</a>
		<button type="submit" class="btn btn-primary" disabled={saving}>
			{saving ? 'Speichere ...' : submitLabel}
		</button>
	</div>
</form>

<style>
	.form-card {
		max-width: 720px;
		display: flex;
		flex-direction: column;
		gap: 1.25rem;
	}

	.field-grid {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
		gap: 1.1rem;
	}

	.field {
		display: flex;
		flex-direction: column;
		gap: 0.35rem;
	}

	.field span {
		font-size: 0.88rem;
		font-weight: 600;
		color: var(--text);
	}

	.req {
		color: var(--danger);
		font-style: normal;
	}

	.field small {
		font-size: 0.78rem;
		color: var(--text-muted);
	}

	input,
	textarea {
		padding: 0.6rem 0.78rem;
		border: 1px solid var(--border-strong);
		border-radius: var(--radius-sm);
		font: inherit;
		font-size: 0.94rem;
		background: #ffffff;
		color: var(--text);
		transition: border-color 0.15s ease, box-shadow 0.15s ease;
	}

	input:focus,
	textarea:focus {
		outline: none;
		border-color: var(--primary);
		box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.14);
	}

	.form-footer {
		display: flex;
		justify-content: flex-end;
		align-items: center;
		gap: 0.75rem;
		padding-top: 0.75rem;
		border-top: 1px solid var(--border);
	}
</style>
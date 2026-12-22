const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export interface Loan {
	id: number;
	item_id: number;
	borrower_name: string;
	borrowed_at: string;
	due_date: string;
	returned_at: string | null;
	is_overdue: boolean;
}

export interface Item {
	id: number;
	inventory_number: string;
	name: string;
	category: string | null;
	location: string | null;
	description: string | null;
	created_at: string;
	status: 'verfügbar' | 'ausgeliehen';
	current_loan: Loan | null;
}

export interface ItemDetail extends Item {
	loans: Loan[];
}

export interface ItemPayload {
	inventory_number: string;
	name: string;
	category?: string | null;
	location?: string | null;
	description?: string | null;
}

export interface OverdueLoan {
	loan_id: number;
	item_id: number;
	inventory_number: string;
	item_name: string;
	borrower_name: string;
	borrowed_at: string;
	due_date: string;
	days_overdue: number;
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
	const res = await fetch(`${API_URL}${path}`, {
		headers: {
			'Content-Type': 'application/json',
			...(options.headers || {})
		},
		...options
	});

	if (!res.ok) {
		let message = `Fehler (HTTP ${res.status})`;
		try {
			const body = await res.json();
			if (typeof body.detail === 'string') {
				message = body.detail;
			} else if (Array.isArray(body.detail) && body.detail[0]?.msg) {
				message = body.detail[0].msg;
			}
		} catch {
			// Fallback auf Standardmeldung
		}
		throw new Error(message);
	}

	if (res.status === 204) {
		return undefined as T;
	}
	return res.json() as Promise<T>;
}

export const getItems = () => request<Item[]>('/items');
export const getItem = (id: number) => request<ItemDetail>(`/items/${id}`);
export const createItem = (data: ItemPayload) =>
	request<Item>('/items', { method: 'POST', body: JSON.stringify(data) });
export const updateItem = (id: number, data: ItemPayload) =>
	request<Item>(`/items/${id}`, { method: 'PUT', body: JSON.stringify(data) });
export const deleteItem = (id: number) =>
	request<void>(`/items/${id}`, { method: 'DELETE' });
export const borrowItem = (id: number, borrower_name: string, due_date: string) =>
	request<Loan>(`/items/${id}/borrow`, {
		method: 'POST',
		body: JSON.stringify({ borrower_name, due_date })
	});
export const returnItem = (id: number) =>
	request<Loan>(`/items/${id}/return`, { method: 'POST' });
export const getOverdueLoans = () => request<OverdueLoan[]>('/loans/overdue');
export function formatDate(value: string | null | undefined): string {
	if (!value) return '–';

	// Reines Datum (YYYY-MM-DD) direkt umformatieren, um Zeitzonen-Verschiebungen zu vermeiden
	const dateOnly = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value);
	if (dateOnly) {
		const [, year, month, day] = dateOnly;
		return `${day}.${month}.${year}`;
	}

	// Zeitstempel (z. B. created_at, borrowed_at, returned_at)
	const parsed = new Date(value);
	if (Number.isNaN(parsed.getTime())) return value;

	return parsed.toLocaleDateString('de-DE', {
		day: '2-digit',
		month: '2-digit',
		year: 'numeric'
	});
}
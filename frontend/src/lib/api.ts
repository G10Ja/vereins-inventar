/** Basis-URL des FastAPI-Backends */
const API_BASE = 'http://localhost:8000';

/**
 * Führt einen GET-Request gegen das Backend aus.
 */
export async function fetchPublic<T>(path: string): Promise<T> {
	// TODO: Implementiert diese Funktion
	throw new Error('TODO: fetchPublic() implementieren');
}

// TODO: Ergänzt hier eigene API-Funktionen, z. B.:
// export async function getItems() {
//   return fetchPublic<Item[]>('/items');
// }
//
// export async function createItem(data: { name: string; price: number }) {
//   const res = await fetch(`${API_BASE}/items`, {
//     method: 'POST',
//     headers: { 'Content-Type': 'application/json' },
//     body: JSON.stringify(data)
//   });
//   if (!res.ok) throw new Error('Erstellen fehlgeschlagen');
//   return res.json();
// }

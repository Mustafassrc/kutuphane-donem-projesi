export const tarih = (iso: string | null) =>
  iso ? new Date(iso).toLocaleDateString('tr-TR') : '—';

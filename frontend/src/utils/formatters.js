export function formatPrice(value, currency = 'USD') {
  const num = Number(value);
  if (Number.isNaN(num)) return '$0.00';
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency,
    maximumFractionDigits: 0,
  }).format(num);
}

export function getStatusBadgeVariant(status) {
  switch (status) {
    case 'AVAILABLE':
      return 'success';
    case 'RESERVED':
      return 'warning';
    case 'SOLD':
      return 'danger';
    default:
      return 'neutral';
  }
}

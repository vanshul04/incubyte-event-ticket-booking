const inrFormatter = new Intl.NumberFormat('en-IN', {
  style: 'currency',
  currency: 'INR',
  minimumFractionDigits: 0,
  maximumFractionDigits: 2,
});

export function formatINR(amount) {
  const num = Number(amount ?? 0);
  return inrFormatter.format(Number.isFinite(num) ? num : 0);
}

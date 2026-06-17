function roundMoney(value) {
  const n = Number(value)
  if (!Number.isFinite(n)) return 0
  const shifted = n * 100
  const correction = Math.abs(shifted) * Number.EPSILON * 10
  const rounded = Math.round(shifted + (n >= 0 ? correction : -correction))
  return Math.max(0, rounded) / 100
}

function calcPaidAmount(amount, discount) {
  return roundMoney(Number(amount) - Number(discount))
}

function formatMoney(value) {
  return roundMoney(value).toFixed(2)
}

export { roundMoney, calcPaidAmount, formatMoney }

export function fmtNum(n: number): string {
  return Number(n).toLocaleString()
}

export function fmtCost(n: number): string {
  return '$' + Number(n).toFixed(4)
}

export function fmtTime(ts: number): string {
  return new Date(ts).toLocaleString(undefined, { dateStyle: 'short', timeStyle: 'short' })
}

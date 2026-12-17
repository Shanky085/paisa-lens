// Accept plain, Western-grouped and Indian-grouped decimal amounts.
// Reject malformed amounts instead of silently changing their value.
const decimalAmount =
  /^[+-]?(?:(?:\d+|\d{1,3}(?:,\d{3})+|\d{1,2}(?:,\d{2})+,\d{3})(?:\.\d{1,2})?|\.\d{1,2})$/;
const maxAmount = 9_999_999_999.99;

export function parseAmount(raw: string): number | null {
  let value = raw.trim().replace(/(?:DEBIT|CREDIT|DR|CR)\.?\s*$/i, "").trim();
  const parenthesized = value.startsWith("(") && value.endsWith(")");
  if (parenthesized) value = value.slice(1, -1).trim();

  value = value
    .replace(/^([+-]?)\s*(?:₹|INR|Rs\.?)\s*/i, "$1")
    .replace(/\s*(?:₹|INR|Rs\.?)$/i, "")
    .trim();

  if (!decimalAmount.test(value)) return null;
  const amount = Number(value.replace(/,/g, ""));
  if (Math.abs(amount) > maxAmount) return null;
  return parenthesized ? -Math.abs(amount) : amount;
}

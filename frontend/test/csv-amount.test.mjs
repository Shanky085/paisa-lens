import assert from "node:assert/strict";
import { test } from "node:test";
import { parseAmount } from "../lib/csv-amount.ts";

test("reads plain and grouped INR amounts, signs and statement suffixes", () => {
  for (const [input, expected] of [
    ["12000.00", 12000],
    ["₹1,23,456.50 CR", 123456.5],
    ["INR 123,456.50", 123456.5],
    ["(Rs. 1,200.05)", -1200.05],
    ["-₹25.50", -25.50],
    [".50", 0.5],
    ["0", 0],
    ["9,999,999,999.99", 9999999999.99],
  ]) {
    assert.equal(parseAmount(input), expected, input);
  }
});

test("rejects amounts that cannot be imported without guessing or rounding", () => {
  for (const input of [
    "", "₹", "12,34", "1,,200", "1 2", "1.005", "2e3", "0x10",
    "12(34)", "1Rs2", "10,000,000,000.00", "Infinity",
  ]) {
    assert.equal(parseAmount(input), null, input);
  }
});

# Case format

A case is what one buyer received: their own request, then two to four quotes that are supposed to come from competing companies.

```json
{
  "id": "blind-01",
  "lang": "en",
  "truth": { "shared": [["A", "C"]] },
  "why": "one sentence for the reader: what the author of the case did",
  "request": "plain text of the buyer's own request, or \"\" when there was none",
  "sheets": [
    {
      "id": "A",
      "letterhead": "Fictional company name",
      "date": "as printed",
      "lines": [ { "no": 1, "name": "as printed", "qty": 18, "unit": "m2", "unitPrice": 24, "amount": 432 } ],
      "subtotal": 4320, "tax": 216, "total": 4536,
      "notes": ["each printed note, as printed, typos included"],
      "file": { "author": "optional PDF author", "creator": "optional", "created": "optional ISO time" }
    }
  ]
}
```

- `truth.shared` lists every pair prepared from one draft by one person. `[]` means every quote was prepared independently.
- `no` is the printed line number (null when none is printed). `qty`, `unitPrice`, `amount` may be null when the paper does not show them.
- `subtotal`, `tax`, `total` and `file` may be left out when the paper does not show them.
- Text is exactly what is on the paper, mistakes included.
- All companies, people and prices are invented.

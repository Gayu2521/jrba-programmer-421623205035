# Billing Module Bug Fixes

| # | Function | What goes wrong | Cause in the code | Fix | How I found it |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `round_up_kg` | Weights like `2.3` round down to `2` instead of `3` | Used `int(weight_kg)` which truncates decimals | Replaced `int(weight_kg)` with `math.ceil(weight_kg)` | Starter test `test_round_up_kg_rounds_up` failed (`2 != 3`) |
| 2 | `chargeable_weight` | Picks the smaller weight instead of the higher weight | Used `min(actual_kg, volumetric)` | Changed `min` to `max` | Test with `(2, 40, 30, 20)` returned `2` instead of `5` |
| 3 | `parse_amount` | Raises `ValueError` on strings with commas like `"Rs 1,250"` | Only stripped `"Rs"` without removing `,` | Chained `.replace(",", "")` before `int()` | Test with `"Rs 1,250"` raised `ValueError` traceback |
| 4 | `discount_percent` | Exact threshold amounts `5000` and `20000` get `0%` and `5%` | Used strict `>` instead of `>=` | Changed `monthly_amount > minimum` to `>=` | Boundary test for `5000` and `20000` failed |
| 5 | `add_line` | Repeated calls without `lines` append to the same shared list | Used mutable default argument `lines=[]` | Changed default to `lines=None` and initialized `[]` inside | Calling `add_line` twice returned 2 items on the second call |
| 6 | `invoice_total` | Skips the first invoice line item (`index 0`) in subtotal | Loop started at `range(1, len(lines))` | Changed range to `range(len(lines))` | Test with 2 line items summed only the second item |

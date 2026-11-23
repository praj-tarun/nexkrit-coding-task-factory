# Accept labelled voucher codes

Shoppers sometimes copy a voucher together with its “Voucher:” label from a promotion. Accepting that labelled text in the existing basket voucher box avoids making them edit the copied text, while preserving real voucher codes that happen to start with the same label.

## Requirements
1. On voucher submission, first use the existing trimmed, uppercased code as an exact, case-sensitive database lookup. If a voucher with that entire code exists, use it even if the code begins with `VOUCHER:`; its eligibility or prior presence in the basket must not cause a fallback to another code.
2. If no voucher exists for the entire code and it starts with the literal `VOUCHER:`, remove that prefix once and trim whitespace from both ends of the remainder using Python string stripping. If the remainder is nonempty and exactly matches a stored voucher code, use that voucher. Prefix recognition occurs after the existing uppercase conversion, so the label is case-insensitive. Do not remove internal whitespace or a second prefix.
3. For a resolved voucher, check whether that resolved code is already in the basket before applying it. If so, leave the basket unchanged and show `You have already added the '<code>' voucher to your basket`, replacing `<code>` with the resolved stored code. Otherwise apply the existing expiry, availability, discount and messaging rules to the resolved voucher; a labelled submission must have the same result as submitting that voucher's code directly.
4. If the prefix has an empty remainder, or its nonempty remainder has no exact match, do not add a voucher and show `No voucher found with code '<code>'`, replacing `<code>` with the entire trimmed, uppercased submission, including the label. An unlabelled unknown code retains this same existing behaviour.
5. Unchanged: an empty or whitespace-only submission is invalid and shows `Please enter a voucher code`. The existing limit of 128 characters applies to the trimmed complete submission before prefix removal; this is the voucher code field's existing capacity, not a new allowance for the label. A submission over that limit remains invalid with the same message. Invalid form input takes precedence over voucher lookup.
6. Unchanged: for a valid submission to a basket that has not been saved, do not look up or add a voucher; retain the existing redirect behaviour.

## Interface
The existing basket voucher box submits POST parameter `code` to the URL named `basket:vouchers-add` (`vouchers/add/` under the basket URL prefix). `oscar.apps.basket.views.VoucherAddView` handles the submission using `oscar.apps.basket.forms.BasketVoucherForm`. Messages are Django flash messages; redirects continue to use the existing voucher view behaviour. Text in the requirements is the English message text.

## Out of scope
Changing voucher creation, stored codes, offer eligibility, voucher stacking, basket models or database schema; interpreting arbitrary labels or voucher URLs.

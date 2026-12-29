# Split-prompt variant of NIST SP 1353 Use Case 2

This is a variant of NIST's single prompt, not NIST's procedure as written. NIST's prompt text, the placeholder
line and the attachments are unmodified and the same as in the single-prompt run. After them comes one extra
user message that limits the response to one Function. Six responses are then merged into one workbook.

The scope is a separate user message, not text added to the end of the documents message. Janas can only go back
to the point where a message ended, so this lets it reuse the documents it has read (about 36 minutes of work)
instead of rereading them for each part. One request with the documents alone (1 reply token, discarded) comes first.

Section 4 (Verification) is not requested in any part, so the merged answer has none.
The merge takes the register from part 1, the profile rows of all parts in order, and the assumptions rows of all
parts in one table. It uses its own section headings and profile column header. No cell text is changed.

## Part 1, GOVERN (GV)

Scope for this response: produce section 1 (Source register) in full. Produce section 2 only for the GOVERN (GV) Subcategory rows, and section 3 only for those rows. Omit section 4; it will be done after all Functions.

## Parts 2 to 6

Sent once each for: IDENTIFY (ID), PROTECT (PR), DETECT (DE), RESPOND (RS), RECOVER (RC). `{register}` is part 1's register table, verbatim.
The exact text sent for each part is in `scope-<F>.txt`.

Scope for this response: use exactly this source register, already produced; do not repeat it:

{register}

Produce section 2 only for the {name} Subcategory rows, and section 3 only for those rows. Omit sections 1 and 4.

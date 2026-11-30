# Google Workspace: cleanup and security (30 Nov 2026)

Plan: Nonprofits. Primary domain webschool.co.il, admin maxime@webschool.co.il. Secondary domain metaktech.co.il (Aaron/Dan accounts, maxime@metaktech.co.il).

## Done
- 17 inactive users suspended (data kept, restorable, no mail received).
- Closure notice sent (en) to 7 recently active users: @webschool.co.il accounts close on 31 Jan 2027, save mail, contacts and Drive files.
- Login log reviewed (first 50 events): no anomalies. About 110 older events not reviewed.
- maxime@metaktech.co.il: Super Admin, recovery email set to maximeseligman@gmail.com, 7 connected apps revoked (3 device apps left).
- maxime@webschool.co.il: Super Admin, recovery email unchanged by choice (different from the metaktech admin), 2-step ON.
- Aaron and Dan (metaktech.co.il): role Help Desk Admin assigned (no expiry, all org units). They are not Super Admins.
- DKIM authenticating for metaktech.co.il.

## Decisions
- Aaron and Dan: no 2-step verification for now. Reminder set for 30 Jan 2027.
- Celine accounts stay as they are for now.
- Billing/card changes are done by the owner in Google Admin.
- No automation that fabricates timesheets for Aaron/Dan.

## Pending
- Weak passwords to fix (several accounts).
- 2-step verification / passkeys on admin accounts.
- Delete the "Webschool Teachers" OU once Google allows.
- SPF/DKIM/DMARC for webschool.co.il (blocked on DNS access).
- Optional: remove alias aaron@webschool.co.il.

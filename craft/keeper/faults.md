---
id: keeper/faults
roles: keeper, producer, reader
formats: all
steps: review
when: Files are lost, versions mixed or the same technical fault returns
gist: A thing in one place is a thing half lost; a repair without its cause is a fault with a new date.
words: faults, lost file, corrupt, wrong version, comes back, backup missing, chaos, disk full, broken after update, archive problems
see: keeper/masters, keeper/versions, keeper/repair, keeper/naming, keeper/models
---
## Do
| How it looks | Cause | Cure | Card |
|---|---|---|---|
| Folder "backup2", nobody knows what is in it | copy without a list | list with sums, date, place | `keeper/masters` |
| Film cannot be mixed again | only the mixed file was kept | stems, picture without titles, dialogue list | `keeper/masters` |
| Copy exists but does not open | never tried | read test at fixed times | `keeper/masters` |
| Shot 12 has the old jacket | "newest" used, not a version | pins | `keeper/versions` |
| Fault returns after an update | patch not saved | `setup.py save-patch`, test | `keeper/models` |
| Three repairs, still broken | guessed, changed several things | repeat first, one change | `keeper/repair` |
| Bengali file name breaks a tool | signs in names | plain names, title in the data | `keeper/naming` |
| Disk full in the night | tries of six months | clean leftovers, ask owner for the rest | `keeper/order` |
| Rule written, nobody follows | only text | let a script refuse | `keeper/repair` |
## Avoid
- Calling a sync folder or a second folder on the same disk a backup.
- Deleting "old" takes: they are the owner's and our proof of making.
- Repairing at the place where it shows, not where it begins.
## Decide
Can it be made again within a day? Then losing it is a nuisance. Can it not (voice of a person, approved face, final mix, script)? It needs copies today.
## With our tools
MISSING: copy of library, projects and kit to a second drive. All stands on one laptop disk; its loss would end every production. It is the greatest open danger in this group.
## Checks
- Name the last date on which a copy was opened. Is there one?
- Has the same fault been closed twice?
- Is there any folder nobody can explain?
## Sources
- [IDA, DIY Digital Preservation (Linda Tadic, 2025)](https://www.documentary.org/sites/default/files/2025-09/DIY%20Digital%20Preservation%20Tips%20for%20Independent%20Producers%20.pdf): missing stems, unclear backups, drives that die within some years (read)
- [NDSA, Levels of digital preservation](https://ndsa.org/publications/levels-of-digital-preservation/): levels: copies, sums, access, form, list (read; the table itself not in the text)
- [ours] table

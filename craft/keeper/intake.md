---
id: keeper/intake
roles: keeper, rights, producer, researcher
formats: all
steps: design, make, sound
when: A file from outside comes in: the owner's photo or voice, a download, a font, music, a model
gist: Nothing from outside goes straight into the library: hold it apart, look inside, write origin and permission, and only then give it a name.
words: import, incoming file, download, quarantine, owner photo, voice recording, font, origin, provenance, register, ingest, licence note
see: keeper/naming, keeper/integrity, rights/clearance-file, rights/models, keeper/models
---
## Do
1. Put it into its own empty folder, away from scripts and library. Never run anything from it.
2. Same day: note what it is, from whom, where, when, why we want it, who may allow its use. After a month nobody knows.
3. Compare with what was promised: number of files, sizes, sum if the source gives one.
4. Look inside: does it open, is the content what the name says, real format by `ffprobe`, damage, clipped sound, too small picture? With many files: a random handful, not the first three.
5. Keep the original as it came, untouched. Cut, clean and convert in a second file and note what was done.
6. Rights answer before use: `rights/clearance-file`. No answer: it stays outside.
7. Private data inside the file (place, device, name)? Keep it in the original, strip it from the working file.
8. Now name it, make the sum, `lib.py put`. Then the waiting folder may be cleared by the one who made it.
9. Say no early. What has no use, no origin or no permission costs care for years.
10. Many files: write a list (name, size, sum, from where) and keep it with them. It shows later what is missing.
## Decide
| Case | Do |
|---|---|
| origin unknown, lovely sound | do not use; make our own |
| owner's own recording | in; note day and speaker's yes |
| model as `.ckpt`, `.pt`, `.bin` | can run code when loaded: ask for safetensors |
| node from a stranger | read it: `eval`, `exec`, installs while running or hidden code = refuse |
| same thing is there already | keep the richer one, note the other |
## Example
The owner sends a voice message for a character. Original kept as it came; note "owner's own voice, sent on that day, only for this film"; listened to the end; a clean WAV made from it; rights answer; then `lib.py put voice/<name> sample=<file>`.
## With our tools
`lib.py new`, `put`, `set`, `rights`. `put` notes the maker for files made here and says "unknown" for all others: then write the origin by hand.
MISSING: `put` does not ask for the origin of an unknown file.
## Checks
- Can a stranger tell from the note who gave it and what is allowed?
- Is the untouched original still there?
- Was it opened by us, or only received?
## Sources
- Digital Preservation Handbook (DPC, 2015), Getting started; Acquisition and appraisal; Metadata and documentation
- [ComfyUI documentation](https://docs.comfy.org), Registry standards: forbidden code in nodes
- Creating and Archiving Born Digital Video (FADGI, 2014), part III: keep the original, the ending is not the format
- [ours] example and table

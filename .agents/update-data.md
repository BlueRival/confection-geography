# Add or update the data of a country

1. Find the source. It is in the public domain, or its license asks for a credit and nothing more. Write its address and license on the issue.
2. Add it to `sources/manifest.json`, and run `python3 -I sources/download.py sources`.
3. Compare its regions with ISO 3166-2: their number, their names and their codes. When they differ and no better source exists, the file says so in
   `note`.
4. Run `python3 tools/build.py`, then `python3 tools/check.py`.
5. Compare the area of the country with a second source, and look at a map of it: gaps, slivers, and islands that are missing.
6. Commit the files of `data/` that changed because of this work, and no others.

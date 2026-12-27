# Contributing

Corrections of borders, names and places are welcome, and so is data for places that are not here yet.

## Report a mistake

Open an issue with the file, the id of the entry, what is wrong, and a public source that shows the right data.

## Change something

1. Open an issue first, or take an open one.
2. Do not edit files in `data/` by hand. `tools/build.py` writes them, and the next build would undo your edit. Change the tool or the source.
3. `python3 -I sources/download.py sources` downloads the source files, about 700 MB. `python3 tools/build.py` makes `data/` from them.
4. Run `python3 -m unittest discover tools` and `python3 tools/check.py`. Both must pass, and both run on every pull request.
5. Look at a map of each country you changed.
6. Open one pull request for one issue. Write `Closes #<number>` in its description.

## Rules for data

- A source is in the public domain, or its license asks for a credit and nothing more. The Open Database License is not used.
- A region belongs to the country that its ISO 3166-2 code names.
- Every file names its sources.

## Who approves

Pull requests from the public are approved and merged by the owners of the repository.

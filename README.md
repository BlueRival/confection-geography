# confection-geography

> **For reference only. Do not load these files from this repository.**
> Copy the files you need into your own project and serve them from there. Do not point an application at GitHub, or at a CDN that serves GitHub
> repositories. Files here can change, move or disappear at any time.

> **No warranty.** Nobody guarantees that the borders, names, places or any other data here are correct, complete or up to date. Check the data before
> you rely on it. A border shown here is not a statement about who a territory belongs to.

This repository holds map data as JSON files: the outlines of the countries of the world, the states or provinces of each country, and its cities. The
data is meant for the maps of [confection](https://github.com/BlueRival/confection), a free tool that builds component libraries. Any other project can
use it too.

There are no data files yet. They will be:

| File                            | What it holds                                                     |
| ------------------------------- | ----------------------------------------------------------------- |
| `data/index.json`               | The list of all files, with the name and the code of each country |
| `data/world.json`               | The outline of every country                                      |
| `data/us.json`, one per country | The states or provinces of one country, and its cities            |

## How to use the data

1. Download the files of the countries you show.
2. Put them into your own project, and serve them with your application.
3. Check that the data is right for your purpose.

## License

[MIT](LICENSE). It says the same about the warranty: there is none.

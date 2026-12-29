# confection-geography

[![Check](https://github.com/BlueRival/confection-geography/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/BlueRival/confection-geography/actions/workflows/check.yml)
[![Quality Gate Status](https://sonarqube.us/api/project_badges/measure?project=BlueRival_confection-geography&metric=alert_status)](https://sonarqube.us/summary/new_code?id=BlueRival_confection-geography)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/BlueRival/confection-geography/badge)](https://scorecard.dev/viewer/?uri=github.com/BlueRival/confection-geography)

> **For reference only. Do not load these files from this repository.**
> Copy the files you need into your own project and serve them from there. Do not point an application at GitHub, or at a CDN that serves GitHub
> repositories. Files here can change, move or disappear at any time.

> **No warranty.** Nobody guarantees that the borders, names, places or any other data here are correct, complete or up to date. Check the data before
> you rely on it. A border shown here is not a statement about who a territory belongs to.

This repository holds map data as JSON files: the outlines of the countries of the world, the states or provinces of each country, and its cities. The
data is meant for the maps of [confection](https://github.com/BlueRival/confection), a free tool that builds component libraries. Any other project can
use it too.

| File                                 | What it holds                                                                                     |
| ------------------------------------ | ------------------------------------------------------------------------------------------------- |
| `data/index.json`                    | The list of all files, with the name and the code of each country, and what to know about its data |
| `data/world.json`                    | The outline of every country, the capitals, and the cities of a million people or more              |
| `data/us.json`, one for each country | The states, provinces or other regions of one country, and its cities                             |
| `data/us-counties.json`              | The counties of the United States                                                                 |

A country file has the ISO 3166-1 code of the country as its name, in small letters. It holds the cities of 15,000 people or more, the capital, and the
five largest cities of each region.

## How to use the data

1. Download the files of the countries you show.
2. Put them into your own project, and serve them with your application.
3. Check that the data is right for your purpose.

## What is in a file

Every file is [GeoJSON](https://datatracker.ietf.org/doc/html/rfc7946), which most map tools read. Each entry of `features` has these properties:

| Property     | What it says                                                                                     |
| ------------ | ------------------------------------------------------------------------------------------------ |
| `type`       | `country`, `region`, `city`, or `area` for land that ISO 3166 gives to no country                |
| `id`         | A name for the entry that no other entry of the file has                                         |
| `iso`        | The ISO 3166-2 code of a region, when the source has one                                         |
| `name`       | The name, in English where the source has it. `local` is the local name, when it differs         |
| `region`     | For a city, the `id` of its region. In `world.json`, the code of its country                     |
| `population` | The number of people in a city, as GeoNames has it                                               |
| `capital`    | `true` for the capital of a country                                                              |

`insets` is there when parts of a country lie far from the rest, such as Alaska and Hawaii. It is a list of boxes, `[west, south, east, north]` in degrees.
A map can draw what lies in a box apart, and the rest larger. A box whose west is greater than its east crosses the date line.

`sources` at the top of a file says where its data comes from. `note` is there when the regions may be out of date.

## Which borders are shown

- A region belongs to the country that its ISO 3166-2 code names. Crimea has the code `UA-43`, so it is in the file of Ukraine.
- Territories with a country code of their own, such as Puerto Rico and Guadeloupe, have a file of their own.
- The regions are those of the first level below the country. Where the best free source has other regions than GeoNames lists today, the file and the
  index say so in `note`. That is so for about a quarter of the countries.
- Borders are simplified for drawing, to about half a pixel on a map 1000 pixels wide. They are not for measuring, navigation or legal use.

## Build the data

`python3 -I sources/download.py sources` downloads the source files, about 700 MB. `python3 tools/build.py` makes `data/` from them.
`python3 tools/check.py` checks the result, and `python3 -m unittest discover tools` tests the tools. They need Python 3.11 or later and nothing else.

## Licenses

- The code in `tools/` and `sources/` has the Apache License 2.0. If you need a different license, write to oss@bluerival.com and we will discuss
  the details. The text is in [LICENSE](LICENSE), and the copyright in [NOTICE](NOTICE).
- The data keeps the license of its sources, which `sources` in each file names. When you show a map, credit them. The sources are
  [Natural Earth](https://www.naturalearthdata.com) (public domain), [geoBoundaries](https://www.geoboundaries.org) (public domain, or a license that
  asks for a credit), the [United States Census Bureau](https://www.census.gov) (public domain) and [GeoNames](https://www.geonames.org) (CC BY 4.0).
- Data with a license that puts conditions on your own work, such as the Open Database License, is not used.

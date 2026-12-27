# Security policy

This repository holds map data, and Python tools that build it. It publishes no package, and no application may load files from it.

## Reporting a vulnerability

Do not open a public issue for a vulnerability, such as a map file that harms the program that reads it, or a fault in the tools.

Report it privately through GitHub: https://github.com/BlueRival/confection-geography/security/advisories/new (the **Security** tab of the repository,
then **Report a vulnerability**). Name the file, what goes wrong, and, if you can, the steps to reproduce it.

A wrong border or name is not a vulnerability. Open an issue for it.

## What happens next

- You get an answer within 5 working days.
- A confirmed vulnerability is fixed on `main` within 30 days.
- The advisory is published when the fix is on `main`, or after 90 days at the latest, whichever comes first. The reporter is credited, unless they ask
  not to be.

## Supported versions

Only the files on `main` get fixes. A copy in your own project does not change: copy the fixed file again.

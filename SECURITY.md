# Security policy

This repository holds map data, and Python tools that build it. It publishes no package, and no application may load files from it.

## Use at your own risk

- Version 0 of any software from BlueRival or its subsidiaries is strictly for non-production use.
  You use it at your own risk.
- You also use our production software, version 1 and newer, at your own risk. None of our software
  has a warranty.

## Reporting a vulnerability

Do not open a public issue for a vulnerability, such as a map file that harms the program that reads it, or a fault in the tools.

Report it privately through GitHub: https://github.com/BlueRival/confection-geography/security/advisories/new (the **Security** tab of the repository,
then **Report a vulnerability**). Name the file, what goes wrong, and, if you can, the steps to reproduce it.

A wrong border or name is not a vulnerability. Open an issue for it.

## What happens next

- We read every report.
- There is no service level (SLA) for version 0: we do not promise when a report is answered or when
  a problem is fixed.
- If we publish an advisory, it credits the reporter, unless they ask not to be named.

## Supported versions

Only the files on `main` get fixes, with no promise of a time. A copy in your own project does not change: copy the fixed file again.

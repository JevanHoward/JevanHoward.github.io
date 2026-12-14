---
# HOW TO ADD A BUILD
# 1. Copy this file in the _builds folder and rename the copy
#    YYYY-MM-DD-short-name.md (the date is the day of the build).
# 2. Change "published: false" to "published: true" (or delete that line).
# 3. Fill in the lines below and write the story under the dashes.
# This template itself stays hidden because of "published: false".
published: false
title: "Name of the build"
date: 2026-01-01
kind: PC build            # for example: PC build, Repair, Mod, Upgrade
status: Running           # for example: Running, In progress, Fixed, Retired
summary: "One line for the Builds page."
cover: ""                 # optional photo: put it in assets/img/builds/ and write /assets/img/builds/photo.jpg
cover_alt: ""             # what the photo shows
parts:                    # optional spec sheet; delete the lines you don't need
  - name: CPU
    item: ""
  - name: GPU
    item: ""
  - name: RAM
    item: ""
  - name: Storage
    item: ""
---

What I set out to do, what I used, what went wrong and how I fixed it.

## Notes

Write as much or as little as you like. Markdown works here, like the blog.

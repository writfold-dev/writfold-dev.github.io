#!/bin/sh
# Check a commit message draft: a subject of 1 to 72 characters and a blank
# second line. Each finding is printed as "<line>: <text>".
subject=$(sed -n 1p "$1")
second=$(sed -n 2p "$1")
found=0
[ -n "$subject" ] || { echo "1: the subject line is empty"; found=1; }
[ "${#subject}" -le 72 ] || { echo "1: subject has ${#subject} characters; at most 72"; found=1; }
[ -z "$second" ] || { echo "2: the second line must be blank"; found=1; }
exit $found

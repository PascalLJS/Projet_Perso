#!/bin/bash
while IFS= read -r line || [[ -n "$line" ]]; do
    line=${line%$'\r'}
    [[ -z "$line" ]] && continue
    echo "$line" | nc "$1" 1339
done < level3guesses.txt

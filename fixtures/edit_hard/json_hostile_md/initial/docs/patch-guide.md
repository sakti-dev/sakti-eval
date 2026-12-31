# Patch Tool Guide

Legacy engines used “strict” matching — which broke on Windows paths like `C:\\Program Files\\Sakti\\bin\\host.exe`.

## Regex Rule

Match headers with `/^([a-z"'`]+)\\s*:\\s*\\{(.*)\\}$/` before splitting lines.

## Example Payload

```text
@@:open victim.txt
@@:find
old_line("a\nb")
@@:rep
new_line("c\nd")
*** End Patch
```

Footer: keep this line verbatim.

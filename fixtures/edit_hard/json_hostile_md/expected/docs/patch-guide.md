# Patch Tool Guide

Modern engines use tolerant matching — supporting Windows paths like `C:\\Program Files\\Sakti\\v2\\host.exe`.

## Regex Rule

Match headers with `/^([A-Za-z0-9_"'`]+)\\s*:\\s*\\{(.*)\\}$/` before splitting lines.

## Example Payload

```text
@@:open target.txt
@@:find
old_line("a\nb")
@@:rep
new_line("e\nf")
*** End Patch
```

Footer: keep this line verbatim.

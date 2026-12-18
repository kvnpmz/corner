import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().with_name("check_links.py")

PAGE = """# Page

[fine](there.md) and [fine with heading](there.md#part) and [folder](sub)
[web](https://example.com/x) [mail](mailto:someone@example.com) [heading](#top)
[gone](gone.md) and ![picture](missing.png)
[spaced](<there.md>) [titled](there.md "Title") [encoded](sp%20ace.md)
`[in code](inline-missing.md)` and ``[also code](double-missing.md)``
[up](../outside-missing.md)

```
[fenced](fence-missing.md)
```

~~~~
[tilde](tilde-missing.md)
~~~~

[ref]: ref-missing.md
[good-ref]: there.md
"""


class LinksTest(unittest.TestCase):
    def run_tool(self, *paths):
        return subprocess.run([sys.executable, "-B", str(TOOL), *map(str, paths)], capture_output=True, text=True)

    def test_lists_only_missing_targets_outside_code(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "docs"
            (root / "sub").mkdir(parents=True)
            (root / "there.md").write_text("x\n")
            (root / "sp ace.md").write_text("x\n")
            (root / "page.md").write_text(PAGE)
            result = self.run_tool(root)
            self.assertEqual(result.returncode, 1)
            reported = sorted(line.split(": ", 1)[1] for line in result.stdout.splitlines())
            self.assertEqual(reported, ["../outside-missing.md", "gone.md", "missing.png", "ref-missing.md"])
            self.assertIn("page.md:5:", result.stdout)

    def test_passes_when_every_link_resolves(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "a.md").write_text("[b](b.md) [web](https://example.com)\n")
            (root / "b.md").write_text("[a](./a.md) [self](#x)\n")
            result = self.run_tool(root / "a.md", root / "b.md")
            self.assertEqual(result.returncode, 0, result.stdout)


if __name__ == "__main__":
    unittest.main()

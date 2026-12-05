#!/usr/bin/env python3
"""Create a self-contained HTML with embedded graph data."""
import json, os

VIZ = r"D:/AIGC/WorkBuddy/2026-12-05-17-13-26/kb/viz"
data = open(os.path.join(VIZ, "data", "graph_data.json"), encoding="utf-8").read()
html = open(os.path.join(VIZ, "graph.html"), encoding="utf-8").read()

# Replace fetch with embedded data
old = '''fetch("data/graph_data.json").then(r => r.json()).then(data => {
  const width'''
new = '''const data = ''' + data + ''';
{
  const width'''
assert old in html
html = html.replace(old, new)
# close the block: original ends with "});" before </script>; replace last occurrence
idx = html.rfind("});\n</script>")
assert idx > 0
html = html[:idx] + "}\n</script>" + html[idx+len("});\n</script>"):]

out = os.path.join(VIZ, "graph_standalone.html")
with open(out, "w", encoding="utf-8") as fp:
    fp.write(html)
print("written:", out, len(html))

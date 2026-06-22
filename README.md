# Codex code reviewer

Reviews a unified diff with the OpenAI Codex Python SDK and prints JSON findings.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
git diff | .venv/bin/python main.py
```

The script reuses an existing Codex login. When `OPENAI_API_KEY` is set, it uses that key instead, which is suitable for CI.

Python usage:

```python
from main import review_diff

review = review_diff(diff_text)
```

Output has this shape:

```json
{"findings":[{"severity":"high","file":"app.py","line":42,"title":"Unchecked null value","explanation":"The new branch dereferences an optional result."}]}
```

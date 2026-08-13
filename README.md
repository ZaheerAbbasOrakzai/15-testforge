# TestForge — AI-Powered Pytest Suite Generation for Production Code

![TestForge](thumbnail.jpg)

> Analyzes Python source code and generates a production-grade pytest test suite — happy paths, edge cases, error conditions, parametrized tests, and mocked dependencies — targeting 90%+ coverage from the first run.

---

## Problem Statement

Writing comprehensive tests is the task engineers perpetually defer. A module shipped without tests accumulates quietly until a regression finds them. Manual test-writing is slow, repetitive, and heavily influenced by the author's blind spots — the same engineer who missed an edge case in the source code will miss it in the tests.

## Solution

TestForge uses GPT-4o with a carefully engineered system prompt that forces it to think like a senior QA engineer: happy paths first, then boundary values, then exception paths, with `pytest.mark.parametrize` for combinatorial coverage and `unittest.mock` for all external dependencies.

---

## Architecture

```mermaid
graph LR
    A[Python Source File or Inline Code] --> B[TestForge Agent]
    B --> C[GPT-4o System Prompt: Senior QA Engineer]
    C --> D[Generated pytest Suite]
    D --> E[Markdown Fence Cleanup]
    E --> F[test_module.py saved to disk]
    F --> G[pytest -v execution]
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| LLM | GPT-4o (temperature 0 — deterministic output) |
| Framework | LangChain (messages interface) |
| Test Target | pytest + unittest.mock |
| Language | Python 3.11+ |

---

## Features

- **90%+ Coverage Target** — prompt instructs coverage of happy paths, edges, and exceptions
- **Parametrized Tests** — `pytest.mark.parametrize` for repetitive input variations
- **Fixture Generation** — uses `@pytest.fixture` for reusable setup
- **Mock External Dependencies** — API calls, DB connections, file I/O all mocked
- **Descriptive Names** — `test_function_scenario` naming convention enforced
- **Google-style Docstrings** — each test gets a one-line docstring
- **File & Inline Modes** — analyze a file on disk or paste code inline
- **Clean Output** — strips markdown fences before writing `.py` file

---

## Installation

```bash
git clone https://github.com/your-username/15-testforge
cd 15-testforge
pip install -r requirements.txt
cp .env.example .env
# Add your OPENAI_API_KEY to .env
```

---

## Configuration

| Variable | Required | Description |
|---|---|---|
| `OPENAI_API_KEY` | ✅ | OpenAI API key |

---

## Usage

```bash
# Generate tests for a Python file
python agent.py --file src/payment_processor.py

# Generate tests for inline code
python agent.py --code "def divide(a, b): return a / b"

# Specify output file
python agent.py --file src/auth.py --output tests/test_auth.py

# Run the built-in demo (PaymentProcessor sample)
python agent.py
```

**Run generated tests:**
```bash
pytest test_payment_processor.py -v --tb=short
```

---

## Sample Output (excerpt)

```python
import pytest
from decimal import Decimal
from unittest.mock import MagicMock
from payment_processor import PaymentProcessor

@pytest.fixture
def gateway():
    return MagicMock()

@pytest.fixture
def processor(gateway):
    return PaymentProcessor(gateway)

@pytest.mark.parametrize("currency", ["USD", "EUR", "GBP", "JPY"])
def test_charge_supported_currencies(processor, gateway, currency):
    """Charge succeeds for all supported currencies."""
    gateway.charge.return_value = {"status": "ok"}
    result = processor.charge(Decimal("100.00"), currency, "key-1", "tok_abc")
    assert result["status"] == "ok"

def test_charge_negative_amount_raises(processor):
    """Charge raises ValueError for non-positive amounts."""
    with pytest.raises(ValueError, match="Amount must be positive"):
        processor.charge(Decimal("-1"), "USD", "key-2", "tok_abc")
```

---

## Limitations

- Generated tests may require minor manual adjustment for complex business logic
- Cannot introspect runtime behavior or external service contracts
- Large files (>500 lines) may need to be split for optimal results

---

## Roadmap

- [ ] AST-based code structure pre-analysis for smarter test generation
- [ ] CI integration (GitHub Actions workflow generator)
- [ ] Coverage report parsing for targeted gap-filling
- [ ] Mutation testing integration (mutmut)

---

## License

MIT License — see [LICENSE](LICENSE)

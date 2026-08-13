"""
TestForge - AI-Powered Pytest Suite Generation for Production Code

Analyzes Python source code and generates a production-grade pytest test suite:
happy paths, edge cases, error conditions, parametrized tests, and mocked
external dependencies — targeting 90%+ coverage from the first run.

Usage:
    python agent.py --file path/to/module.py
    python agent.py --code "def charge_card(amount, token): ..."
"""

import argparse
import os

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

load_dotenv()

TEST_PROMPT = """You are an expert Python test engineer. Generate a comprehensive pytest test suite for the provided code.

Requirements:
1. Use pytest fixtures where appropriate
2. Test happy paths (normal expected inputs)
3. Test edge cases (boundary values, empty inputs)
4. Test error conditions (invalid inputs, exceptions)
5. Use descriptive test names: `test_function_name_scenario`
6. Add brief docstrings to each test
7. Use `pytest.mark.parametrize` for repetitive tests
8. Mock external dependencies (API calls, file I/O, DB)
9. Aim for 90%+ code coverage

Output ONLY the complete test file content, ready to run with `pytest`."""

SAMPLE_CODE = '''
from decimal import Decimal
from typing import Optional


class PaymentProcessor:
    """Handles payment processing with validation and idempotency."""

    MAX_AMOUNT_USD = Decimal("999999.99")
    SUPPORTED_CURRENCIES = {"USD", "EUR", "GBP", "JPY"}

    def __init__(self, gateway_client):
        self.gateway = gateway_client
        self._processed_ids = set()

    def charge(self, amount: Decimal, currency: str, idempotency_key: str, card_token: str) -> dict:
        """Charge a card, returning a payment result dict."""
        if amount <= 0:
            raise ValueError("Amount must be positive")
        if amount > self.MAX_AMOUNT_USD:
            raise ValueError(f"Amount exceeds maximum of {self.MAX_AMOUNT_USD}")
        if currency not in self.SUPPORTED_CURRENCIES:
            raise ValueError(f"Unsupported currency: {currency}")
        if not card_token or not card_token.startswith("tok_"):
            raise ValueError("Invalid card token format")
        if idempotency_key in self._processed_ids:
            return {"status": "duplicate", "idempotency_key": idempotency_key}

        result = self.gateway.charge(amount=amount, currency=currency, token=card_token)
        self._processed_ids.add(idempotency_key)
        return result

    def refund(self, charge_id: str, amount: Optional[Decimal] = None) -> dict:
        """Issue a full or partial refund."""
        if not charge_id:
            raise ValueError("charge_id is required")
        if amount is not None and amount <= 0:
            raise ValueError("Refund amount must be positive")
        return self.gateway.refund(charge_id=charge_id, amount=amount)
'''


def generate_tests(code: str, filename: str = "module") -> str:
    llm = ChatOpenAI(model="gpt-4o", temperature=0)
    messages = [
        SystemMessage(content=TEST_PROMPT),
        HumanMessage(content=f"Generate tests for this Python code (from `{filename}`):\n\n```python\n{code}\n```"),
    ]
    response = llm.invoke(messages)
    return response.content


def main():
    parser = argparse.ArgumentParser(description="TestForge - AI Pytest Suite Generator")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--file", help="Python source file to generate tests for")
    group.add_argument("--code", help="Inline Python code to generate tests for")
    parser.add_argument("--output", help="Output file path (default: test_<name>.py)")
    args = parser.parse_args()

    if args.file:
        with open(args.file) as f:
            code = f.read()
        module_name = os.path.splitext(os.path.basename(args.file))[0]
        print(f"\n🧪 TestForge generating tests for: {args.file}")
    elif args.code:
        code = args.code
        module_name = "module"
        print(f"\n🧪 TestForge generating tests for inline code")
    else:
        code = SAMPLE_CODE
        module_name = "payment_processor"
        print(f"\n🧪 TestForge using sample payment processor module")

    tests = generate_tests(code, module_name)

    # Clean up markdown fences if present
    if tests.startswith("```"):
        lines = tests.split("\n")
        tests = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])

    output_file = args.output or f"test_{module_name}.py"
    with open(output_file, "w") as f:
        f.write(tests)

    print(f"\n✅ Tests saved to: {output_file}")
    print(f"\nRun with: pytest {output_file} -v")
    print("\n" + "=" * 60)
    print(tests[:500] + "..." if len(tests) > 500 else tests)


if __name__ == "__main__":
    main()

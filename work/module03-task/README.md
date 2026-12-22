# Python Calculator

A simple Python calculator that provides addition, subtraction,
multiplication, and division functions.

## Usage

Run the example program from this directory:

```bash
python main.py
```

The `calculator.py` module defines `add(a, b)`, `subtract(a, b)`,
`multiply(a, b)`, and `divide(a, b)`. Import these functions into other Python
scripts to use them. Division uses standard Python behavior and raises
`ZeroDivisionError` when the divisor is zero.

```python
from calculator import multiply

result = multiply(6, 7)
print(result)  # 42
```

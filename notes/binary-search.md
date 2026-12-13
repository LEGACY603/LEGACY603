### Binary search

Find a target in a **sorted** list by ruling out half of the remaining values at each step.

| Check | Remaining values | Decision |
| :---: | :--- | :--- |
| 1 | 2　5　8　**11**　14　17　23 | 17 is larger than 11. Keep the right half. |
| 2 | 14　**17**　23 | Found 17 at index 5, counting from zero. |

**Time**　`O(log n)`　　 **Extra space**　`O(1)` for the iterative version


## Iterative example

```python
def binary_search(values, target):
    left, right = 0, len(values) - 1
    while left <= right:
        middle = (left + right) // 2
        if values[middle] == target:
            return middle
        if values[middle] < target:
            left = middle + 1
        else:
            right = middle - 1
    return -1
```

[Back to the demo](README.md)

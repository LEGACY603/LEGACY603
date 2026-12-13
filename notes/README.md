[← LEGACY603](https://github.com/LEGACY603)　 /　 LECTURE NOTES

![A cassette and animated waveform for a sample lecture on binary search](../art/tape.svg)

**Audio → transcript → Markdown or PDF**

A Telegram bot turns lecture recordings into structured notes. This interactive example uses a fictional excerpt.

<details>
<summary><strong>Read the sample transcript</strong></summary>

“We’re looking for 17. The numbers are sorted, so let’s start in the middle. It’s 11. That rules out 11 and everything to its left. Now the middle of what’s left is 17. Two checks, and we’re done.”

</details>

## Binary search

Find a target in a **sorted** list by ruling out half of the remaining values at each step.

| Check | Remaining values | Decision |
| :---: | :--- | :--- |
| 1 | 2　5　8　**11**　14　17　23 | 17 is larger than 11. Keep the right half. |
| 2 | 14　**17**　23 | Found 17 at index 5, counting from zero. |

**Time**　`O(log n)`　　 **Extra space**　`O(1)` for the iterative version

### Check yourself

<details>
<summary>Why does the list have to be sorted?</summary>

In an unsorted list, a value larger than the middle element could be on either side. Dropping half the list could discard the target.

</details>

<details>
<summary>How many checks can a list of 1,023 items take?</summary>

At most **10**. The largest possible search interval shrinks from 1,023 to 511, then 255, 127, 63, 31, 15, 7, 3 and finally 1.

</details>

[Markdown](./binary-search.md)　 ·　 [PDF](./binary-search.pdf)　 ·　 [Back to profile](https://github.com/LEGACY603)

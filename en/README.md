# Family Office: Save and Draw Down Only What the Evidence Supports — code of the Python Code Edition, Volume 25

Author: Jason Lee. The experiment scripts printed in the book and their outputs, by chapter.

| Folder | Chapter | Scripts |
|---|---|---|
| `ch01/` | Chapter 1  Getting started: finding your way from the first screen | ch01_engine.py, ch01_tag.py |
| `ch02/` | Chapter 2  Three ways to enter: by voice, by document, by typing | ch02_engine.py, ch02_ledger.py |
| `ch03/` | Chapter 3  Building the family retirement plan: the six blocks of typed input | ch03_engine.py, ch03_guard.py |
| `ch04/` | Chapter 4  Reading the results: what the numbers mean and what they do not | ch04_calc.py, ch04_engine.py |
| `ch05/` | Chapter 5  Changing the plan: one thing at a time | ch05_engine.py, ch05_grid.py |
| `ch06/` | Chapter 6  Simple and Expert Screens: Same Tabs, Different Shape | ch06_engine.py, ch06_replay.py, ch06_screens.py |
| `ch07/` | Chapter 7  Tax and Pension Rules and Their Evidence: How Far Can You Trust a Number? | ch07_claim.py, ch07_engine.py |
| `ch08/` | Chapter 8  Saving and Sharing: Reports, Tables and Reading Them With a Professional | ch08_engine.py, ch08_export.py |
| `ch09/` | Chapter 9  How to Read Product Solutions: From Your Plan to Product Types | ch09_engine.py, ch09_map.py, ch09_rules.py |
| `ch10/` | Chapter 10  Checking a Quote and the Status of Sources: Take the Numbers Apart and Keep Them From Going Stale | ch10_quote.py, ch10_site.py |
| `ch11/` | Chapter 11  What You Own: Asset Mix and the Household Link | ch11_assets.py, ch11_engine.py |
| `ch12/` | Chapter 12  Passing It On: Estate Tax Structure and Each Heir's Share | ch12_engine.py, ch12_estate.py |
| `ch13/` | Chapter 13  A Home: Holding, Selling, Buying | ch13_engine.py, ch13_formula.py |
| `ch14/` | Chapter 14  Giving Early: The Ten-Year Total and Deductions | ch14_engine.py, ch14_formula.py |
| `ch15/` | Chapter 15  Calculate, and "Items Not Included" | ch15_engine.py, ch15_formula.py |
| `ch16/` | Chapter 16  The US Basis: Assets and Estate on the English Screen | ch16_engine.py, ch16_formula.py |
| `ch17/` | Chapter 17  What the Site Receives and What It Does Not Do: Ledger Fields and Limits | ch17_fields.py, ch17_mask.py, ch17_record.py |
| `ch18/` | Chapter 18  The English and Spanish Screens | ch18_engine.py, ch18_screen.py, ch18_translate.py |
| `ch19/` | Chapter 19  Frequently Asked Questions | ch19_check.py, ch19_join.py, ch19_panel.py |

The `out/` folder of each chapter holds the output obtained by running the scripts.

## Running

Python 3.10 or later. Some scripts also call Node.js (`node` on the PATH).

```
python -B ch01/ch01_engine.py
```

- Scripts that use made-up inputs run on their own.
- Scripts that read the site need the environment variable `AIPORT_ROOT` set to the site source. This repository does not include the site source or collected data; read the files in `out/` instead.
- Results are for research and education. They are not investment advice.

## License

MIT (see LICENSE)

# CohortGrid

Compute user retention relative to each user’s first active period.

## Usage

Python 3.11+ · Standard library only · Runs offline

```sh
python main.py
python main.py --test
python main.py --example > input.json
python main.py input.json
```

Use pairs of user ID and integer period. Duplicate events count once. Null cells indicate periods outside the observed horizon.

## Example input

```json
{
  "events": [
    [
      "a",
      1
    ],
    [
      "a",
      2
    ],
    [
      "b",
      1
    ],
    [
      "c",
      2
    ]
  ]
}
```

## Example result

```json
{
  "1": [
    1.0,
    0.5
  ],
  "2": [
    1.0,
    null
  ]
}
```

## Reference check

The built-in test evaluates `output["1"] == [1,0.5]` on the example result. Edit the input file to try your own data. Intended for small, well-formed inputs.

[Source and tests](main.py) · Developed with AI assistance.

## Offline report

[View the sample input and output](https://ahmadmuntaja975-ops.github.io/My-Portofolio/#work-CohortGrid)

Run `python main.py --report report.html` for the built-in example or `python main.py input.json --report custom.html` for your data. Open the new file in a browser. Existing files are protected from overwrites.

**Retention by cohort and elapsed period (%)**. Bar length represents absolute magnitude. Negative values use orange. Expand the results panel to inspect the JSON. The report contains your results, so review it before sharing.

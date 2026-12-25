# Numbers

Follow [Faun's style guide](https://github.com/faun-lang/faun/blob/main/docs/STYLE.md)
for the API, its documentation and its `expect` examples.

Before a commit:

```sh
faun test src/numbers.fn
for example in examples/*.fn; do faun test "$example"; done
faun docs src/numbers.fn -o site --deny-warnings
faun build -o evaluate tests/evaluate.fn && python3 tests/check.py ./evaluate
```

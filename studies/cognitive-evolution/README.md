# Cognitive evolution and energy constraints (v0.1.0)

- [한국어 논문 / English abstract](PAPER.md)
- [Model](model.py) · [Unit tests](test_model.py)
- [Research limitations and disclosure](PAPER.md#공개-및-재현성-선언)

This is an independent companion working paper to the parent repository's cognitive-resource framework. It does not replace the existing manuscript. The paper contains 13 DOI-linked references and separates empirical evidence, mathematical illustrations, hypotheses, future scenarios, and normative proposals.

## Reproduce

Python 3.10+; no third-party dependencies.

```bash
cd studies/cognitive-evolution
python -m unittest -v
python model.py > results.csv
```

Expected: seven tests pass; CSV contains 54 investment scenarios and six distribution-overlap scenarios plus a header. Inputs are illustrative, not measured species intelligence scores. The local test run passed on 2026-12-28. The source discussion is not included.

License: Apache-2.0 (see [parent license](../../LICENSE)). Working paper, not peer reviewed. Author and contributor credits pending human review; AI-assisted drafting and code.

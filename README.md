# After the Merge

A paired audit of whether lexical constraints survive text merging, with a browser inspector for saved generations and local text.

Both policies completed **3 of 24** authored paragraphs. Fragment bookkeeping reported completion for **19 incomplete final paragraphs**. Checking the final text removed those false completion reports, but used **110 logical calls versus 90**, with no gain in final all-keyword success. This is a narrow reliability diagnostic, not a generation-quality improvement.

- [Interactive inspector](https://harsh23kashyap.github.io/constraint-merge-audit/)
- [Findings and limits](FINDINGS.md)
- [Prospective protocol](PROTOCOL.md)
- [Saved outputs](results/outcomes.json), [all 176 physical calls](results/calls.jsonl), [independent validation](results/validation.json)
- [Paper reading notes](PAPER_NOTES.md)

## Research relationship

Inspired by Bingxuan Li, Yiwei Wang, Tao Meng, Kai-Wei Chang and Nanyun Peng, *Control Large Language Models via Divide and Conquer*, EMNLP 2024, [ACL Anthology](https://aclanthology.org/2024.emnlp-main.850/), DOI 10.18653/v1/2024.emnlp-main.850.

The experiment compares two explicitly defined bookkeeping variants. It does not reproduce the paper's model results, audit its implementation or establish a defect in the authors' code. The model is Qwen2.5-0.5B-Instruct; inputs are authored English word sets. No human writing-quality ratings or downstream factual-correctness claims are made.

## Inspect the existing run

Python 3.12 or later, standard library only:

```sh
python study/analyze.py
python study/validate.py
python -m http.server 4410 --directory website
```

Open http://localhost:4410 . Notes remain in the browser. Exports contain the selected recorded case or the text you checked. The browser sends no text to a model service.

## Run the frozen experiment again

The inference runner refuses to overwrite an existing call log. A separate checkout at protocol commit `07a29e1da2605bd718be868daef7acd6558cffc6` has the frozen inputs and runner without saved results. Keep the published results intact. The run requires the local Qwen snapshot specified in the protocol, Python 3.14.7, torch 2.15.0, transformers 5.24.1 and an available Apple MPS device. Install dependencies in an isolated environment from the standard package registry; the snapshot must be acquired from the official Qwen repository. No token belongs in this repository.

A new run is a separate reproduction and must be analysed separately. Exact output equality across different systems is not guaranteed. Dependency and execution metadata for the saved run are in `results/run-metadata.json`.

## Website

Static HTML, CSS and JavaScript; no build dependencies. The application loads a projection of the saved run. CI reconstructs that projection and checks the underlying outcomes before publishing only `website/` to GitHub Pages. Private reading downloads are ignored and not published.

## Attribution and reuse

The original paper and its authors retain credit for Divide and Conquer generation. This independent diagnostic and application are by Harsh Kashyap, with no claimed university affiliation or endorsement. The paper PDF is linked rather than redistributed. Qwen model weights are not bundled; refer to the [official model card](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct) for its license and documentation.

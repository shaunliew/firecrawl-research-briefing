# Research Briefing — Sample

## Signal
- Spatial claims are more useful when benchmarks expose *where* a system fails, not only whether its final answer is correct.

## Datasets / Benchmarks / Evaluation Signals

### ActSpace-Bench: purposeful active exploration

The benchmark evaluates exploration from an initial view and compares model-chosen evidence gathering against same-budget random and oracle routes. This separates evidence seeking from the ability to retain and use gathered evidence.

Source: https://arxiv.org/abs/2611.31215

**Why it matters:** For a tool-using spatial system, log selected views, evidence coverage, retained state, and answer quality separately.

### StereoVLM / Stereo3D-Bench: geometry as a causal control

The work evaluates whether gains come from valid cross-view geometry rather than merely adding more visual tokens. That makes it a useful template for testing claims about depth or geometric state.

Source: https://arxiv.org/abs/2611.27915

**Why it matters:** Compare a baseline, a token-count control, predicted geometry, and valid or oracle geometry before attributing a result to spatial understanding.

## X research seed

A spatial model can fail after it finds the right evidence: access, state construction, memory, and readout are distinct layers. Intervention controls reveal more than one aggregate score.

> This is a sanitized example from a real briefing. It contains public paper URLs only and no private notes, delivery metadata, or personal context.

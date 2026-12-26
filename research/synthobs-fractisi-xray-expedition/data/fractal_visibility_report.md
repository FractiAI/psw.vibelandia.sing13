# Fractal visibility screen · Qwen3-4B

Sealed at 2026-12-22T16:33:10Z. One thread. Greedy generation. Thinking off.

Short answer: No. No candidate survived the current-tool screen, so the fractal holdout was not scored.

## Weekdays

The model answered 23 of 49 weekday prompts correctly. Holdout durations 5 through 7 were correct on 5 of 21 prompts.

A linear probe recovered the input day on 21 of 21 holdout prompts at every layer. The circular probe also recovered the input day. The final lens named the day the model then wrote on 21 of 21 holdout prompts. It named the true next day on 5 of 21, matching the model's own holdout accuracy.

An answer-position probe for the true next day peaked at 0.190, near the chance rate of 0.143. That miss follows the model's own errors. It does not leave a hidden correct day that the lens failed to see.

## Months

A six-prompt month sample answered 2 correctly. The month case did not enter.

## Few-shot task

Holdout uppercase and repeat prompts were answered correctly on 8 of 8. The demo-position probe reached 1.0. The query-position probe reached 1.0.

## Screen

Eligible cases: 0. Fractal recurrence, intervention, and the controls were not scored.

→ ∞^∞

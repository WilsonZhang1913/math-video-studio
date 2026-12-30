# Targets, definitions, and assumptions

The ten targets are those requested for this episode. Strict crossing means `formula(n) > target`; equality does not finish. `n` starts at one, is shared by all formulas, and resets each layer. The result at the earliest crossing decides that layer, not eventual growth. `n` is linear, not constant, so its display name is The Counter. `2n` and `2^n` have distinct names.

1. **Binary digit:** two possible states, 0 and 1.
2. **Five people:** 120 is the number of ordered lineups: 5 × 4 × 3 × 2 × 1. It is not the number of ways to choose an unordered party of all five.
3. **100 two-choice questions:** 2^100 independent answer strings, assuming exactly two choices for each.
4. **128-bit strings:** 2^128 possible bit strings. This is a counting target.
5. **Deck:** 52! permutations of 52 distinct cards, approximately 8.07 × 10^67.
6. **256-bit strings:** the requested 2^256 scale. A Bitcoin private key's actual valid set is slightly smaller; the race uses the supplied bit-string count and does not measure security or analyze cryptographic protections.
7. **Googol:** integers from 1 through 10^100 inclusive: 10^100 choices.
8. **7×7 cube:** about 1.95 × 10^160 legal distinguishable positions. The rounded target is treated as 195 × 10^158 for the race. Sources: [Ruwix](https://ruwix.com/the-rubiks-cube/mathematics-of-the-rubiks-cube-permutation-group/) and [Speedsolving Wiki](https://www.speedsolving.com/wiki/index.php/7x7).
9. **DNA model:** the requested 10^(3.73×10^9) is a model scale for roughly 6.2 billion independently selected four-letter positions. It is not a count of viable humans. One genomic copy contains roughly three billion nucleotides: [NHGRI](https://www.genome.gov/about-genomics/educational-resources/fact-sheets/human-genomic-variation). Four choices across roughly six billion positions is a toy sequence model: [The Tech Interactive](https://www.thetech.org/ask-a-geneticist/articles/2012/infinite-combination-genotypes/). The requested exponent is retained rather than presented as a universal biological constant.
10. **Atom model:** the supplied 10^(2.86×10^27) is retained as an illustrative threshold. No unique physical count was established for the undefined phrase “arrange all atoms in your body.” A count requires a model of positions, distinguishability, composition and physical constraints. The video labels this target as illustrative rather than asserting a verified physical constant.

## Fast-growing formulas

Tetration is right-associated, with n copies of n: 3^^3 = 3^(3^3). [Wolfram MathWorld](https://mathworld.wolfram.com/PowerTower.html).

Ackermann uses A(0,n)=n+1; A(m+1,0)=A(m,1); A(m+1,n+1)=A(m,A(m+1,n)). Its diagonal begins 3, 7, 61. A(4,4)=2^^7−3. [American Mathematical Society](https://mathvoices.ams.org/featurecolumn/2025/05/01/primitive-recursion-and-the-disappearing-guests/).

At n=4, 4^^4 = 2^(2^513), whereas A(4,4) = 2^(2^(2^65536)) − 3. Both exceed every target from layer 3 onward, and Ackermann's value is larger. This resolves the same-turn tie without expanding either integer. No evaluation of large Ackermann recursions is attempted.

For ordinary formulas, the engine computes exact first crossings with integer comparisons. Huge power-of-ten targets keep linear and polynomial crossing turns as symbolic expressions. Exponential crossing turns use directed Decimal bounds enclosing logarithms; the implementation requires the lower and upper bounds to have the same integer floor. Logarithms in drawing never decide winners.

## Earlier pacing (superseded)

The earlier v3 version is 531 seconds (8:51), with a spoiler-free 16-second hook, 48 seconds of first-four-values introductions, twelve seconds of rules, variable-length layers, and a ten-second scoreboard. Each of the 75 shown turns has one commentary cue; gaps with no crossings are accelerated. Each new shared turn updates all formulas together. Once everybody passes, the clock holds briefly before the next target.

Sound blocked the first narration section (0:00–0:28). It remains unvoiced, with the opening graphics and on-screen explanations intact. The saved script distinguishes planned narration from the blocked audio gap.

## Added explanations and podiums (v4)

- A googol is 10^100, a finite integer. Its role here is explaining scale and compact notation. Google's own account confirms the name connection: [Google's 25th-birthday facts](https://blog.google/company-news/inside-google/company-announcements/google-fun-facts-25th-birthday/).
- Ackermann is a total computable function beyond primitive recursion; the video uses the standard two-argument definition already documented above. The practical algorithm connection is its **inverse**, not direct computation of enormous Ackermann values. Union-find tracks disjoint groups and has inverse-Ackermann amortized bounds with the usual heuristics: [UC Berkeley CS61B](https://fa23.datastructur.es/materials/lab/lab06/) and [Cornell union-find notes](https://www.cs.cornell.edu/courses/cs6820/2022fa/Handouts/UnionFind.pdf).
- The user confirmed the Graham sequence: g1 = 3 with four up-arrows then 3; g(k+1) = 3 with g(k) arrows then 3; Graham's number is g64. It arose as an upper bound in a Ramsey-theory problem. [Wolfram MathWorld](https://mathworld.wolfram.com/GrahamsNumber.html). The ending distinguishes this ever-growing sequence from its fixed 64th term. At the matching small steps illustrated here, the Graham sequence is much larger than the Ackermann diagonal. Separately, an unbounded Ackermann diagonal eventually exceeds any fixed integer, including g64; that is not a claim that it eventually outruns the entire Graham sequence at matched inputs.
- Podiums use dense places: earlier crossing wins, then the larger result at that turn; equal results share a place. This includes the Tripler and Devourer sharing second in layer 1. Place outlines do not award extra points. The outline pulse is 0.8 Hz.
- The original opening-hook voice request remains blocked and is not retried. New, separately requested expanded formula announcements include the name, growth rule and four terms. The failed hook is omitted entirely; the new video begins with the expanded announcements and on-screen title. The previous v3 draft remains available.

## Current timing (v4)

The finished version lasts 785 seconds (13:05). It starts with the new voiced formula announcements and an on-screen topic title. The failed opening hook is omitted. Ackermann is explained before the race; a 24-second googol discussion follows the completed googol layer; nine six-second layer breaks separate the rounds. The scores appear at 12:07, followed by the Graham-sequence comparison at 12:17. No prior silent opening is retained.
